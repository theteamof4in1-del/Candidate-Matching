"""
AI Talent Match Engine — FastAPI Backend
Main application entry point with all API endpoints.
"""
import csv
import io
import json
import os
import sys
import time
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# Add backend root to path
sys.path.insert(0, os.path.dirname(__file__))

from pipeline.bm25_retriever import BM25Retriever
from pipeline.explainer import generate_batch_reasoning
from pipeline.honeypot_detector import detect_honeypots
from pipeline.jd_parser import DEFAULT_JD, parse_jd
from pipeline.scorer import rank_candidates
from pipeline.semantic_matcher import SemanticMatcher

# ─── App Setup ────────────────────────────────────────────────────────────────

app = FastAPI(
    title="AI Talent Match Engine",
    description="Intelligent candidate discovery and ranking system",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Global State ─────────────────────────────────────────────────────────────

class AppState:
    candidates: List[Dict[str, Any]] = []
    ranked_results: List[Dict[str, Any]] = []
    honeypot_scores: Dict[str, float] = {}
    last_run_stats: Dict[str, Any] = {}
    bm25: BM25Retriever = BM25Retriever()
    semantic: SemanticMatcher = SemanticMatcher()
    is_loaded: bool = False
    is_indexed: bool = False
    is_running: bool = False


state = AppState()
DATASET_PATH = os.path.join(os.path.dirname(__file__), "data", "candidates.jsonl")

# ─── Request/Response Models ──────────────────────────────────────────────────

class RankRequest(BaseModel):
    jd_text: Optional[str] = None
    use_default_jd: bool = True
    custom_weights: Optional[Dict[str, float]] = None
    top_n: int = 100


class JDUpload(BaseModel):
    title: str = ""
    company: str = ""
    description: str
    mandatory_skills: List[str] = []
    preferred_skills: List[str] = []
    experience_range: str = "5-9 years"
    disqualifiers: List[str] = []


# ─── Startup ──────────────────────────────────────────────────────────────────

def normalize_candidate(c: Any) -> Dict[str, Any]:
    if not isinstance(c, dict):
        return {}

    # Extract ID
    cid = str(c.get("candidate_id", ""))
    if not cid:
        import uuid
        cid = f"CAND_UNKNOWN_{uuid.uuid4().hex[:6]}"

    # Extract nested or flat profile fields
    profile = c.get("profile", {})
    if profile and isinstance(profile, dict):
        # It's the nested format
        name = str(profile.get("anonymized_name") or profile.get("name") or "Unknown")
        age = int(profile.get("age", 30) or 30)
        location = str(profile.get("location") or "Unknown")
        yoe_raw = profile.get("years_of_experience", 0)
        summary = str(profile.get("summary") or "")
    else:
        # Flat format
        name = str(c.get("name", "Unknown"))
        age = int(c.get("age", 30) or 30)
        location = str(c.get("location", "Unknown") or "Unknown")
        yoe_raw = c.get("years_of_experience", 0)
        summary = str(c.get("summary", "") or "")

    try:
        yoe = float(yoe_raw) if yoe_raw is not None else 0.0
    except (ValueError, TypeError):
        yoe = 0.0

    # Extract skills (could be list of strings or list of dicts)
    skills_raw = c.get("skills", [])
    skills = []
    if isinstance(skills_raw, list):
        for s in skills_raw:
            if isinstance(s, dict):
                val = s.get("name")
                if val:
                    skills.append(str(val))
            else:
                skills.append(str(s))
    elif isinstance(skills_raw, str):
        skills = [s.strip() for s in skills_raw.split(",") if s.strip()]

    # Extract certifications (could be list of strings or list of dicts)
    certs_raw = c.get("certifications", [])
    certs = []
    if isinstance(certs_raw, list):
        for crt in certs_raw:
            if isinstance(crt, dict):
                val = crt.get("name")
                if val:
                    certs.append(str(val))
            else:
                certs.append(str(crt))
    elif isinstance(certs_raw, str):
        certs = [crt.strip() for crt in certs_raw.split(",") if crt.strip()]

    # Extract languages
    langs_raw = c.get("languages", [])
    langs = []
    if isinstance(langs_raw, list):
        for l in langs_raw:
            if isinstance(l, dict):
                val = l.get("language")
                if val:
                    langs.append(str(val))
            else:
                langs.append(str(l))
    elif isinstance(langs_raw, str):
        langs = [l.strip() for l in langs_raw.split(",") if l.strip()]

    # Extract career history
    career_raw = c.get("career_history", [])
    career = []
    if isinstance(career_raw, list):
        for job in career_raw:
            if isinstance(job, dict):
                role = str(job.get("role") or job.get("title") or "Unknown")
                company = str(job.get("company", "Unknown") or "Unknown")
                start = str(job.get("start") or job.get("start_date") or "")
                end = str(job.get("end") or job.get("end_date") or "")
                dur_raw = job.get("duration_years")
                if dur_raw is not None:
                    try:
                        duration_years = float(dur_raw)
                    except (ValueError, TypeError):
                        duration_years = 1.0
                elif job.get("duration_months") is not None:
                    try:
                        duration_years = float(job.get("duration_months")) / 12.0
                    except (ValueError, TypeError):
                        duration_years = 1.0
                else:
                    duration_years = 1.0
                career.append({
                    "role": role,
                    "company": company,
                    "start": start,
                    "end": end,
                    "duration_years": duration_years
                })
            elif isinstance(job, list):
                role = str(job[0]) if len(job) > 0 else "Unknown"
                company = str(job[1]) if len(job) > 1 else "Unknown"
                start = str(job[2]) if len(job) > 2 else ""
                end = str(job[3]) if len(job) > 3 else ""
                try:
                    duration_years = float(job[4]) if len(job) > 4 else 1.0
                except (ValueError, TypeError):
                    duration_years = 1.0
                career.append({
                    "role": role,
                    "company": company,
                    "start": start,
                    "end": end,
                    "duration_years": duration_years
                })

    # Extract education
    edu_raw = c.get("education", {})
    edu_dict = {}
    if isinstance(edu_raw, list) and len(edu_raw) > 0:
        edu_dict = edu_raw[0]
    elif isinstance(edu_raw, dict):
        edu_dict = edu_raw

    if edu_dict:
        university = str(edu_dict.get("university") or edu_dict.get("institution") or "Unknown")
        degree = str(edu_dict.get("degree", "Unknown") or "Unknown")
        field = str(edu_dict.get("field") or edu_dict.get("field_of_study") or "Unknown")
        grad_raw = edu_dict.get("graduation_year") or edu_dict.get("end_year") or 2020
        try:
            graduation_year = int(grad_raw)
        except (ValueError, TypeError):
            graduation_year = 2020
        tier_raw = edu_dict.get("tier", 3)
        if isinstance(tier_raw, str):
            tier_raw = tier_raw.replace("tier_", "")
        try:
            tier = int(tier_raw)
        except (ValueError, TypeError):
            tier = 3
        education = {
            "university": university,
            "degree": degree,
            "field": field,
            "graduation_year": graduation_year,
            "tier": tier
        }
    else:
        education = {
            "university": "Unknown",
            "degree": "Unknown",
            "field": "Unknown",
            "graduation_year": 2020,
            "tier": 3
        }

    # Extract behavioral signals
    sigs_raw = c.get("behavioral_signals") or c.get("redrob_signals") or {}
    sigs = {}
    if isinstance(sigs_raw, dict):
        sigs = sigs_raw
    elif isinstance(sigs_raw, list):
        for item in sigs_raw:
            if isinstance(item, dict) and "name" in item and "value" in item:
                sigs[item["name"]] = item["value"]

    completeness = sigs.get("profile_completeness_score", 0.8)
    if completeness is None:
        completeness = 0.8
    else:
        try:
            completeness = float(completeness)
            if completeness > 1.0:
                completeness /= 100.0
        except (ValueError, TypeError):
            completeness = 0.8

    github = sigs.get("github_activity_score") or sigs.get("github_activity") or 50.0
    if github is None:
        github = 50.0
    else:
        try:
            github = float(github)
            if github < 0:
                github = 0.0
        except (ValueError, TypeError):
            github = 50.0

    open_to_work = sigs.get("open_to_work") or sigs.get("open_to_work_flag")
    open_to_work = bool(open_to_work) if open_to_work is not None else True

    views = sigs.get("profile_views") or sigs.get("profile_views_received_30d") or 100
    try:
        views = int(views)
    except (ValueError, TypeError):
        views = 100

    apps = sigs.get("applications_submitted") or sigs.get("applications_submitted_30d") or 10
    try:
        apps = int(apps)
    except (ValueError, TypeError):
        apps = 10

    saves = sigs.get("recruiter_saves") or sigs.get("saved_by_recruiters_30d") or 5
    try:
        saves = int(saves)
    except (ValueError, TypeError):
        saves = 5

    appearances = sigs.get("search_appearances") or sigs.get("search_appearance_30d") or 50
    try:
        appearances = int(appearances)
    except (ValueError, TypeError):
        appearances = 50

    response_rate = sigs.get("recruiter_response_rate", 0.5)
    try:
        response_rate = float(response_rate)
    except (ValueError, TypeError):
        response_rate = 0.5

    response_time = sigs.get("avg_response_time_hours", 24.0)
    try:
        response_time = float(response_time)
    except (ValueError, TypeError):
        response_time = 24.0

    endorsements = sigs.get("endorsements") or sigs.get("endorsements_received") or 0
    try:
        endorsements = int(endorsements)
    except (ValueError, TypeError):
        endorsements = 0

    notice = sigs.get("notice_period_days", 30)
    try:
        notice = int(notice)
    except (ValueError, TypeError):
        notice = 30

    salary = sigs.get("salary_expectation_lpa")
    if salary is None:
        salary_range = sigs.get("expected_salary_range_inr_lpa")
        if isinstance(salary_range, dict):
            min_sal = salary_range.get("min", 15.0)
            max_sal = salary_range.get("max", 15.0)
            try:
                salary = (float(min_sal) + float(max_sal)) / 2.0
            except (ValueError, TypeError):
                salary = 15.0
        else:
            salary = 15.0
    else:
        try:
            salary = float(salary)
        except (ValueError, TypeError):
            salary = 15.0

    work_mode = sigs.get("preferred_work_mode", "Hybrid")
    if isinstance(work_mode, str):
        if work_mode.lower() == "onsite":
            work_mode = "On-site"
        elif work_mode.lower() == "hybrid":
            work_mode = "Hybrid"
        elif work_mode.lower() in ["remote", "flexible"]:
            work_mode = "Remote"
    else:
        work_mode = "Hybrid"

    relocation = sigs.get("relocation_willingness") or sigs.get("willing_to_relocate")
    relocation = bool(relocation) if relocation is not None else True

    interview = sigs.get("interview_completion_rate", 0.5)
    try:
        interview = float(interview)
    except (ValueError, TypeError):
        interview = 0.5

    offer = sigs.get("offer_acceptance_rate", 0.8)
    if offer is None or float(offer) < 0:
        offer = 0.8
    else:
        try:
            offer = float(offer)
        except (ValueError, TypeError):
            offer = 0.8

    email_ver = sigs.get("email_verified") or sigs.get("verified_email")
    email_ver = bool(email_ver) if email_ver is not None else True

    phone_ver = sigs.get("phone_verified") or sigs.get("verified_phone")
    phone_ver = bool(phone_ver) if phone_ver is not None else True

    linkedin = sigs.get("linkedin_connected")
    linkedin = bool(linkedin) if linkedin is not None else True

    skill_ass = sigs.get("skill_assessment_scores", {})
    if isinstance(skill_ass, dict):
        normalized_ass = {}
        for k, v in skill_ass.items():
            try:
                v_float = float(v)
                if v_float > 1.0:
                    v_float /= 100.0
                normalized_ass[k] = v_float
            except (ValueError, TypeError):
                normalized_ass[k] = 0.5
        skill_ass = normalized_ass
    else:
        skill_ass = {}

    behavioral_signals = {
        "profile_completeness_score": completeness,
        "signup_date": str(sigs.get("signup_date", "2020-01-01") or "2020-01-01"),
        "last_active_date": str(sigs.get("last_active_date", "2024-01-01") or "2024-01-01"),
        "open_to_work": open_to_work,
        "profile_views": views,
        "applications_submitted": apps,
        "recruiter_response_rate": response_rate,
        "avg_response_time_hours": response_time,
        "skill_assessment_scores": skill_ass,
        "endorsements": endorsements,
        "notice_period_days": notice,
        "salary_expectation_lpa": salary,
        "preferred_work_mode": work_mode,
        "relocation_willingness": relocation,
        "github_activity_score": github,
        "search_appearances": appearances,
        "recruiter_saves": saves,
        "interview_completion_rate": interview,
        "offer_acceptance_rate": offer,
        "email_verified": email_ver,
        "phone_verified": phone_ver,
        "linkedin_connected": linkedin,
    }

    return {
        "candidate_id": cid,
        "name": name,
        "age": age,
        "location": location,
        "years_of_experience": yoe,
        "summary": summary,
        "skills": skills,
        "certifications": certs,
        "languages": langs,
        "career_history": career,
        "education": education,
        "behavioral_signals": behavioral_signals
    }


@app.on_event("startup")
async def startup_event():
    """Load dataset and build indexes on startup."""
    await _load_and_index()


async def _load_and_index():
    """Load candidates and build retrieval indexes."""
    if not os.path.exists(DATASET_PATH):
        print(f"[WARN] Dataset not found at {DATASET_PATH}")
        print("   Run: python backend/data/generate_dataset.py")
        return

    print(f"Loading candidates from {DATASET_PATH}...")
    t0 = time.time()
    state.candidates = []
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                state.candidates.append(normalize_candidate(json.loads(line)))

    state.is_loaded = True
    load_time = time.time() - t0
    print(f"[OK] Loaded {len(state.candidates):,} candidates in {load_time:.1f}s")

    # Build BM25 index
    print("Building BM25 index...")
    t1 = time.time()
    state.bm25.build_index(state.candidates)
    print(f"[OK] BM25 index built in {time.time()-t1:.1f}s")

    # Build Semantic index (optional, may take time)
    print("Building semantic index (this may take a few minutes)...")
    t2 = time.time()
    state.semantic.load_model()
    state.semantic.build_index(state.candidates)
    print(f"[OK] Semantic index built in {time.time()-t2:.1f}s")

    # Pre-compute honeypot scores
    print("Computing honeypot scores...")
    t3 = time.time()
    state.honeypot_scores = detect_honeypots(state.candidates)
    n_honeypots = sum(1 for s in state.honeypot_scores.values() if s >= 0.5)
    print(f"[OK] Honeypot detection done in {time.time()-t3:.1f}s -- {n_honeypots} suspicious profiles found")

    state.is_indexed = True
    print(f"\n[OK] System ready! Total startup: {time.time()-t0:.1f}s")


# ─── API Endpoints ────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "candidates_loaded": state.is_loaded,
        "indexes_ready": state.is_indexed,
        "n_candidates": len(state.candidates),
        "n_ranked": len(state.ranked_results),
    }


@app.post("/api/upload-dataset")
async def upload_dataset(file: UploadFile = File(...)):
    """Upload custom candidates dataset (.json or .jsonl)."""
    contents = await file.read()
    filename = file.filename.lower()
    
    candidates_list = []
    
    try:
        if filename.endswith(".jsonl"):
            # Parse line by line
            lines = contents.decode("utf-8").splitlines()
            for line in lines:
                line = line.strip()
                if line:
                    candidates_list.append(json.loads(line))
        elif filename.endswith(".json"):
            # Parse as single JSON object
            data = json.loads(contents.decode("utf-8"))
            if isinstance(data, list):
                candidates_list = data
            elif isinstance(data, dict) and "candidates" in data:
                candidates_list = data["candidates"]
            else:
                raise ValueError("JSON file must be an array of candidates or a dict with 'candidates' key.")
        else:
            raise HTTPException(status_code=400, detail="Only .json and .jsonl files are supported.")
            
        if not candidates_list:
            raise ValueError("No candidates found in the uploaded file.")
            
        # Basic validation — accept top-level OR nested profile.candidate_id
        for i, c in enumerate(candidates_list):
            has_id = (
                "candidate_id" in c
                or ("profile" in c and isinstance(c["profile"], dict) and "candidate_id" in c["profile"])
            )
            if not has_id:
                raise ValueError(
                    f"Record #{i+1} is missing 'candidate_id' (expected at top level or inside 'profile')."
                )
                
        # Save to DATASET_PATH
        os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
        with open(DATASET_PATH, "w", encoding="utf-8") as f:
            for c in candidates_list:
                f.write(json.dumps(c) + "\n")
                
        # Re-trigger indexing
        await _load_and_index()
        
        return {
            "success": True,
            "message": f"Successfully uploaded and indexed {len(candidates_list):,} candidates.",
            "n_candidates": len(candidates_list)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse dataset: {str(e)}")


@app.get("/api/stats")
def get_stats():
    """Dashboard statistics."""
    if not state.candidates:
        return {
            "total_candidates": 0,
            "top_score": 0,
            "avg_score": 0,
            "honeypots_detected": 0,
            "processing_time_seconds": 0,
            "top_100_count": 0,
        }

    n_honeypots = sum(1 for s in state.honeypot_scores.values() if s >= 0.5)
    scores = [r["score"] for r in state.ranked_results] if state.ranked_results else []

    return {
        "total_candidates": len(state.candidates),
        "top_score": round(max(scores), 2) if scores else 0,
        "avg_score": round(sum(scores) / len(scores), 2) if scores else 0,
        "honeypots_detected": n_honeypots,
        "processing_time_seconds": state.last_run_stats.get("processing_time", 0),
        "top_100_count": len(state.ranked_results),
        "score_distribution": _score_distribution(scores),
        "last_run": state.last_run_stats,
    }


@app.post("/api/rank")
async def rank(request: RankRequest):
    """Run the full ranking pipeline and return top 100 candidates."""
    if not state.is_loaded:
        raise HTTPException(status_code=503, detail="Dataset not loaded. Please generate the dataset first.")

    if state.is_running:
        raise HTTPException(status_code=429, detail="Ranking already in progress.")

    state.is_running = True
    t_start = time.time()

    try:
        # Parse JD
        if request.use_default_jd or not request.jd_text:
            parsed_jd = parse_jd(DEFAULT_JD)
        else:
            custom_jd = {"description": request.jd_text, **DEFAULT_JD}
            parsed_jd = parse_jd(custom_jd)

        # BM25 scores for all candidates
        print("Computing BM25 scores...")
        bm25_scores = state.bm25.get_scores(parsed_jd)

        # Two-stage retrieval: Select top 1,000 candidates by BM25 for semantic matching
        print("Filtering top 1,000 candidates using BM25...")
        candidate_bm25_pairs = list(zip(state.candidates, bm25_scores))
        candidate_bm25_pairs.sort(key=lambda x: x[1], reverse=True)
        
        shortlist_pairs = candidate_bm25_pairs[:1000]
        shortlist_candidates = [pair[0] for pair in shortlist_pairs]

        # Semantic scores (only for shortlist candidates for speed)
        print("Computing semantic scores for shortlist...")
        semantic_scores = state.semantic.get_scores_for_shortlist(shortlist_candidates, parsed_jd)

        # Rank
        print("Ranking candidates...")
        results = rank_candidates(
            state.candidates,
            parsed_jd,
            state.honeypot_scores,
            semantic_scores,
            bm25_scores,
            custom_weights=request.custom_weights,
            top_n=request.top_n,
        )

        # Add reasoning
        print("Generating explanations...")
        results = generate_batch_reasoning(results, parsed_jd.required_skills)

        state.ranked_results = results
        processing_time = round(time.time() - t_start, 1)

        state.last_run_stats = {
            "processing_time": processing_time,
            "n_candidates_scored": len(state.candidates),
            "top_score": results[0]["score"] if results else 0,
            "avg_score": round(sum(r["score"] for r in results) / len(results), 2) if results else 0,
            "honeypots_in_top100": sum(1 for r in results if r["breakdown"]["honeypot_probability"] >= 0.5),
        }

        print(f"[OK] Ranking complete in {processing_time}s")
        return {
            "success": True,
            "processing_time": processing_time,
            "total_candidates": len(state.candidates),
            "results": _serialize_results(results),
            "stats": state.last_run_stats,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        state.is_running = False


@app.post("/api/rank/custom-jd")
async def rank_custom_jd(jd: JDUpload, custom_weights: Optional[Dict[str, float]] = None):
    """Run ranking with a custom job description."""
    if not state.is_loaded:
        raise HTTPException(status_code=503, detail="Dataset not loaded.")

    jd_dict = {
        "title": jd.title,
        "company": jd.company,
        "description": jd.description,
        "mandatory_skills": jd.mandatory_skills or DEFAULT_JD["mandatory_skills"],
        "preferred_skills": jd.preferred_skills or DEFAULT_JD["preferred_skills"],
        "experience_range": jd.experience_range,
        "disqualifiers": jd.disqualifiers or DEFAULT_JD["disqualifiers"],
    }
    parsed_jd = parse_jd(jd_dict)

    request = RankRequest(use_default_jd=False, custom_weights=custom_weights)
    request.use_default_jd = False
    return await rank(request)


@app.get("/api/results")
def get_results(page: int = 1, page_size: int = 20, search: str = "", min_score: float = 0):
    """Get paginated ranking results with search and filter."""
    results = state.ranked_results

    if not results:
        return {"results": [], "total": 0, "page": page, "page_size": page_size}

    # Filter
    filtered = results
    if search:
        search_lower = search.lower()
        filtered = [
            r for r in results
            if search_lower in r["candidate_id"].lower()
            or search_lower in r["candidate"].get("name", "").lower()
            or search_lower in " ".join(r["candidate"].get("skills", [])).lower()
        ]
    if min_score > 0:
        filtered = [r for r in filtered if r["score"] >= min_score]

    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size
    page_results = filtered[start:end]

    return {
        "results": _serialize_results(page_results),
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size,
    }


@app.get("/api/candidates/{candidate_id}")
def get_candidate(candidate_id: str):
    """Get full candidate profile by ID."""
    # Search in ranked results first
    for result in state.ranked_results:
        if result["candidate_id"] == candidate_id:
            return {**_serialize_result(result), "full_profile": result["candidate"]}

    # Search in full dataset
    for c in state.candidates:
        if c["candidate_id"] == candidate_id:
            hp = state.honeypot_scores.get(candidate_id, 0.0)
            return {
                "candidate_id": candidate_id,
                "candidate": c,
                "honeypot_probability": hp,
                "ranked": False,
            }

    raise HTTPException(status_code=404, detail=f"Candidate {candidate_id} not found")


@app.get("/api/export/csv")
def export_csv():
    """Export top 100 results as CSV."""
    if not state.ranked_results:
        raise HTTPException(status_code=404, detail="No results to export. Run ranking first.")

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        "candidate_id", "rank", "score", "name", "years_of_experience",
        "location", "top_skills", "skill_score", "experience_score",
        "behavioral_score", "honeypot_probability", "reasoning"
    ])

    for r in state.ranked_results:
        c = r["candidate"]
        bd = r["breakdown"]
        top_skills = ", ".join(c.get("skills", [])[:8])
        writer.writerow([
            r["candidate_id"],
            r["rank"],
            r["score"],
            c.get("name", ""),
            c.get("years_of_experience", ""),
            c.get("location", ""),
            top_skills,
            round(bd.get("skill_score", 0) * 100, 1),
            round(bd.get("experience_score", 0) * 100, 1),
            round(bd.get("behavioral_score", 0) * 100, 1),
            round(bd.get("honeypot_probability", 0) * 100, 1),
            r.get("reasoning", ""),
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=top100_candidates.csv"},
    )


@app.get("/api/analytics/score-distribution")
def score_distribution():
    """Score distribution for analytics charts."""
    scores = [r["score"] for r in state.ranked_results]
    return {"distribution": _score_distribution(scores)}


@app.get("/api/analytics/skill-insights")
def skill_insights():
    """Most common skills among top 100 candidates."""
    if not state.ranked_results:
        return {"skills": []}

    from collections import Counter
    skill_counts = Counter()
    for r in state.ranked_results[:100]:
        for skill in r["candidate"].get("skills", []):
            skill_counts[skill] += 1

    return {
        "skills": [
            {"skill": skill, "count": count, "percentage": round(count / len(state.ranked_results) * 100, 1)}
            for skill, count in skill_counts.most_common(20)
        ]
    }


@app.get("/api/analytics/match-factors")
def match_factors():
    """Average contribution of each scoring factor."""
    if not state.ranked_results:
        return {"factors": []}

    n = len(state.ranked_results)
    totals = {
        "Skill Match": sum(r["breakdown"].get("skill_score", 0) for r in state.ranked_results),
        "Experience": sum(r["breakdown"].get("experience_score", 0) for r in state.ranked_results),
        "Behavioral": sum(r["breakdown"].get("behavioral_score", 0) for r in state.ranked_results),
        "Career Stability": sum(r["breakdown"].get("career_stability", 0) for r in state.ranked_results),
        "Education": sum(r["breakdown"].get("education_score", 0) for r in state.ranked_results),
    }

    return {
        "factors": [
            {"factor": k, "average": round(v / n, 4), "weight": _get_weight(k)}
            for k, v in totals.items()
        ]
    }


@app.get("/api/default-jd")
def get_default_jd():
    """Return the default job description."""
    return DEFAULT_JD


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _serialize_results(results):
    return [_serialize_result(r) for r in results]


def _serialize_result(r):
    c = r["candidate"]
    bd = r["breakdown"]
    sigs = c.get("behavioral_signals", {})
    return {
        "rank": r["rank"],
        "candidate_id": r["candidate_id"],
        "score": r["score"],
        "name": c.get("name", ""),
        "location": c.get("location", ""),
        "years_of_experience": c.get("years_of_experience", 0),
        "skills": c.get("skills", [])[:15],
        "top_skills": c.get("skills", [])[:6],
        "education": c.get("education", {}),
        "career_summary": _career_summary(c.get("career_history", [])),
        "certifications": c.get("certifications", [])[:3],
        "open_to_work": sigs.get("open_to_work", False),
        "notice_period_days": sigs.get("notice_period_days", 0),
        "github_score": sigs.get("github_activity_score", 0),
        "last_active": sigs.get("last_active_date", ""),
        "profile_completeness": sigs.get("profile_completeness_score", 0),
        "reasoning": r.get("reasoning", ""),
        "breakdown": {
            "skill_score": round(bd.get("skill_score", 0) * 100, 1),
            "experience_score": round(bd.get("experience_score", 0) * 100, 1),
            "behavioral_score": round(bd.get("behavioral_score", 0) * 100, 1),
            "career_stability": round(bd.get("career_stability", 0) * 100, 1),
            "education_score": round(bd.get("education_score", 0) * 100, 1),
            "github_score": round(bd.get("github_score", 0) * 100, 1),
            "semantic_score": round(bd.get("semantic_score", 0) * 100, 1),
            "honeypot_probability": round(bd.get("honeypot_probability", 0) * 100, 1),
            "total_penalty": round(bd.get("total_penalty", 0) * 100, 1),
        },
        "flags": {
            "is_honeypot": bd.get("honeypot_probability", 0) >= 0.5,
            "is_suspicious": bd.get("honeypot_probability", 0) >= 0.3,
            "is_inactive": bd.get("penalty_inactive", 0) < -0.05,
            "has_long_notice": sigs.get("notice_period_days", 0) >= 90,
        },
    }


def _career_summary(career: list) -> str:
    if not career:
        return "No career history"
    latest = career[0]
    return f"{latest.get('role', 'Unknown')} at {latest.get('company', 'Unknown')}"


def _score_distribution(scores: list) -> list:
    if not scores:
        return []
    buckets = list(range(0, 105, 5))
    distribution = []
    for i in range(len(buckets) - 1):
        lo, hi = buckets[i], buckets[i + 1]
        count = sum(1 for s in scores if lo <= s < hi)
        distribution.append({"range": f"{lo}-{hi}", "count": count})
    return distribution


def _get_weight(factor: str) -> float:
    weights = {
        "Skill Match": 0.40,
        "Experience": 0.25,
        "Behavioral": 0.20,
        "Career Stability": 0.10,
        "Education": 0.05,
    }
    return weights.get(factor, 0.0)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
