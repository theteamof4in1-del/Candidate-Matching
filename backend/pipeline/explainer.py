"""
Explainability System
Generates human-readable reasoning for candidate rankings.
Rule-based — no LLM calls, no hallucination.
"""
from typing import Any, Dict, List


def generate_reasoning(
    candidate: Dict[str, Any],
    breakdown: Dict[str, float],
    parsed_jd_required_skills: List[str],
    rank: int,
) -> str:
    """
    Generate a concise, factual explanation for a candidate's ranking.
    Mentions strengths and concerns based on actual score data.
    """
    strengths = []
    concerns = []

    skills = set(candidate.get("skills", []))
    yoe = candidate.get("years_of_experience", 0)
    sigs = candidate.get("behavioral_signals", {})
    career = candidate.get("career_history", [])

    required_set = set(parsed_jd_required_skills)

    # ── Strengths ──────────────────────────────────────────────────────────────
    # Skill match
    matched = skills & required_set
    if len(matched) >= 8:
        strengths.append(f"Excellent skill coverage — matches {len(matched)}/{len(required_set)} required skills including {_top_skills(matched, 3)}")
    elif len(matched) >= 5:
        strengths.append(f"Strong skill alignment — covers {len(matched)}/{len(required_set)} required skills ({_top_skills(matched, 3)})")
    elif len(matched) >= 3:
        strengths.append(f"Partial skill match on {_top_skills(matched, 3)}")

    # Experience
    if breakdown.get("experience_score", 0) >= 0.80:
        strengths.append(f"{yoe} years of relevant ML/AI experience — ideal for this role")
    elif breakdown.get("experience_score", 0) >= 0.60:
        strengths.append(f"{yoe} years of experience in the right direction")

    # GitHub / Open source
    github = sigs.get("github_activity_score", 0)
    if github >= 70:
        strengths.append(f"High GitHub activity score ({github:.0f}/100) — demonstrates active coding")
    elif github >= 40:
        strengths.append(f"Good GitHub activity ({github:.0f}/100)")

    # Behavioral signals
    response_rate = sigs.get("recruiter_response_rate", 0)
    if response_rate >= 0.75:
        strengths.append(f"Strong recruiter engagement (response rate: {response_rate:.0%})")

    interview_rate = sigs.get("interview_completion_rate", 0)
    if interview_rate >= 0.70:
        strengths.append(f"High interview completion rate ({interview_rate:.0%})")

    # Active status
    open_to_work = sigs.get("open_to_work", False)
    if open_to_work:
        strengths.append("Currently open to work")

    # Preferred skills
    preferred_top = {"LoRA", "QLoRA", "PEFT", "Learning-to-rank", "Open-source contributions"}
    pref_matched = skills & preferred_top
    if pref_matched:
        strengths.append(f"Preferred skills: {', '.join(sorted(pref_matched)[:3])}")

    # Certifications
    certs = candidate.get("certifications", [])
    if len(certs) >= 3:
        strengths.append(f"{len(certs)} relevant certifications including {certs[0]}")

    # ── Concerns ───────────────────────────────────────────────────────────────
    # Notice period
    notice = sigs.get("notice_period_days", 0)
    if notice >= 90:
        concerns.append(f"Long notice period ({notice} days) — may delay joining")
    elif notice >= 60:
        concerns.append(f"60-day notice period")

    # Inactivity
    if breakdown.get("penalty_inactive", 0) < -0.05:
        concerns.append("Profile appears inactive — last activity was several months ago")

    # Low GitHub
    if github < 10 and yoe >= 5:
        concerns.append(f"Low GitHub activity ({github:.0f}/100) for a senior candidate — limited open-source visibility")

    # Missing core skills
    missing = required_set - skills
    if len(missing) >= 6:
        concerns.append(f"Missing {len(missing)} required skills including {_top_skills(missing, 3)}")
    elif len(missing) >= 3:
        concerns.append(f"Skill gaps in: {_top_skills(missing, 3)}")

    # Honeypot warning
    hp = breakdown.get("honeypot_probability", 0)
    if hp >= 0.5:
        concerns.append(f"⚠️ Suspicious profile signals detected (honeypot probability: {hp:.0%})")
    elif hp >= 0.3:
        concerns.append(f"Minor profile anomalies detected")

    # Disqualifier penalty
    if breakdown.get("penalty_suspicious", 0) < -0.10:
        concerns.append("Profile matches one or more disqualifier patterns")

    # Over-experienced
    if yoe > 12:
        concerns.append(f"May be over-experienced ({yoe} years) — culture and role fit worth validating")

    # ── Assemble Reasoning ────────────────────────────────────────────────────
    score = breakdown.get("final_score", 0)

    if not strengths:
        strengths = ["Candidate meets baseline requirements"]

    reasoning_parts = []

    # Lead with experience and skills
    if strengths:
        reasoning_parts.append(strengths[0])

    if len(strengths) > 1:
        reasoning_parts.append("; ".join(strengths[1:min(4, len(strengths))]))

    if concerns:
        concern_str = "; ".join(concerns[:2])
        reasoning_parts.append(f"Note: {concern_str}")

    return ". ".join(reasoning_parts) + "."


def _top_skills(skill_set: set, n: int) -> str:
    """Return top N skills from a set as a readable string."""
    priority = [
        "Embeddings", "Retrieval systems", "Ranking systems", "LLMs", "Fine tuning",
        "Vector databases", "NDCG", "MAP", "MRR", "A/B testing", "Python",
        "FAISS", "LoRA", "QLoRA", "PEFT", "Learning-to-rank",
    ]
    ordered = [s for s in priority if s in skill_set]
    remaining = [s for s in sorted(skill_set) if s not in ordered]
    combined = (ordered + remaining)[:n]
    return ", ".join(combined) if combined else "various skills"


def generate_batch_reasoning(
    ranked_results: List[Dict[str, Any]],
    parsed_jd_required_skills: List[str],
) -> List[Dict[str, Any]]:
    """Add reasoning to all ranked results in place."""
    for result in ranked_results:
        result["reasoning"] = generate_reasoning(
            result["candidate"],
            result["breakdown"],
            parsed_jd_required_skills,
            result["rank"],
        )
    return ranked_results
