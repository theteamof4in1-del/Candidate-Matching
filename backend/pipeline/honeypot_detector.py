"""
Honeypot Detection System
Detects fake, suspicious, or misleading candidate profiles.
"""
import math
from datetime import datetime
from typing import Any, Dict, List, Tuple

NOW = datetime(2024, 6, 1)


def detect_honeypots(candidates: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Analyze all candidates and return a dict of candidate_id -> honeypot_probability.
    Uses population-level statistics to detect outliers.
    """
    # Compute population statistics for anomaly detection
    skill_counts = [len(c.get("skills", [])) for c in candidates]
    view_counts = [c.get("behavioral_signals", {}).get("profile_views", 0) for c in candidates]
    app_counts = [c.get("behavioral_signals", {}).get("applications_submitted", 0) for c in candidates]
    github_scores = [c.get("behavioral_signals", {}).get("github_activity_score", 0) for c in candidates]

    skill_mean, skill_std = _mean_std(skill_counts)
    view_mean, view_std = _mean_std(view_counts)
    app_mean, app_std = _mean_std(app_counts)

    # Build behavioral signature set to detect twins
    behavioral_signatures: Dict[str, List[str]] = {}

    results = {}
    for c in candidates:
        cid = c["candidate_id"]
        sig = _behavioral_signature(c)
        behavioral_signatures.setdefault(sig, []).append(cid)
        results[cid] = 0.0  # init

    # Mark behavioral twins
    twin_ids = set()
    for sig, ids in behavioral_signatures.items():
        if len(ids) > 1:
            for cid in ids:
                twin_ids.add(cid)

    # Score each candidate
    for c in candidates:
        cid = c["candidate_id"]
        score = _compute_honeypot_score(
            c, skill_mean, skill_std, view_mean, view_std,
            app_mean, app_std, cid in twin_ids
        )
        results[cid] = round(min(score, 1.0), 4)

    return results


def _compute_honeypot_score(
    c: Dict[str, Any],
    skill_mean: float, skill_std: float,
    view_mean: float, view_std: float,
    app_mean: float, app_std: float,
    is_twin: bool
) -> float:
    """Compute honeypot probability for a single candidate."""
    score = 0.0
    sigs = c.get("behavioral_signals", {})
    skills = c.get("skills", [])
    career = c.get("career_history", [])
    yoe = c.get("years_of_experience", 0)
    age = c.get("age", 25)

    # ── 1. Keyword Stuffing ──────────────────────────────────────────────────
    n_skills = len(skills)
    if skill_std > 0:
        z_skills = (n_skills - skill_mean) / skill_std
        if z_skills > 3.0:
            score += 0.40
        elif z_skills > 2.0:
            score += 0.20
        elif z_skills > 1.5:
            score += 0.10

    # High skills count + low assessment scores → stuffing
    assessment_scores = sigs.get("skill_assessment_scores", {})
    if n_skills > 30 and assessment_scores:
        avg_assessment = sum(assessment_scores.values()) / len(assessment_scores)
        if avg_assessment < 0.5:
            score += 0.25

    # ── 2. Impossible Career Timeline ────────────────────────────────────────
    # YoE exceeds physical limit (age - 18)
    if yoe > max(age - 18, 0) + 2:
        score += 0.50

    # Overlapping job dates
    if _has_overlapping_dates(career):
        score += 0.35

    # Impossibly high YoE for age
    if yoe >= 25 and age < 45:
        score += 0.30

    # ── 3. Fake Behavioral Patterns ──────────────────────────────────────────
    # Extremely high views but zero applications
    views = sigs.get("profile_views", 0)
    apps = sigs.get("applications_submitted", 0)
    if views > 5000 and apps == 0:
        score += 0.35
    elif views > 10000 and apps < 3:
        score += 0.45

    # Bot-like view/application ratio
    if apps > 0 and views / apps > 500:
        score += 0.20
    elif apps == 0 and views > view_mean + 3 * view_std:
        score += 0.25

    # Extremely low response rate despite high views
    response_rate = sigs.get("recruiter_response_rate", 0.5)
    if views > 2000 and response_rate < 0.05:
        score += 0.15

    # ── 4. Behavioral Twin Detection ─────────────────────────────────────────
    if is_twin:
        score += 0.30

    # ── 5. Verification Red Flags ─────────────────────────────────────────────
    # Perfect profile completeness but nothing verified
    completeness = sigs.get("profile_completeness_score", 0)
    email_verified = sigs.get("email_verified", False)
    phone_verified = sigs.get("phone_verified", False)
    if completeness > 0.95 and not email_verified and not phone_verified:
        score += 0.20

    # ── 6. Inconsistent GitHub Activity ──────────────────────────────────────
    github = sigs.get("github_activity_score", 0)
    if n_skills > 20 and github < 5:
        # Claims many technical skills but no GitHub activity
        score += 0.15

    # ── 7. Interview/Offer Inconsistency ─────────────────────────────────────
    interview_rate = sigs.get("interview_completion_rate", 0.5)
    offer_rate = sigs.get("offer_acceptance_rate", 0.5)
    # High offers but zero interviews completed → suspicious
    if offer_rate > 0.9 and interview_rate < 0.1:
        score += 0.20

    return score


def _has_overlapping_dates(career: list) -> bool:
    """Check for overlapping job date ranges."""
    if len(career) < 2:
        return False

    periods = []
    for job in career:
        try:
            start = datetime.strptime(job.get("start", "2020-01-01"), "%Y-%m-%d")
            end_str = job.get("end")
            end = datetime.strptime(end_str, "%Y-%m-%d") if end_str else NOW
            periods.append((start, end))
        except Exception:
            continue

    periods.sort(key=lambda x: x[0])
    for i in range(1, len(periods)):
        if periods[i][0] < periods[i - 1][1]:
            return True
    return False


def _behavioral_signature(c: Dict[str, Any]) -> str:
    """Create a signature string for behavioral twin detection."""
    sigs = c.get("behavioral_signals", {})
    # Round to reduce floating point noise
    return "|".join([
        str(round(sigs.get("profile_completeness_score", 0), 2)),
        str(sigs.get("applications_submitted", 0)),
        str(round(sigs.get("recruiter_response_rate", 0), 2)),
        str(round(sigs.get("github_activity_score", 0), 1)),
        str(sigs.get("profile_views", 0)),
        str(sigs.get("interview_completion_rate", 0)),
        sigs.get("last_active_date", ""),
    ])


def _mean_std(values: list) -> Tuple[float, float]:
    if not values:
        return 0.0, 1.0
    n = len(values)
    mean = sum(values) / n
    variance = sum((x - mean) ** 2 for x in values) / n
    std = math.sqrt(variance) if variance > 0 else 1.0
    return mean, std
