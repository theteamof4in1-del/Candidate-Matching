"""
Candidate Scoring Engine
Final weighted formula combining all signals into a single ranking score.
"""
from typing import Any, Dict, List, Tuple

from pipeline.feature_extractor import compute_composite_scores, extract_features
from pipeline.jd_parser import ParsedJD

# ── Scoring Weights ────────────────────────────────────────────────────────────
WEIGHT_SKILL = 0.40
WEIGHT_EXPERIENCE = 0.25
WEIGHT_BEHAVIORAL = 0.20
WEIGHT_CAREER_STABILITY = 0.10
WEIGHT_EDUCATION = 0.05

# ── Penalties ──────────────────────────────────────────────────────────────────
PENALTY_LONG_NOTICE = -0.10
PENALTY_INACTIVE = -0.15
PENALTY_SUSPICIOUS = -0.20
PENALTY_HONEYPOT = -0.30

# ── Semantic / BM25 Boost ──────────────────────────────────────────────────────
RETRIEVAL_BOOST_WEIGHT = 0.08  # Small semantic boost on top of structured score


def compute_final_score(
    candidate: Dict[str, Any],
    parsed_jd: ParsedJD,
    honeypot_prob: float = 0.0,
    semantic_score: float = 0.0,
    bm25_score: float = 0.0,
    custom_weights: Dict[str, float] = None,
) -> Tuple[float, Dict[str, float]]:
    """
    Compute final candidate score.
    Returns (final_score, score_breakdown).
    """
    # Override weights if custom weights provided
    w_skill = custom_weights.get("skill", WEIGHT_SKILL) if custom_weights else WEIGHT_SKILL
    w_exp = custom_weights.get("experience", WEIGHT_EXPERIENCE) if custom_weights else WEIGHT_EXPERIENCE
    w_behav = custom_weights.get("behavioral", WEIGHT_BEHAVIORAL) if custom_weights else WEIGHT_BEHAVIORAL
    w_career = custom_weights.get("career_stability", WEIGHT_CAREER_STABILITY) if custom_weights else WEIGHT_CAREER_STABILITY
    w_edu = custom_weights.get("education", WEIGHT_EDUCATION) if custom_weights else WEIGHT_EDUCATION

    # Extract features
    raw_features = extract_features(candidate, parsed_jd)
    composite = compute_composite_scores(raw_features)

    skill_score = composite["skill_score"]
    experience_score = composite["experience_score"]
    behavioral_score = composite["behavioral_score"]
    career_stability = composite["career_stability"]
    education_score = composite["education_score"]

    # ── Base Score ────────────────────────────────────────────────────────────
    base_score = (
        w_skill * skill_score +
        w_exp * experience_score +
        w_behav * behavioral_score +
        w_career * career_stability +
        w_edu * education_score
    )

    # ── Retrieval Boost ───────────────────────────────────────────────────────
    hybrid_retrieval = 0.5 * bm25_score + 0.5 * semantic_score
    retrieval_boost = RETRIEVAL_BOOST_WEIGHT * hybrid_retrieval

    # ── Developer Bonus ───────────────────────────────────────────────────────
    github_bonus = 0.03 * composite["github_score"]

    raw_score = base_score + retrieval_boost + github_bonus

    # ── Penalties ─────────────────────────────────────────────────────────────
    penalties = {}

    # Notice period penalty
    notice_score = composite["notice_period_score"]
    if notice_score < 0.40:  # > 60 days notice
        penalties["long_notice"] = PENALTY_LONG_NOTICE * (1.0 - notice_score)
    else:
        penalties["long_notice"] = 0.0

    # Inactivity penalty
    activity_score = raw_features.get("activity_score", 1.0)
    if activity_score < 0.40:
        penalties["inactive"] = PENALTY_INACTIVE * (1.0 - activity_score)
    else:
        penalties["inactive"] = 0.0

    # Disqualifier penalty
    disq = composite["disqualifier_penalty"]
    if disq > 0:
        penalties["suspicious"] = PENALTY_SUSPICIOUS * disq
    else:
        penalties["suspicious"] = 0.0

    # Honeypot penalty
    if honeypot_prob > 0.3:
        penalties["honeypot"] = PENALTY_HONEYPOT * honeypot_prob
    else:
        penalties["honeypot"] = 0.0

    total_penalty = sum(penalties.values())
    final_score = max(raw_score + total_penalty, 0.0)
    final_score = min(final_score, 1.0)

    breakdown = {
        "final_score": round(final_score, 4),
        "base_score": round(base_score, 4),
        "skill_score": round(skill_score, 4),
        "experience_score": round(experience_score, 4),
        "behavioral_score": round(behavioral_score, 4),
        "career_stability": round(career_stability, 4),
        "education_score": round(education_score, 4),
        "github_score": round(composite["github_score"], 4),
        "semantic_score": round(semantic_score, 4),
        "bm25_score": round(bm25_score, 4),
        "hybrid_retrieval_score": round(hybrid_retrieval, 4),
        "honeypot_probability": round(honeypot_prob, 4),
        "penalty_long_notice": round(penalties["long_notice"], 4),
        "penalty_inactive": round(penalties["inactive"], 4),
        "penalty_suspicious": round(penalties["suspicious"], 4),
        "penalty_honeypot": round(penalties["honeypot"], 4),
        "total_penalty": round(total_penalty, 4),
    }

    return final_score, breakdown


def rank_candidates(
    candidates: List[Dict[str, Any]],
    parsed_jd: ParsedJD,
    honeypot_scores: Dict[str, float],
    semantic_scores: Dict[str, float],
    bm25_scores: Dict[str, float],
    custom_weights: Dict[str, float] = None,
    top_n: int = 100,
) -> List[Dict[str, Any]]:
    """
    Score and rank all candidates, return top_n.
    """
    print(f"  Scoring {len(candidates):,} candidates...")
    scored = []

    for i, candidate in enumerate(candidates):
        cid = candidate["candidate_id"]
        hp = honeypot_scores.get(cid, 0.0)
        sem = semantic_scores.get(cid, 0.0)
        bm25 = bm25_scores[i] if isinstance(bm25_scores, list) else bm25_scores.get(cid, 0.0)

        final_score, breakdown = compute_final_score(
            candidate, parsed_jd, hp, sem, bm25, custom_weights
        )
        scored.append((final_score, candidate, breakdown))

    # Sort by score descending
    scored.sort(key=lambda x: x[0], reverse=True)

    # Build top 100 results
    results = []
    seen_ids = set()
    rank = 1

    for final_score, candidate, breakdown in scored:
        cid = candidate["candidate_id"]
        if cid in seen_ids:
            continue
        seen_ids.add(cid)

        results.append({
            "rank": rank,
            "candidate_id": cid,
            "score": round(final_score * 100, 2),  # Convert to 0-100 scale
            "score_raw": final_score,
            "breakdown": breakdown,
            "candidate": candidate,
        })

        rank += 1
        if rank > top_n:
            break

    print(f"  Ranking complete. Top score: {results[0]['score']:.2f}/100" if results else "  No results.")
    return results
