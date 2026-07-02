"""
Semantic Matching Layer
Uses Sentence Transformers + FAISS for fast semantic similarity retrieval.
"""
import os
from typing import Any, Dict, List, Tuple

import numpy as np

from pipeline.jd_parser import DEFAULT_JD, ParsedJD

MODEL_NAME = "all-MiniLM-L6-v2"
MODEL_CACHE_DIR = os.path.join(os.path.dirname(__file__), "..", "models")


class SemanticMatcher:
    def __init__(self):
        self.model = None
        self.index = None
        self.candidate_ids: List[str] = []
        self._embeddings: np.ndarray = None

    def load_model(self):
        """Load the sentence transformer model (cached locally)."""
        if self.model is not None:
            return
        print(f"  Loading sentence transformer model: {MODEL_NAME}...")
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(MODEL_NAME, cache_folder=MODEL_CACHE_DIR)
            print("  Model loaded.")
        except ImportError:
            print("  WARNING: sentence-transformers not installed. Semantic matching disabled.")
            self.model = None

    def build_index(self, candidates: List[Dict[str, Any]]) -> None:
        """No-op during startup for two-stage retrieval. Just cache candidate IDs and load model."""
        self.candidate_ids = [c["candidate_id"] for c in candidates]
        self.load_model()
        print("  Semantic model loaded and ready for query-time reranking.", flush=True)

    def get_scores_for_shortlist(self, shortlist: List[Dict[str, Any]], parsed_jd: ParsedJD) -> Dict[str, float]:
        """Compute semantic similarity scores for a shortlist of candidates at query time."""
        if self.model is None:
            self.load_model()
        if self.model is None:
            return {c["candidate_id"]: 0.0 for c in shortlist}

        import torch
        if not torch.cuda.is_available():
            torch.set_num_threads(min(4, torch.get_num_threads()))

        # Encode JD
        jd_text = self._jd_to_text(parsed_jd)
        jd_embedding = self.model.encode([jd_text], normalize_embeddings=True)[0].astype("float32")

        # Encode shortlist candidates
        texts = [self._candidate_to_text(c) for c in shortlist]
        
        # Batch encode shortlist candidates
        embeddings = self.model.encode(texts, show_progress_bar=False, normalize_embeddings=True)
        
        # Calculate cosine similarities
        similarities = np.dot(embeddings, jd_embedding)

        return {
            c["candidate_id"]: float(max(sim, 0.0))
            for c, sim in zip(shortlist, similarities)
        }

    def get_scores(self, parsed_jd: ParsedJD, top_k: int = 1000) -> Dict[str, float]:
        """Return semantic similarity scores for top_k candidates."""
        if self.model is None or self._embeddings is None:
            return {}

        # Encode JD
        jd_text = self._jd_to_text(parsed_jd)
        jd_embedding = self.model.encode([jd_text], normalize_embeddings=True)[0].astype("float32")

        if self.index is not None:
            # FAISS search
            import faiss
            D, I = self.index.search(jd_embedding.reshape(1, -1), min(top_k, len(self.candidate_ids)))
            scores = {}
            for dist, idx in zip(D[0], I[0]):
                if idx >= 0:
                    cid = self.candidate_ids[idx]
                    scores[cid] = float(max(dist, 0.0))  # cosine similarity [0,1]
        else:
            # Numpy fallback
            similarities = np.dot(self._embeddings, jd_embedding)
            top_indices = np.argsort(-similarities)[:top_k]
            scores = {}
            for idx in top_indices:
                cid = self.candidate_ids[idx]
                scores[cid] = float(max(similarities[idx], 0.0))

        return scores

    def get_all_scores(self, parsed_jd: ParsedJD) -> Dict[str, float]:
        """Return semantic similarity scores for ALL candidates."""
        if self.model is None or self._embeddings is None:
            return {}

        jd_text = self._jd_to_text(parsed_jd)
        jd_embedding = self.model.encode([jd_text], normalize_embeddings=True)[0].astype("float32")
        similarities = np.dot(self._embeddings, jd_embedding)

        return {
            cid: float(max(sim, 0.0))
            for cid, sim in zip(self.candidate_ids, similarities)
        }

    def _candidate_to_text(self, c: Dict[str, Any]) -> str:
        """Convert candidate to meaningful text for embedding."""
        parts = []

        # Skills (most important for semantic matching)
        skills = c.get("skills", [])
        parts.append("Skills: " + ", ".join(skills))

        # Career
        for job in c.get("career_history", []):
            parts.append(f"Role: {job.get('role', '')} at {job.get('company', '')}")

        # Education
        edu = c.get("education", {})
        parts.append(f"Education: {edu.get('degree', '')} in {edu.get('field', '')} from {edu.get('university', '')}")

        # Certifications
        certs = c.get("certifications", [])
        if certs:
            parts.append("Certifications: " + ", ".join(certs))

        # Summary
        parts.append(c.get("summary", ""))

        return " | ".join(p for p in parts if p)

    def _jd_to_text(self, parsed_jd: ParsedJD) -> str:
        """Convert parsed JD to query text."""
        parts = [
            "Skills: " + ", ".join(parsed_jd.required_skills),
            "Preferred: " + ", ".join(parsed_jd.preferred_skills),
            "Role: Senior AI Engineer with expertise in embeddings, retrieval, ranking, LLMs, fine-tuning",
            "Requirements: Production ML experience, vector databases, evaluation metrics NDCG MAP MRR",
        ]
        if parsed_jd.raw_text:
            parts.append(parsed_jd.raw_text[:500])
        return " | ".join(parts)
