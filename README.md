# LogAI

AI-powered log analyzer. Upload `.log`/`.txt` files, get an explanation of the errors
(via Groq), and every analysis is stored in **Supabase**. Deploys to **Vercel**.

## Project structure

- `app.py` – Vercel entrypoint (exposes the FastAPI `app`)
- `backend/` – FastAPI API (`/api/analyze`, `/api/logs`, `/api/health`), Groq + Supabase
- `public/` – frontend (served by Vercel's CDN; served by FastAPI when running locally)
- `supabase/migrations/` – database schema
- `sample_logs/` – sample log files

## 1. Set up Supabase

1. Create a project at https://supabase.com.
2. Open **SQL Editor** and run `supabase/migrations/20261211000000_create_logs.sql`
   (or `supabase db push` with the Supabase CLI).
3. From **Project Settings → API**, copy the project URL and the `service_role` (secret) key.

## 2. Run locally

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in GROQ_API_KEY, SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY
uvicorn app:app --reload
```

Open http://127.0.0.1:8000.

## 3. Deploy to Vercel

1. Import this GitHub repo at https://vercel.com/new (framework is detected automatically).
2. Add environment variables: `GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`.
3. Deploy.

The service-role key is used only on the server; it is never sent to the browser.
