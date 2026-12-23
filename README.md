
# Resume Analyzer

An editor's-proof web application where users can upload a PDF resume or paste resume text, optionally provide a job description, and receive a structured resume review in Markdown format.

The application is designed to provide actionable feedback on resume quality, identify improvement areas, and evaluate how well a resume matches a given job description.

---

## Features Built So Far

### Phase 1 – Project Setup (Completed)
- Established the project structure.
- Configured Git with `.gitattributes` (LF rules) and `.gitignore`.
- Created a FastAPI backend with a `/api/health` endpoint.
- Added backend test coverage using pytest.
- Created an Angular standalone application scaffold with strict TypeScript mode.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Angular (Standalone Components) |
| Styling | SCSS |
| Backend | Python, FastAPI |
| Testing (Backend) | Pytest |
| Testing (Frontend) | Angular Testing |
| Local LLM | Ollama (Llama 3) |
| Cloud LLM | Groq |
| API Communication | REST API |
| Deployment (Planned) | Vercel, Render |

---

## Project Architecture

The application follows a modular architecture with separate frontend and backend responsibilities.

- **Backend:** Handles API requests, configuration, PDF extraction, resume analysis, validation, and LLM integration.
- **Frontend:** Provides the user interface for uploading resumes, entering job descriptions, and viewing analysis reports.
- **Docs:** Contains architecture, API, and deployment documentation.

---

## Project Structure

```text
resume-analyzer/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── llm/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   └── requirements-dev.txt
│
├── frontend/
│   ├── src/
│   │   └── app/
│   │       ├── core/
│   │       ├── features/
│   │       │   └── analyzer/
│   │       └── shared/
│   │
│   ├── e2e/
│   └── package.json
│
├── docs/
│   ├── architecture.md
│   ├── api.md
│   └── deployment.md
│
├── .gitattributes
├── .gitignore
└── README.md
```

---

## Prerequisites

Make sure the following tools are installed before setting up the project.

- **Git Bash:** For executing terminal commands on Windows.
- **Python:** Version 3.12 or higher (Python 3.13 is also supported).
- **Node.js:** LTS or current version compatible with the installed Angular CLI.
- **npm:** Installed alongside Node.js.
- **Ollama:** Required for running the local LLM.

### Ollama Setup

Install Ollama and download the Llama 3 model:

```bash
ollama pull llama3:latest
```

---

## Installation & Setup

Follow these steps to set up the project locally.

### 1. Clone the Repository

```bash
git clone <repository-url>
cd resume-analyzer
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment (Git Bash on Windows):

```bash
source .venv/Scripts/activate
```

Install the required dependencies:

```bash
pip install -r requirements-dev.txt
```

### 3. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the Node.js dependencies:

```bash
npm install
```

---

## Environment Variables

Create a `.env` file inside the `backend/` directory by copying `.env.example`.

```bash
cp .env.example .env
```

Configure the following environment variables:

| Variable | Default Value | Description |
|---|---|---|
| `APP_ENV` | `development` | Application runtime environment |
| `CORS_ORIGINS` | `http://localhost:4200` | Allowed frontend origins |
| `LLM_PROVIDER` | `ollama` | LLM provider (`ollama` or `groq`) |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama server URL |
| `OLLAMA_MODEL` | `llama3:latest` | Local Ollama model |
| `OLLAMA_NUM_CTX` | `8192` | Context window size for Ollama |
| `GROQ_API_KEY` | Empty | Groq API key (backend only) |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Groq model identifier |

**Note:** Environment variables are configured for future integration and will be loaded starting in Phase 2. Never expose your Groq API key in frontend code or commit your `.env` file to Git.

---

## Running the Application

The frontend and backend run independently. Start each in a separate terminal.

### 1. Start the Backend

Navigate to the backend directory and activate the virtual environment.

```bash
uvicorn app.main:app --reload
```

Expected output:

```text
Uvicorn running on http://127.0.0.1:8000
```

Verify the backend health endpoint:

**URL:** http://127.0.0.1:8000/api/health

Expected response:

```json
{
  "status": "ok"
}
```

### 2. Start the Frontend

Navigate to the frontend directory:

```bash
npm start
```

The Angular application will be available at:

**URL:** http://localhost:4200

---

## Testing

### Backend Tests

Run the following command from the `backend/` directory:

```bash
pytest -v
```

Expected output:

```text
tests/test_health.py::test_health_check_returns_ok PASSED [100%]

1 passed
```

### Frontend Tests

Run the following command from the `frontend/` directory:

```bash
npm test -- --watch=false
```

Expected result:

- Angular test runner starts successfully.
- The default frontend test specification passes.

---

## API Reference

### Health Check

| Property | Value |
|---|---|
| Method | `GET` |
| Endpoint | `/api/health` |
| Description | Checks whether the backend API is running. |
| Success Status | `200 OK` |

**Example Response:**

```json
{
  "status": "ok"
}
```

---

## Development Roadmap

The project is divided into eight development phases.

| Phase | Description | Status |
|---|---|---|
| Phase 1 | Project setup, Git configuration, FastAPI health check, and Angular scaffold | Completed |
| Phase 2 | Structured analysis core, schemas, configuration, prompts, and Ollama integration | Planned |
| Phase 3 | Resume input, PDF text extraction, `/api/analyze` endpoint, and validation | Planned |
| Phase 4 | Groq provider factory, retry mechanism, and rate limiting | Planned |
| Phase 5 | Frontend design system and resume upload screen | Planned |
| Phase 6 | Analysis report screen and Markdown download | Planned |
| Phase 7 | E2E testing, accessibility, security, linting, and CI | Planned |
| Phase 8 | Deployment and final documentation | Planned |

---

## Deployment

Deployment is planned for Phase 8.

| Component | Planned Platform |
|---|---|
| Frontend | Vercel |
| Backend | Render or an equivalent hosting platform |

Deployment configurations and production environment variables will be added during the deployment phase.

---

## Troubleshooting

### 1. Git Bash Interactive Prompts

If interactive commands do not work correctly in Git Bash on Windows, prefix them with:

```bash
winpty
```

### 2. Git Bash Path Conversion Issues

If Git Bash automatically converts URLs or paths, use:

```bash
MSYS_NO_PATHCONV=1
```

### 3. Virtual Environment Activation Error

If the following command fails:

```bash
source .venv/Scripts/activate
```

Verify that:
- The virtual environment was created inside the `backend/` directory.
- Python is correctly installed and accessible.
- You are executing the command from the correct directory.

---

## Current Project Status

**Phase 1 – Project Setup: Completed**

The current implementation includes:
- Backend project structure using FastAPI.
- Working backend health-check endpoint.
- Pytest coverage for the health-check endpoint.
- Angular standalone frontend scaffold.
- Git configuration and development setup.

**Current Limitations:**

The application is currently in its initial setup phase. Resume parsing, PDF extraction, LLM integration, resume scoring, job description matching, and report generation have not yet been implemented.

These features will be introduced progressively in the upcoming development phases.

---

## License

This project is currently under development. License details will be added later.
```
