from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db.session import engine, Base
from app.routes import creators, webhooks, billing

# Auto-create database tables on startup (as a development convenience)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CreatorDNA AI Backend API",
    version="1.0.0",
    description="Data Ingestion, Stripe Payments and Clerk Auth sync engine.",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration for local frontend and Vercel deploys
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(creators.router)
app.include_router(webhooks.router)
app.include_router(billing.router)

@app.get("/")
def read_root():
    return {
        "app": "CreatorDNA AI API Gateway",
        "status": "online",
        "version": "1.0.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
