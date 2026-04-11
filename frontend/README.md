# Frontend

This frontend is a Next.js app-router project built to sit on top of the FastAPI backend in this repository.

## What It Includes

- Dashboard overview
- Document upload flow
- Web page ingestion flow
- Indexed document library
- Chat page for grounded question answering
- Source chunk display for retrieved evidence

## Local Setup

Node.js is required on your Mac before this frontend can run.

After installing Node.js, run:

```bash
cd /Users/vaibhavgupta/Documents/Projects/Project1/frontend
cp .env.example .env.local
npm install
npm run dev
```

The app expects the backend API at:

`NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000`

## Routes

- `/` overview dashboard
- `/documents` upload and ingestion workspace
- `/chat` question-answering workspace
