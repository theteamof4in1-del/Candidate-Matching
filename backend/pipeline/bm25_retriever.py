"""
BM25 Retrieval Layer
Keyword-based candidate retrieval using BM25Okapi.
"""
from typing import Any, Dict, List

from rank_bm25 import BM25Okapi

from pipeline.jd_parser import ParsedJD


def build_candidate_text(candidate: Dict[str, Any]) -> str:
    """Create a searchable text blob from candidate profile."""
    parts = []

    # Skills
    skills = candidate.get("skills", [])
    parts.extend(skills)
    # Repeat core skills for higher weighting
    parts.extend(skills)

    # Career roles and companies
    for job in candidate.get("career_history", []):
        parts.append(job.get("role", ""))
        parts.append(job.get("company", ""))

    # Education
    edu = candidate.get("education", {})
    parts.append(edu.get("field", ""))
    parts.append(edu.get("degree", ""))

    # Certifications
    parts.extend(candidate.get("certifications", []))

    # Summary
    parts.append(candidate.get("summary", ""))

    return " ".join(p for p in parts if p).lower()


def tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokenizer."""
    import re
    return re.findall(r"\b\w+\b", text.lower())


class BM25Retriever:
    def __init__(self):
        self.corpus: List[Dict[str, Any]] = []
        self.index: BM25Okapi = None
        self._is_built = False

    def build_index(self, candidates: List[Dict[str, Any]]) -> None:
        """Build BM25 index from candidate profiles."""
        print(f"  Building BM25 index for {len(candidates):,} candidates...")
        self.corpus = candidates
        tokenized = [tokenize(build_candidate_text(c)) for c in candidates]
        self.index = BM25Okapi(tokenized)
        self._is_built = True
        print("  BM25 index built.")

    def get_scores(self, parsed_jd: ParsedJD) -> List[float]:
        """Return BM25 scores for all candidates given the JD query."""
        if not self._is_built:
            raise RuntimeError("BM25 index not built. Call build_index() first.")

        # Build query from JD
        query_terms = []
        for skill in parsed_jd.required_skills:
            query_terms.extend([skill.lower()] * 3)  # boost mandatory skills
        for skill in parsed_jd.preferred_skills:
            query_terms.extend([skill.lower()] * 2)
        query_terms.extend(parsed_jd.role_keywords)

        query = tokenize(" ".join(query_terms))
        scores = self.index.get_scores(query)

        # Normalize to [0, 1]
        max_score = max(scores) if max(scores) > 0 else 1.0
        return [float(s / max_score) for s in scores]
