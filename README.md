# CreatorDNA AI — SaaS Platform (Part 1: Foundation, Auth & Data Pipeline)

CreatorDNA AI is a premium SaaS platform designed to reverse-engineer any creator's copywriting strategy, hook psychology, and storytelling frameworks, allowing users to generate original content that performs exactly like the source creator.

This monorepo constitutes **Part 1 of 3: Foundation, Auth & Data Pipeline**. It contains a fully functional full-stack skeleton with secure Clerk auth, Stripe billing hooks, Alembic migrations, database models, and a background ingestion pipeline.

---

## Tech Stack

- **Frontend**: Next.js 16 (Turbopack), TypeScript, Tailwind CSS v4, Clerk (Auth), Framer Motion (Animations).
- **Backend**: FastAPI (Python 3.12+), SQLAlchemy (ORM), Alembic (Migrations), SQLite (Local Fallback) / PostgreSQL (Production).
- **Billing Scaffolding**: Stripe (Checkout Sessions & Webhook Handlers).

---

## Monorepo Project Structure

```
/creator (Root)
├── README.md                  # Setup & Architecture Documentation
├── docker-compose.yml         # Local PostgreSQL Service (Optional)
├── backend/                   # FastAPI Backend
│   ├── app/
│   │   ├── main.py            # API Gateway Entrypoint
│   │   ├── config.py          # Configuration Settings
│   │   ├── db/                # Session manager (PostgreSQL & SQLite)
│   │   ├── models/            # SQLAlchemy Models & Pydantic Schemas
│   │   ├── routes/            # API Endpoints (Creators, Webhooks, Billing)
│   │   └── utils/             # JWT Auth Verification & URL Parsers
│   ├── migrations/            # Alembic Database Migrations
│   ├── tests/                 # Pytest Unit & Integration tests
│   ├── requirements.txt       # Python package dependencies
│   └── .env                   # Configuration file
└── frontend/                  # Next.js 16 App
    ├── src/
    │   ├── app/               # Page router (Landing page, Auth & Dashboard)
    │   ├── components/        # Header navigation, Client-only helpers, Custom brand SVGs
    │   └── middleware.ts      # Clerk Route Protection
    ├── vercel.json            # Vercel Deployment configuration
    └── .env                   # Configuration file
```

---

## Local Setup & Run Instructions

### 1. Database & Backend Configuration

1. Open a terminal in `/backend`:
   ```bash
   cd backend
   ```
2. The `.env` file is pre-configured to utilize SQLite (`sqlite:///./creatordna_dev.db`) for a zero-dependency setup since Docker is not active. If you wish to use PostgreSQL, start the database service using `docker-compose up -d` at the root and update the `DATABASE_URL` in `.env`.
3. Create the Python virtual environment:
   ```bash
   python -m venv .venv
   ```
4. Activate the virtual environment:
   - **PowerShell (Windows)**: `.\.venv\Scripts\Activate.ps1`
   - **Bash/Command Prompt**: `source .venv/bin/activate` or `.\.venv\Scripts\activate.bat`
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Apply Alembic migrations to create the database tables:
   ```bash
   $env:PYTHONPATH="."
   .\.venv\Scripts\alembic upgrade head
   ```
7. Run the test suite:
   ```bash
   .\.venv\Scripts\pytest tests/
   ```
8. Start the backend local development server:
   ```bash
   .\.venv\Scripts\uvicorn app.main:app --reload --port 8000
   ```

### 2. Frontend Configuration

1. Open a terminal in `/frontend`:
   ```bash
   cd frontend
   ```
2. Ensure you have node modules installed:
   ```bash
   npm install
   ```
3. Update the `.env` file with your Clerk API keys:
   ```env
   NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
   CLERK_SECRET_KEY=sk_test_...
   ```
4. Start the frontend development server (using Turbopack):
   ```bash
   npm run dev
   ```
   Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Ingestion Pipeline Details

We implement a **provider-agnostic ingestion interface** using an abstract base class `PostProvider` and concrete stubs per platform (`LinkedInProvider`, `TwitterProvider`, `NewsletterProvider`).
- If API credentials (like `LINKEDIN_ACCESS_TOKEN`) are not set, the code throws a `NotImplementedError` with instructions detailing the necessary developer credentials/endpoints.
- To enable sandboxed local testing out-of-the-box, the environment variable `ENABLE_MOCK_INGESTION=true` is set. This automatically injects high-quality mock posts into the database when credentials are missing, allowing the dashboard shell to transition from "analyzing..." to a completed state.

---

## Stripe Webhook Sandbox (Mock Checkout)

We provide billing checkout endpoints at `/api/billing/checkout` and webhook handlers at `/api/webhooks/stripe`.
- When clicking **Upgrade** on the pricing card, if Stripe keys are placeholders, you will be redirected to a mock URL: `http://localhost:3000/dashboard?payment=mock_success`.
- The dashboard automatically detects this parameter and triggers a simulated webhook request to the backend. This instantly upgrades the user's plan to `premium` inside PostgreSQL and displays a success alert, testing the entire webhook ingestion path locally.

---

## Looking Ahead: Parts 2 & 3 Integration

This database schema and data ingestion foundation is engineered to support the next phases of CreatorDNA AI:
1. **Part 2 — AI Analysis Engine**:
   - The empty dashboard skeletons (**Overview**, **Content DNA Score**, **Hook Library**, **Content Framework Library**) will be populated.
   - AI workers (leveraging the provided `OPENAI_API_KEY` and `ANTHROPIC_API_KEY` placeholders) will fetch stored posts, extract linguistic characteristics, and generate a serialized Content DNA payload in JSON/JSONB format.
2. **Part 3 — Content Generation**:
   - A generation module will pull frameworks and hooks from the libraries to write custom copies matching the creator's style fingerprint.
   - An interactive chat assistant and content calendar will bind these features together into a cohesive SaaS interface.
