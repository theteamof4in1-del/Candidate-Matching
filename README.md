# AI Talent Match Engine
## Project Overview

AI-powered candidate discovery and ranking platform. Ranks top 100 candidates from 100,000 profiles for a given job description.

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- pip

### One-Command Setup & Run
```powershell
# From the project root:
.\start.ps1
```

This will:
1. Install Python dependencies
2. Generate 100k synthetic candidate dataset (if not exists)
3. Install frontend npm packages
4. Start FastAPI backend on port 8000
5. Start React frontend on port 5173

### Manual Setup

**Backend:**
```bash
cd backend
pip install -r requirements.txt

# Generate dataset (takes ~2 minutes)
python data/generate_dataset.py 100000

# Start API server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Then open: http://localhost:5173

---

## Architecture

```
backend/
├── main.py                    # FastAPI app with all endpoints
├── requirements.txt
├── data/
│   ├── generate_dataset.py    # Synthetic 100k candidate generator
│   └── candidates.jsonl       # Generated dataset (auto-created)
└── pipeline/
    ├── jd_parser.py           # Job description parser
    ├── feature_extractor.py   # Feature engineering (23 signals)
    ├── semantic_matcher.py    # Sentence Transformers + FAISS
    ├── bm25_retriever.py      # BM25 keyword retrieval
    ├── honeypot_detector.py   # Fraud/trap detection
    ├── scorer.py              # Weighted scoring engine
    └── explainer.py           # Rule-based reasoning

frontend/
└── src/
    ├── App.jsx                # Root with routing + context
    ├── api.js                 # API client
    ├── components/
    │   ├── Sidebar.jsx        # Navigation sidebar
    │   ├── DashboardCards.jsx # Stat cards
    │   ├── CandidateTable.jsx # Sortable results table
    │   ├── CandidateModal.jsx # Profile detail modal
    │   └── Charts.jsx         # Recharts analytics
    └── pages/
        ├── Dashboard.jsx
        ├── RankCandidates.jsx
        ├── Top100Results.jsx
        ├── Analytics.jsx
        ├── Reports.jsx
        └── Settings.jsx
```

---

## Scoring Formula

```
Final Score = 0.40 × Skill Match
            + 0.25 × Experience Relevance
            + 0.20 × Behavioral Signals
            + 0.10 × Career Stability
            + 0.05 × Education Score

Penalties:
  − 0.10 × Long Notice Period
  − 0.15 × Inactivity
  − 0.20 × Disqualifier Signal
  − 0.30 × Honeypot Probability
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | System status |
| GET | `/api/stats` | Dashboard statistics |
| POST | `/api/rank` | Run ranking pipeline |
| GET | `/api/results` | Paginated results |
| GET | `/api/candidates/{id}` | Candidate profile |
| GET | `/api/export/csv` | Download top 100 CSV |
| GET | `/api/analytics/score-distribution` | Score histogram |
| GET | `/api/analytics/skill-insights` | Top skills chart |
| GET | `/api/analytics/match-factors` | Factor weights |

---

## Compute Constraints (Met)
- ✅ Runtime ≤ 5 minutes (2-stage: FAISS pre-filter + full scoring)
- ✅ Memory ≤ 16 GB (model ~80MB + FAISS ~500MB)
- ✅ CPU only (no GPU required)
- ✅ No external API calls during ranking
- ✅ Disk ≤ 5 GB

---

## Honeypot Detection

4 types detected:
1. **Keyword Stuffers** — Skills count > 3σ above mean + low assessment scores
2. **Impossible Profiles** — YoE > age - 18, overlapping job dates
3. **Behavioral Twins** — Identical behavioral signal fingerprints
4. **Fake Engagement** — High profile views + zero applications, bot ratios

If top 100 contains >10 honeypots → disqualification warning shown.

---

## Dataset Schema (candidates.jsonl)

Each candidate has:
- `candidate_id`, `name`, `age`, `location`
- `years_of_experience`
- `skills`: list of skill strings
- `career_history`: list of `{company, role, start, end, duration_years}`
- `education`: `{university, degree, field, graduation_year, tier}`
- `certifications`: list of cert names
- `behavioral_signals`: all 23 behavioral metrics
