"""
Job Description Parser
Extracts structured requirements from a job description text.
"""
import re
from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class ParsedJD:
    required_skills: List[str] = field(default_factory=list)
    preferred_skills: List[str] = field(default_factory=list)
    disqualifiers: List[str] = field(default_factory=list)
    experience_min: int = 0
    experience_max: int = 20
    role_keywords: List[str] = field(default_factory=list)
    weight_map: Dict[str, float] = field(default_factory=dict)
    raw_text: str = ""


# Default JD for the Redrob AI Senior AI Engineer role
DEFAULT_JD = {
    "title": "Senior AI Engineer — Founding Team",
    "company": "Redrob AI",
    "location": "Pune/Noida (Hybrid)",
    "experience_range": "5-9 years",
    "mandatory_skills": [
        "Embeddings", "Retrieval systems", "Ranking systems", "LLMs",
        "Fine tuning", "Python", "Vector databases", "Evaluation metrics",
        "NDCG", "MAP", "MRR", "A/B testing"
    ],
    "preferred_skills": [
        "LoRA", "QLoRA", "PEFT", "Learning-to-rank", "HR tech",
        "Distributed systems", "Open-source contributions"
    ],
    "disqualifiers": [
        "Pure research background", "Only recent LangChain projects",
        "Senior engineers not coding recently", "Consulting-only career path"
    ],
    "description": """
    We are looking for a Senior AI Engineer to join our founding team at Redrob AI.
    You will build the core intelligence layer for our AI-powered recruitment platform.
    
    Responsibilities:
    - Design and implement embedding-based retrieval and ranking systems
    - Fine-tune LLMs for HR-specific tasks using LoRA/QLoRA/PEFT
    - Build evaluation frameworks using NDCG, MAP, MRR
    - Run A/B tests to improve model performance
    - Work with vector databases for semantic search
    - Contribute to open-source ML tooling
    
    Requirements:
    - 5-9 years of hands-on ML/AI engineering experience
    - Deep expertise in embeddings, retrieval, and ranking systems
    - Production experience with LLMs and fine-tuning
    - Strong Python skills
    - Experience with vector databases (FAISS, Pinecone, Weaviate)
    - Knowledge of evaluation metrics (NDCG, MAP, MRR)
    - Experience with A/B testing
    
    Nice to have:
    - Experience with LoRA, QLoRA, PEFT parameter-efficient fine-tuning
    - Learning-to-rank algorithms
    - HR tech domain knowledge
    - Distributed systems experience
    - Active open-source contributions
    
    Not a fit if:
    - Pure academic/research background with no production experience
    - Only worked on LangChain wrappers recently
    - Senior title but not writing code day-to-day
    - Consulting-only career (no product engineering)
    """
}


SKILL_WEIGHTS = {
    # Mandatory — high weight
    "Embeddings": 1.0,
    "Retrieval systems": 1.0,
    "Ranking systems": 1.0,
    "LLMs": 0.95,
    "Fine tuning": 0.95,
    "Python": 0.90,
    "Vector databases": 0.90,
    "Evaluation metrics": 0.85,
    "NDCG": 0.85,
    "MAP": 0.80,
    "MRR": 0.80,
    "A/B testing": 0.80,
    # Preferred — medium weight
    "LoRA": 0.70,
    "QLoRA": 0.70,
    "PEFT": 0.70,
    "Learning-to-rank": 0.75,
    "HR tech": 0.60,
    "Distributed systems": 0.65,
    "Open-source contributions": 0.65,
    # Good supporting skills
    "FAISS": 0.75,
    "Sentence Transformers": 0.75,
    "RAG": 0.70,
    "Transformers": 0.70,
    "scikit-learn": 0.65,
    "PyTorch": 0.70,
    "TensorFlow": 0.65,
    "NLP": 0.65,
    "Information retrieval": 0.75,
    "Recommendation systems": 0.65,
    "MLOps": 0.55,
    "FastAPI": 0.50,
    "Docker": 0.45,
    "AWS": 0.45,
    "GCP": 0.45,
}

# Disqualifier patterns → penalty per detection
DISQUALIFIER_SIGNALS = {
    "pure_research": 0.25,
    "langchain_only": 0.20,
    "not_coding": 0.30,
    "consulting_only": 0.25,
}

# Skills that signal pure research background
RESEARCH_ONLY_SKILLS = {"Reinforcement Learning", "Computer Vision", "Speech Recognition"}
CONSULTING_ROLES = {"Consultant", "Business Analyst", "Data Analyst", "Product Manager"}
LANGCHAIN_SKILLS = {"LangChain", "LlamaIndex", "Prompt engineering"}


def parse_jd(jd_dict: dict = None, jd_text: str = None) -> ParsedJD:
    """Parse a job description into structured requirements."""
    if jd_dict is None:
        jd_dict = DEFAULT_JD

    # Extract experience range
    exp_min, exp_max = 5, 9
    if "experience_range" in jd_dict:
        match = re.search(r"(\d+)[–\-](\d+)", jd_dict["experience_range"])
        if match:
            exp_min, exp_max = int(match.group(1)), int(match.group(2))

    # Build role keywords from description
    desc = jd_dict.get("description", "")
    role_keywords = _extract_keywords(desc)

    parsed = ParsedJD(
        required_skills=jd_dict.get("mandatory_skills", DEFAULT_JD["mandatory_skills"]),
        preferred_skills=jd_dict.get("preferred_skills", DEFAULT_JD["preferred_skills"]),
        disqualifiers=jd_dict.get("disqualifiers", DEFAULT_JD["disqualifiers"]),
        experience_min=exp_min,
        experience_max=exp_max,
        role_keywords=role_keywords,
        weight_map=SKILL_WEIGHTS.copy(),
        raw_text=desc,
    )
    return parsed


def _extract_keywords(text: str) -> List[str]:
    """Simple keyword extraction from JD text."""
    # Known important terms
    keywords = []
    important_terms = [
        "retrieval", "ranking", "embedding", "fine-tun", "llm", "vector",
        "evaluation", "ndcg", "map", "mrr", "a/b test", "open-source",
        "production", "founding", "hands-on", "engineering",
    ]
    text_lower = text.lower()
    for term in important_terms:
        if term in text_lower:
            keywords.append(term)
    return keywords
