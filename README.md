# Resume Proof

An editorial-style full-stack Resume Analyzer built with **Angular** (standalone components, signals, SCSS) and **FastAPI** (Pydantic v2, LangChain, `pypdf`).

Submit a text-based PDF or pasted resume with an optional target job description to receive an **Editor's Marked-Up Proof** featuring:

- **Estimated ATS Readiness Score** (0–100) with a one-sentence rationale.
- **Highlighted Strengths** and **Flagged Gaps**.
- **Matched & Missing Skills** when a job description is provided.
- **Numbered Margin Notes** prioritized by impact (`high`, `medium`, `low`).
- **One-click Markdown Export** (`resume-review.md`).

## Pages

- `/` — Home (overview of the editorial proof desk).
- `/analyze` — Analyzer (PDF upload / paste text, optional JD, and marked-up proof report).
- `/about` — About (methodology, ATS estimate caveat, and privacy details).

## Local Development (Ollama)

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash
pip install -r requirements-dev.txt
cp .env.example .env            # Ensure LLM_PROVIDER=ollama
uvicorn app.main:app --reload
```

### 2. Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm start
```

Open http://localhost:4200.

## Testing & Quality Checks

### Backend

Run from `backend/`:

```bash
ruff check app tests
ruff format --check app tests
python -m pytest -v
```

### Frontend

Run from `frontend/`:

```bash
npm test -- --watch=false
npm run build
npx playwright test
```

## Deployment

The application is designed for deployment using:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| LLM Provider | Groq |

See [Deployment Guide](docs/deployment.md) for complete instructions.

## Privacy

Resumes are never stored in a database or logged by the backend.

- **Local Ollama:** Resume text stays on your machine.
- **Production Groq:** Submitted text is sent to Groq for inference and discarded once the response is returned.

Review the applicable provider's data-retention policies before submitting sensitive information.

## License

This project is currently under development. License details will be added later.
