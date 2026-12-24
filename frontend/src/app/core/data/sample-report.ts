import { ResumeAnalysis } from '../models/analysis.model';

export const SAMPLE_RESUME_TEXT = `Maya Lin — Full-Stack AI Engineer
Experience: Under 1 year of production software engineering.
Skills: Python, SQL, TypeScript, JavaScript, FastAPI, React, REST APIs, PostgreSQL, Docker, RAG, LLM APIs, LangGraph.

Projects:
- Built an internal document Q&A service using FastAPI, PostgreSQL, and RAG pipelines with Docker deployment.
- Developed a TypeScript and React dashboard for reviewing API responses and latency metrics.`;

export const SAMPLE_JOB_DESCRIPTION = `Entry level developer needed (on-site and remote-first).
3+ years experience required.
Must have: TypeScript, Python, REST API, LLM APIs, RAG, Docker, Django or FastAPI, PostgreSQL or MySQL, HTML5, CSS3, Responsive design, Authentication.
Good to have: Kubernetes, AWS, CI/CD, Redis, pytest.`;

export const SAMPLE_ANALYSIS_REPORT: ResumeAnalysis = {
  summary:
    'Sample report for fictional candidate Maya Lin. Strong backend and AI coverage (TypeScript, Python, FastAPI, PostgreSQL, Docker, RAG, LLM APIs). Web fundamentals (HTML5, CSS3) are implied from React. Verify Authentication and Responsive design before applying.',
  ats_score: 72,
  ats_score_note: 'Precomputed fictional sample — no LLM call was made.',
  must_have_met: 8,
  must_have_total: 12,
  verify_count: 2,
  experience_check: {
    required_years: 3,
    candidate_years: 1,
    status: 'not met',
    note: 'Job asks for 3+ years; sample resume states under 1 year.',
  },
  contradictions: [
    {
      topic: 'Experience level conflict',
      detail: 'Job posting says "entry level" and also "3+ years experience required".',
    },
    {
      topic: 'Work location conflict',
      detail: 'Job posting says "on-site" and also "remote-first".',
    },
  ],
  strengths: [
    'Direct match on core backend stack: Python, FastAPI, REST API, PostgreSQL.',
    'Direct match on AI stack: LLM APIs, RAG, LangGraph.',
    'Containerization listed via Docker.',
  ],
  gaps: [
    'Authentication and Responsive design are not explicitly stated.',
    'Good-to-have skills missing: Kubernetes, AWS, CI/CD, Redis, pytest.',
  ],
  suggestions: [
    {
      priority: 'high',
      title: 'Clarify web fundamentals',
      detail: 'If accurate, mention HTML5, CSS3, and responsive layouts alongside React.',
    },
    {
      priority: 'medium',
      title: 'Verify authentication experience',
      detail: 'Add concrete evidence only if you have implemented login, JWT, or OAuth flows.',
    },
  ],
  matched_skills: ['TypeScript', 'Python', 'REST API', 'LLM APIs', 'RAG', 'Docker', 'FastAPI', 'PostgreSQL'],
  missing_skills: ['Kubernetes', 'AWS', 'CI/CD', 'Redis', 'pytest'],
  classified_skills: [
    {
      name: 'TypeScript',
      status: 'stated',
      tier: 'must',
      note: 'Found verbatim in Skills line.',
    },
    {
      name: 'Python',
      status: 'stated',
      tier: 'must',
      note: 'Found verbatim in Skills line.',
    },
    {
      name: 'REST API',
      status: 'stated',
      tier: 'must',
      note: 'Found verbatim as REST APIs.',
    },
    {
      name: 'LLM APIs',
      status: 'stated',
      tier: 'must',
      note: 'Found verbatim in Skills line.',
    },
    {
      name: 'RAG',
      status: 'stated',
      tier: 'must',
      note: 'Found verbatim in Skills and Projects.',
    },
    {
      name: 'Docker',
      status: 'stated',
      tier: 'must',
      note: 'Found verbatim in Skills and Projects.',
    },
    {
      name: 'Django or FastAPI',
      status: 'stated',
      tier: 'must',
      alternatives: ['Django', 'FastAPI'],
      note: 'Matched via FastAPI.',
    },
    {
      name: 'PostgreSQL or MySQL',
      status: 'stated',
      tier: 'must',
      alternatives: ['PostgreSQL', 'MySQL'],
      note: 'Matched via PostgreSQL.',
    },
    {
      name: 'HTML5',
      status: 'implied',
      tier: 'must',
      note: 'Implied from React web UI work.',
    },
    {
      name: 'CSS3',
      status: 'implied',
      tier: 'must',
      note: 'Implied from React web UI work.',
    },
    {
      name: 'Responsive design',
      status: 'verify',
      tier: 'must',
      note: 'Not stated explicitly in resume.',
    },
    {
      name: 'Authentication',
      status: 'verify',
      tier: 'must',
      note: 'Not stated explicitly in resume.',
    },
    {
      name: 'Kubernetes',
      status: 'missing',
      tier: 'good',
      note: 'Not found in resume.',
    },
  ],
};
