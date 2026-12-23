# Deployment Guide (Render + Vercel)

## 1. Backend — Render

1. Push the repository to GitHub.
2. In Render, click **New + → Web Service** and connect the repository.
3. Configure:

   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/api/health`

4. Set the following environment variables:

   - `LLM_PROVIDER=groq`
   - `GROQ_API_KEY=<your-groq-api-key>`
   - `GROQ_MODEL=openai/gpt-oss-20b`
   - `CORS_ORIGINS=https://<your-vercel-app>.vercel.app`

5. Deploy and copy your live backend URL.

   Example: `https://resume-proof-api.onrender.com`

## 2. Frontend — Vercel

1. Update `frontend/src/environments/environment.ts` with your live Render URL:

   ```typescript
   export const environment = {
     production: true,
     apiBaseUrl: 'https://resume-proof-api.onrender.com',
   };
   ```

   Replace the example URL with your actual Render backend URL.

2. Commit and push the changes to GitHub.
3. In Vercel, click **Add New → Project** and import the repository.
4. Configure:

   - **Root Directory:** `frontend`
   - **Framework Preset:** Angular
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist/frontend/browser`

5. Deploy and copy your live frontend URL.
6. Update `CORS_ORIGINS` on Render to match your exact Vercel URL (without a trailing slash).
7. Redeploy the Render service if required.

## 3. Live Smoke Test

Verify the following:

- `GET https://<your-render-url>/api/health` returns `200 OK`.
- Open `https://<your-vercel-url>/analyze` directly to verify SPA rewriting.
- Open `https://<your-vercel-url>/about` directly.
- Paste a short resume and job description.
- Verify the ATS score, strengths, gaps, and margin notes.
- Download and verify the Markdown review.

