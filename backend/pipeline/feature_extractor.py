"""
Candidate Feature Extraction Engine
Transforms raw candidate JSON profiles into normalized feature vectors.
"""
import math
from datetime import datetime
from typing import Any, Dict, List

from pipeline.jd_parser import (
    CONSULTING_ROLES, DISQUALIFIER_SIGNALS, LANGCHAIN_SKILLS,
    RESEARCH_ONLY_SKILLS, ParsedJD
)

NOW = datetime(2024, 6, 1)

TIER_SCORES = {1: 1.0, 2: 0.75, 3: 0.50}

AI_ML_ROLES = {
    "ML Engineer", "Senior ML Engineer", "AI Engineer", "Senior AI Engineer",
    "Research Scientist", "Applied Scientist", "NLP Engineer",
    "Computer Vision Engineer", "MLOps Engineer", "Research Engineer",
    "Data Scientist", "Senior Data Scientist", "Principal Engineer", "Staff Engineer"
}


def extract_features(candidate: Dict[str, Any], parsed_jd: ParsedJD) -> Dict[str, float]:
    """Extract normalized feature vector from a candidate profile."""
    skills = set(candidate.get("skills", []))
    yoe = candidate.get("years_of_experience", 0)
    career = candidate.get("career_history", [])
    edu = candidate.get("education", {})
    sigs = candidate.get("behavioral_signals", {})
    certs = candidate.get("certifications", [])

    features = {}

    # ── Skill Features ────────────────────────────────────────────────────────
    features["skill_match_score"] = _skill_match(skills, parsed_jd)
    features["skill_proficiency_score"] = _skill_proficiency(sigs)
    features["skill_breadth_score"] = _skill_breadth(skills)
    features["preferred_skill_score"] = _preferred_skill_match(skills, parsed_jd)
    features["certification_score"] = min(len(certs) / 5.0, 1.0)

    # ── Experience Features ───────────────────────────────────────────────────
    features["yoe_score"] = _yoe_score(yoe, parsed_jd)
    features["role_relevance_score"] = _role_relevance(career)
    features["career_consistency_score"] = _career_consistency(career)
    features["career_progression_score"] = _career_progression(career)

    # ── Education Features ────────────────────────────────────────────────────
    features["education_tier_score"] = TIER_SCORES.get(edu.get("tier", 3), 0.5)
    features["degree_relevance_score"] = _degree_relevance(edu)

    # ── Behavioral Features ───────────────────────────────────────────────────
    features["activity_score"] = _activity_score(sigs)
    features["engagement_score"] = _engagement_score(sigs)
    features["response_score"] = sigs.get("recruiter_response_rate", 0.5)
    features["interview_completion_score"] = sigs.get("interview_completion_rate", 0.5)
    features["offer_acceptance_score"] = sigs.get("offer_acceptance_rate", 0.5)
    features["profile_completeness"] = sigs.get("profile_completeness_score", 0.5)
    features["verification_score"] = _verification_score(sigs)

    # ── Availability Features ─────────────────────────────────────────────────
    features["notice_period_score"] = _notice_score(sigs)
    features["relocation_score"] = 1.0 if sigs.get("relocation_willingness") else 0.4
    features["open_to_work_score"] = 1.0 if sigs.get("open_to_work") else 0.2

    # ── Developer Activity ────────────────────────────────────────────────────
    features["github_score"] = sigs.get("github_activity_score", 0) / 100.0
    features["endorsement_score"] = min(sigs.get("endorsements", 0) / 100.0, 1.0)

    # ── Disqualifier Signals ──────────────────────────────────────────────────
    features["disqualifier_penalty"] = _disqualifier_penalty(skills, career, sigs, yoe)

    return features


def _skill_match(skills: set, parsed_jd: ParsedJD) -> float:
    """Weighted match of candidate skills against mandatory JD skills."""
    required = set(parsed_jd.required_skills)
    weight_map = parsed_jd.weight_map

    if not required:
        return 0.5

    total_weight = sum(weight_map.get(s, 0.5) for s in required)
    matched_weight = sum(weight_map.get(s, 0.5) for s in required if s in skills)

    # Also partial credit for skill synonyms
    synonyms = {
        "Retrieval systems": ["Elasticsearch", "OpenSearch", "BM25", "Information retrieval"],
        "Vector databases": ["FAISS", "Pinecone", "Weaviate", "Qdrant", "ChromaDB", "Milvus", "pgvector"],
        "Fine tuning": ["LoRA", "QLoRA", "PEFT", "RLHF", "DPO"],
        "LLMs": ["GPT", "LLaMA", "Mistral", "Falcon", "Claude", "Transformers", "BERT"],
        "Evaluation metrics": ["NDCG", "MAP", "MRR", "Precision@K", "Recall@K"],
    }
    for req_skill, syns in synonyms.items():
        if req_skill not in skills and any(s in skills for s in syns):
            bonus = weight_map.get(req_skill, 0.5) * 0.6
            matched_weight += bonus

    return min(matched_weight / max(total_weight, 1e-6), 1.0)


def _preferred_skill_match(skills: set, parsed_jd: ParsedJD) -> float:
    preferred = set(parsed_jd.preferred_skills)
    if not preferred:
        return 0.5
    matched = len(skills & preferred)
    return min(matched / len(preferred), 1.0)


def _skill_proficiency(sigs: dict) -> float:
    """Average skill assessment score where available."""
    scores = sigs.get("skill_assessment_scores", {})
    if not scores:
        return 0.5
    return sum(scores.values()) / len(scores)


def _skill_breadth(skills: set) -> float:
    """Reward diverse skills, penalize extreme stuffing."""
    n = len(skills)
    if n <= 5:
        return n / 20.0
    if n <= 25:
        return 0.25 + (n - 5) / 25.0
    if n <= 40:
        return 1.0
    # Too many skills → keyword stuffer signal
    return max(1.0 - (n - 40) * 0.03, 0.3)


def _yoe_score(yoe: int, parsed_jd: ParsedJD) -> float:
    """Score years of experience against JD requirements."""
    lo, hi = parsed_jd.experience_min, parsed_jd.experience_max
    if yoe < 1:
        return 0.1
    if lo <= yoe <= hi:
        # Perfect range
        mid = (lo + hi) / 2
        return 1.0 - abs(yoe - mid) / (hi - lo + 1) * 0.1
    if yoe < lo:
        shortfall = lo - yoe
        return max(1.0 - shortfall * 0.15, 0.1)
    # Over-experienced: slight penalty
    excess = yoe - hi
    return max(1.0 - excess * 0.05, 0.7)


def _role_relevance(career: list) -> float:
    """How relevant are the roles in the candidate's career?"""
    if not career:
        return 0.0
    relevant = sum(1 for job in career if job.get("role") in AI_ML_ROLES)
    return min(relevant / max(len(career), 1), 1.0)


def _career_consistency(career: list) -> float:
    """Penalize frequent job-hopping (< 1 year tenures)."""
    if not career:
        return 0.5
    short_stints = sum(1 for job in career if job.get("duration_years", 2) < 1)
    ratio = short_stints / len(career)
    return max(1.0 - ratio * 0.8, 0.1)


def _career_progression(career: list) -> float:
    """Reward upward career trajectory."""
    if len(career) < 2:
        return 0.6
    seniority_map = {
        "Junior": 1, "Associate": 2, "Engineer": 3, "Senior": 4,
        "Lead": 5, "Principal": 6, "Staff": 7, "Director": 8,
        "VP": 9, "CTO": 10,
    }

    def role_level(role: str) -> int:
        for key, val in seniority_map.items():
            if key.lower() in role.lower():
                return val
        return 3  # default: engineer level

    levels = [role_level(j.get("role", "")) for j in career]
    # Career should be going up over time (career list is in reverse chronological order)
    if len(levels) >= 2 and levels[0] >= levels[-1]:
        return 0.85
    return 0.6


def _degree_relevance(edu: dict) -> float:
    relevant_fields = {"Computer Science", "Electronics", "Information Technology",
                       "Mathematics", "Statistics"}
    field = edu.get("field", "")
    degree = edu.get("degree", "")
    score = 0.8 if field in relevant_fields else 0.4
    if degree in ["M.Tech", "M.S.", "Ph.D"]:
        score = min(score + 0.15, 1.0)
    return score


def _activity_score(sigs: dict) -> float:
    """How recently active is the candidate?"""
    last_active_str = sigs.get("last_active_date", "")
    if not last_active_str:
        return 0.3
    try:
        last_active = datetime.strptime(last_active_str, "%Y-%m-%d")
        days_inactive = (NOW - last_active).days
        if days_inactive < 30:
            return 1.0
        if days_inactive < 90:
            return 0.85
        if days_inactive < 180:
            return 0.65
        if days_inactive < 365:
            return 0.40
        return 0.15
    except Exception:
        return 0.3


def _engagement_score(sigs: dict) -> float:
    """Composite engagement from views, applications, saves."""
    views = min(sigs.get("profile_views", 0) / 2000.0, 1.0)
    apps = min(sigs.get("applications_submitted", 0) / 50.0, 1.0)
    saves = min(sigs.get("recruiter_saves", 0) / 30.0, 1.0)
    appearances = min(sigs.get("search_appearances", 0) / 200.0, 1.0)
    return (views * 0.2 + apps * 0.3 + saves * 0.3 + appearances * 0.2)


def _verification_score(sigs: dict) -> float:
    score = 0.0
    if sigs.get("email_verified"):
        score += 0.4
    if sigs.get("phone_verified"):
        score += 0.3
    if sigs.get("linkedin_connected"):
        score += 0.3
    return score


def _notice_score(sigs: dict) -> float:
    """Lower notice period is better."""
    days = sigs.get("notice_period_days", 60)
    if days == 0:
        return 1.0
    if days <= 15:
        return 0.95
    if days <= 30:
        return 0.85
    if days <= 45:
        return 0.70
    if days <= 60:
        return 0.55
    if days <= 90:
        return 0.35
    return 0.2


def _disqualifier_penalty(skills: set, career: list, sigs: dict, yoe: int) -> float:
    """Compute total disqualifier penalty score."""
    penalty = 0.0
    roles_in_career = {j.get("role", "") for j in career}

    # 1. Pure research background (no production role, only research titles)
    research_roles = {"Research Scientist", "AI Researcher", "Research Engineer"}
    if roles_in_career and roles_in_career.issubset(research_roles):
        penalty += DISQUALIFIER_SIGNALS["pure_research"]

    # 2. LangChain-only recent profile
    if LANGCHAIN_SKILLS.issubset(skills) and not {"Embeddings", "FAISS", "Fine tuning"} & skills:
        penalty += DISQUALIFIER_SIGNALS["langchain_only"]

    # 3. Senior not coding recently (high YoE + low github + inactive)
    github = sigs.get("github_activity_score", 0)
    activity = _activity_score(sigs)
    if yoe >= 8 and github < 10 and activity < 0.4:
        penalty += DISQUALIFIER_SIGNALS["not_coding"]

    # 4. Consulting-only career
    if roles_in_career and roles_in_career.issubset(CONSULTING_ROLES):
        penalty += DISQUALIFIER_SIGNALS["consulting_only"]

    return min(penalty, 0.80)


def compute_composite_scores(features: Dict[str, float]) -> Dict[str, float]:
    """Aggregate raw features into composite dimension scores."""
    skill_score = (
        features["skill_match_score"] * 0.55 +
        features["preferred_skill_score"] * 0.20 +
        features["skill_proficiency_score"] * 0.15 +
        features["certification_score"] * 0.10
    )

    experience_score = (
        features["yoe_score"] * 0.40 +
        features["role_relevance_score"] * 0.35 +
        features["career_progression_score"] * 0.25
    )

    behavioral_score = (
        features["activity_score"] * 0.25 +
        features["engagement_score"] * 0.20 +
        features["response_score"] * 0.20 +
        features["interview_completion_score"] * 0.15 +
        features["profile_completeness"] * 0.10 +
        features["verification_score"] * 0.10
    )

    career_stability = (
        features["career_consistency_score"] * 0.60 +
        features["career_progression_score"] * 0.40
    )

    education_score = (
        features["education_tier_score"] * 0.60 +
        features["degree_relevance_score"] * 0.40
    )

    return {
        "skill_score": round(min(skill_score, 1.0), 4),
        "experience_score": round(min(experience_score, 1.0), 4),
        "behavioral_score": round(min(behavioral_score, 1.0), 4),
        "career_stability": round(min(career_stability, 1.0), 4),
        "education_score": round(min(education_score, 1.0), 4),
        "github_score": round(features["github_score"], 4),
        "notice_period_score": round(features["notice_period_score"], 4),
        "disqualifier_penalty": round(features["disqualifier_penalty"], 4),
    }
