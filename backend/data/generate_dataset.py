"""
Synthetic Candidate Dataset Generator
Generates 100,000 realistic candidate profiles for the AI Talent Match Engine.
Includes ~5% honeypots (keyword stuffers, impossible timelines, behavioral twins, fake engagement).
"""
import json
import random
import uuid
import math
from datetime import datetime, timedelta

random.seed(42)

# ─── Constants ───────────────────────────────────────────────────────────────

ALL_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "Go", "Rust", "C++", "C#", "R", "Scala",
    "PyTorch", "TensorFlow", "JAX", "Keras", "scikit-learn", "XGBoost", "LightGBM",
    "Embeddings", "Sentence Transformers", "FAISS", "Pinecone", "Weaviate", "Qdrant",
    "Retrieval systems", "BM25", "Elasticsearch", "OpenSearch",
    "Ranking systems", "Learning-to-rank", "LambdaMART", "XGBoost Rank",
    "LLMs", "GPT", "LLaMA", "Mistral", "Falcon", "Claude",
    "Fine tuning", "LoRA", "QLoRA", "PEFT", "RLHF", "DPO",
    "Vector databases", "pgvector", "ChromaDB", "Milvus",
    "Evaluation metrics", "NDCG", "MAP", "MRR", "Precision@K", "Recall@K",
    "A/B testing", "Hypothesis testing", "Statistics",
    "Distributed systems", "Kubernetes", "Docker", "Spark", "Ray",
    "FastAPI", "Flask", "Django", "REST API", "GraphQL",
    "AWS", "GCP", "Azure", "MLOps", "MLflow", "DVC",
    "HR tech", "ATS", "Recruitment automation",
    "Open-source contributions", "GitHub", "Hugging Face",
    "SQL", "PostgreSQL", "MongoDB", "Redis", "Kafka",
    "NLP", "Computer Vision", "Speech Recognition", "Reinforcement Learning",
    "Data Engineering", "ETL", "dbt", "Airflow",
    "RAG", "LangChain", "LlamaIndex", "Prompt engineering",
    "Transformers", "BERT", "RoBERTa", "T5", "GPT-2",
    "Recommendation systems", "Collaborative filtering", "Matrix factorization",
    "Information retrieval", "TF-IDF", "Inverted index",
]

CORE_AI_SKILLS = [
    "Embeddings", "Retrieval systems", "Ranking systems", "LLMs", "Fine tuning",
    "Python", "Vector databases", "Evaluation metrics", "NDCG", "MAP", "MRR", "A/B testing"
]

PREFERRED_SKILLS = [
    "LoRA", "QLoRA", "PEFT", "Learning-to-rank", "HR tech",
    "Distributed systems", "Open-source contributions"
]

DISQUALIFIER_PATTERNS = [
    "Pure research background", "Only LangChain", "Consulting only", "Not coding recently"
]

ROLES = [
    "ML Engineer", "Senior ML Engineer", "AI Engineer", "Senior AI Engineer",
    "Data Scientist", "Senior Data Scientist", "Research Scientist", "Applied Scientist",
    "NLP Engineer", "Computer Vision Engineer", "MLOps Engineer", "Data Engineer",
    "Software Engineer", "Backend Engineer", "Full Stack Engineer",
    "AI Researcher", "Principal Engineer", "Staff Engineer",
    "Consultant", "Freelancer", "Research Engineer",
    "Product Manager", "Data Analyst", "Business Analyst",
]

COMPANIES = [
    "Google", "Meta", "Microsoft", "Amazon", "Apple", "OpenAI", "Anthropic",
    "Hugging Face", "NVIDIA", "Databricks", "Snowflake", "MongoDB",
    "Infosys", "TCS", "Wipro", "HCL", "Cognizant", "Accenture",
    "Flipkart", "Zomato", "Swiggy", "Paytm", "CRED", "Meesho",
    "Startup A", "Startup B", "Startup C", "AI Labs Inc", "DeepMind",
    "Cohere", "Mistral AI", "Scale AI", "Labelbox", "Weights & Biases",
]

UNIVERSITIES = {
    "tier1": ["IIT Bombay", "IIT Delhi", "IIT Madras", "IISc", "Stanford", "MIT", "CMU", "Berkeley"],
    "tier2": ["IIT Roorkee", "IIT Kharagpur", "BITS Pilani", "NIT Trichy", "NIT Warangal", "IIIT Hyderabad"],
    "tier3": ["VIT", "SRM", "Manipal", "Amity", "Symbiosis", "Christ University", "Regional University"],
}

DEGREES = ["B.Tech", "M.Tech", "B.E.", "M.S.", "MCA", "B.Sc", "M.Sc", "Ph.D", "MBA"]

WORK_MODES = ["Remote", "Hybrid", "On-site"]
NOTICE_PERIODS = [0, 15, 30, 45, 60, 90]  # days

# ─── Helper functions ─────────────────────────────────────────────────────────

def random_date(start_year=2015, end_year=2024):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    return start + timedelta(days=random.randint(0, (end - start).days))


def format_date(d):
    return d.strftime("%Y-%m-%d")


def weighted_choice(choices, weights):
    total = sum(weights)
    r = random.uniform(0, total)
    upto = 0
    for c, w in zip(choices, weights):
        if upto + w >= r:
            return c
        upto += w
    return choices[-1]


def generate_skill_set(profile_type="normal"):
    if profile_type == "honeypot_stuffer":
        # Keyword stuffer — ALL skills + unrealistic list
        return random.sample(ALL_SKILLS, min(random.randint(45, 60), len(ALL_SKILLS)))
    elif profile_type == "strong_candidate":
        core = random.sample(CORE_AI_SKILLS, random.randint(8, 12))
        pref = random.sample(PREFERRED_SKILLS, random.randint(3, 5))
        extra = random.sample(ALL_SKILLS, random.randint(5, 10))
        return list(set(core + pref + extra))
    elif profile_type == "moderate_candidate":
        core = random.sample(CORE_AI_SKILLS, random.randint(4, 7))
        extra = random.sample(ALL_SKILLS, random.randint(5, 12))
        return list(set(core + extra))
    elif profile_type == "weak_candidate":
        extra = random.sample(ALL_SKILLS, random.randint(3, 8))
        return extra
    elif profile_type == "consulting":
        # Consulting profile — no real ML skills, just buzz words
        buzz = ["PowerPoint", "Excel", "Tableau", "Business Analysis", "Stakeholder Management",
                "JIRA", "Agile", "Scrum", "Project Management", "Communication"]
        return buzz + random.sample(ALL_SKILLS[:5], 2)
    else:
        return random.sample(ALL_SKILLS, random.randint(6, 20))


def generate_career_history(yoe, profile_type="normal"):
    history = []
    current_year = 2024
    years_left = yoe

    company_pool = COMPANIES.copy()
    random.shuffle(company_pool)

    while years_left > 0:
        duration = random.randint(1, min(4, years_left))
        role = random.choice(ROLES)
        company = company_pool.pop() if company_pool else random.choice(COMPANIES)
        end_year = current_year
        start_year = end_year - duration
        history.append({
            "company": company,
            "role": role,
            "start": f"{start_year}-{random.randint(1,12):02d}-01",
            "end": f"{end_year}-{random.randint(1,12):02d}-01" if start_year != current_year else None,
            "duration_years": duration,
        })
        current_year = start_year
        years_left -= duration

    if profile_type == "impossible":
        # Make overlapping timelines
        if len(history) >= 2:
            history[0]["start"] = history[1]["start"]
            history[0]["end"] = history[1]["end"]

    return history


def get_tier_for_university(univ):
    if univ in UNIVERSITIES["tier1"]:
        return 1
    if univ in UNIVERSITIES["tier2"]:
        return 2
    return 3


def generate_education(profile_type="normal"):
    tier_weights = {"tier1": [0.1, 0.4, 0.5], "tier2": [0.3, 0.4, 0.3], "tier3": [0.7, 0.2, 0.1]}
    if profile_type in ["strong_candidate"]:
        weights = [0.3, 0.4, 0.3]
    elif profile_type in ["weak_candidate", "consulting"]:
        weights = [0.05, 0.2, 0.75]
    else:
        weights = [0.15, 0.35, 0.5]

    tier_name = weighted_choice(["tier1", "tier2", "tier3"], weights)
    univ = random.choice(UNIVERSITIES[tier_name])
    degree = random.choice(DEGREES)
    grad_year = random.randint(2008, 2022)
    return {
        "university": univ,
        "degree": degree,
        "field": random.choice(["Computer Science", "Electronics", "Information Technology", "Mathematics", "Statistics"]),
        "graduation_year": grad_year,
        "tier": get_tier_for_university(univ),
    }


def generate_behavioral_signals(profile_type="normal"):
    now = datetime(2024, 6, 1)

    if profile_type == "inactive":
        last_active = random_date(2022, 2023)
        profile_completeness = random.uniform(0.3, 0.6)
        open_to_work = False
        github_activity = random.uniform(0, 10)
        recruiter_response_rate = random.uniform(0, 0.2)
        applications_submitted = random.randint(0, 5)
        profile_views = random.randint(50, 500)
        interview_completion_rate = random.uniform(0, 0.3)
    elif profile_type == "strong_candidate":
        last_active = now - timedelta(days=random.randint(1, 30))
        profile_completeness = random.uniform(0.85, 1.0)
        open_to_work = True
        github_activity = random.uniform(60, 100)
        recruiter_response_rate = random.uniform(0.6, 0.95)
        applications_submitted = random.randint(10, 80)
        profile_views = random.randint(500, 5000)
        interview_completion_rate = random.uniform(0.7, 1.0)
    elif profile_type == "honeypot_stuffer":
        # Fake engagement — high views, zero applications
        last_active = now - timedelta(days=random.randint(1, 10))
        profile_completeness = random.uniform(0.9, 1.0)
        open_to_work = True
        github_activity = random.uniform(0, 5)  # No real code
        recruiter_response_rate = random.uniform(0, 0.1)
        applications_submitted = random.randint(0, 2)
        profile_views = random.randint(10000, 50000)  # Artificially inflated
        interview_completion_rate = random.uniform(0, 0.1)
    elif profile_type == "behavioral_twin":
        # Exact same values as a specific template
        last_active = datetime(2024, 3, 15)
        profile_completeness = 0.82
        open_to_work = True
        github_activity = 45.0
        recruiter_response_rate = 0.55
        applications_submitted = 23
        profile_views = 1200
        interview_completion_rate = 0.65
    else:
        last_active = now - timedelta(days=random.randint(1, 365))
        profile_completeness = random.uniform(0.4, 1.0)
        open_to_work = random.random() > 0.4
        github_activity = random.uniform(0, 100)
        recruiter_response_rate = random.uniform(0, 1.0)
        applications_submitted = random.randint(0, 100)
        profile_views = random.randint(10, 5000)
        interview_completion_rate = random.uniform(0, 1.0)

    signup_date = random_date(2018, 2023)
    avg_response_time_hours = random.uniform(1, 72)

    return {
        "profile_completeness_score": round(profile_completeness, 3),
        "signup_date": format_date(signup_date),
        "last_active_date": format_date(last_active),
        "open_to_work": open_to_work,
        "profile_views": profile_views,
        "applications_submitted": applications_submitted,
        "recruiter_response_rate": round(recruiter_response_rate, 3),
        "avg_response_time_hours": round(avg_response_time_hours, 1),
        "skill_assessment_scores": {
            skill: round(random.uniform(0.3, 1.0), 2)
            for skill in random.sample(ALL_SKILLS[:20], random.randint(2, 5))
        },
        "endorsements": random.randint(0, 200),
        "notice_period_days": random.choice(NOTICE_PERIODS),
        "salary_expectation_lpa": round(random.uniform(8, 80), 1),
        "preferred_work_mode": random.choice(WORK_MODES),
        "relocation_willingness": random.random() > 0.4,
        "github_activity_score": round(github_activity, 1),
        "search_appearances": random.randint(0, 500),
        "recruiter_saves": random.randint(0, 100),
        "interview_completion_rate": round(interview_completion_rate, 3),
        "offer_acceptance_rate": round(random.uniform(0.3, 1.0), 3),
        "email_verified": random.random() > 0.05,
        "phone_verified": random.random() > 0.1,
        "linkedin_connected": random.random() > 0.3,
    }


def generate_certifications(profile_type="normal"):
    certs = [
        "AWS Certified ML Specialty", "GCP Professional ML Engineer",
        "Deep Learning Specialization (Coursera)", "NLP Specialization (Coursera)",
        "Hugging Face NLP Course", "Fast.ai Practical Deep Learning",
        "Databricks ML Associate", "MongoDB Data Modeling",
        "Certified Kubernetes Administrator", "Docker Certified Associate",
        "Azure AI Engineer", "TensorFlow Developer Certificate",
        "Python Institute PCEP", "Scrum Master (PSM-I)",
    ]
    if profile_type == "strong_candidate":
        return random.sample(certs, random.randint(3, 6))
    elif profile_type in ["weak_candidate", "consulting"]:
        return random.sample(certs[-4:], random.randint(0, 2))
    return random.sample(certs, random.randint(0, 4))


def generate_languages():
    return random.sample(["English", "Hindi", "Tamil", "Telugu", "Kannada", "Marathi", "Bengali", "French", "German"], random.randint(1, 3))


# ─── Main Generator ───────────────────────────────────────────────────────────

PROFILE_DISTRIBUTION = {
    "strong_candidate": 0.08,      # 8k — good matches
    "moderate_candidate": 0.35,    # 35k — moderate matches
    "weak_candidate": 0.30,        # 30k — poor matches
    "normal": 0.15,                # 15k — general
    "inactive": 0.05,              # 5k — inactive candidates
    "consulting": 0.03,            # 3k — consulting-only careers
    "honeypot_stuffer": 0.015,     # 1.5k — keyword stuffers
    "impossible": 0.015,           # 1.5k — impossible profiles
    "behavioral_twin": 0.01,       # 1k — behavioral twins
    "inactive_senior": 0.01,       # 1k — senior not coding recently
}


def pick_profile_type():
    types = list(PROFILE_DISTRIBUTION.keys())
    weights = list(PROFILE_DISTRIBUTION.values())
    return weighted_choice(types, weights)


def generate_yoe(profile_type):
    if profile_type == "strong_candidate":
        return random.randint(5, 9)
    elif profile_type == "moderate_candidate":
        return random.randint(3, 8)
    elif profile_type == "weak_candidate":
        return random.randint(0, 4)
    elif profile_type == "impossible":
        return random.randint(25, 40)  # Impossible given age
    elif profile_type == "inactive_senior":
        return random.randint(8, 15)
    elif profile_type == "consulting":
        return random.randint(5, 15)
    else:
        return random.randint(1, 12)


FIRST_NAMES = [
    "Arjun", "Priya", "Rahul", "Sneha", "Vikram", "Ananya", "Rohan", "Pooja",
    "Aditya", "Shreya", "Nikhil", "Kavya", "Akash", "Divya", "Siddharth",
    "Riya", "Kartik", "Nisha", "Harsh", "Preeti", "Amit", "Swati", "Kunal",
    "Pallavi", "Varun", "Meghna", "Dhruv", "Ankita", "Gaurav", "Sonal",
    "Chirag", "Neha", "Pranav", "Ishaan", "Tanvi", "Yash", "Avni", "Mohit",
    "Sakshi", "Vivek", "Ritika", "Shubham", "Madhuri", "Deepak", "Juhi",
    "Sumit", "Komal", "Manish", "Ruhi", "Sandeep",
]
LAST_NAMES = [
    "Sharma", "Patel", "Singh", "Kumar", "Gupta", "Joshi", "Mehta", "Shah",
    "Reddy", "Nair", "Iyer", "Rao", "Verma", "Mishra", "Agarwal", "Bose",
    "Chatterjee", "Das", "Ghosh", "Malhotra", "Kapoor", "Saxena", "Tiwari",
    "Pandey", "Srivastava", "Chaudhari", "Desai", "Jain", "Pillai", "Menon",
]


def generate_candidate(index):
    profile_type = pick_profile_type()
    yoe = generate_yoe(profile_type)
    candidate_id = f"CAND_{index:06d}"
    name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    age = max(22, 22 + yoe + random.randint(0, 5))

    return {
        "candidate_id": candidate_id,
        "name": name,
        "age": age,
        "location": random.choice(["Pune", "Bangalore", "Mumbai", "Hyderabad", "Delhi", "Noida", "Chennai", "Gurgaon", "Remote"]),
        "profile_type": profile_type,  # kept for evaluation, would be hidden in real challenge
        "years_of_experience": yoe,
        "skills": generate_skill_set(profile_type),
        "career_history": generate_career_history(yoe, profile_type),
        "education": generate_education(profile_type),
        "certifications": generate_certifications(profile_type),
        "languages": generate_languages(),
        "summary": f"Experienced professional with {yoe} years in ML/AI and data engineering.",
        "behavioral_signals": generate_behavioral_signals(profile_type),
    }


def main():
    import os
    import sys

    n_candidates = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
    output_path = os.path.join(os.path.dirname(__file__), "candidates.jsonl")

    print(f"Generating {n_candidates:,} candidate profiles to {output_path}")
    print("This may take 1-2 minutes for 100k candidates...")

    counts = {k: 0 for k in PROFILE_DISTRIBUTION}

    with open(output_path, "w", encoding="utf-8") as f:
        for i in range(1, n_candidates + 1):
            candidate = generate_candidate(i)
            counts[candidate["profile_type"]] = counts.get(candidate["profile_type"], 0) + 1
            f.write(json.dumps(candidate) + "\n")
            if i % 10_000 == 0:
                print(f"  Generated {i:,} / {n_candidates:,} candidates...")

    print(f"\n[OK] Dataset generated: {output_path}")
    print(f"   File size: {os.path.getsize(output_path) / 1024 / 1024:.1f} MB")
    print("\nProfile type distribution:")
    for ptype, count in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {ptype:25s}: {count:6,} ({count/n_candidates*100:.1f}%)")


if __name__ == "__main__":
    main()
