from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://creatordna:creatordnasecret@localhost:5432/creatordna_dev"
    CLERK_PUBLISHABLE_KEY: str = "pk_test_placeholder"
    CLERK_SECRET_KEY: str = "sk_test_placeholder"
    CLERK_WEBHOOK_SECRET: str = "whsec_placeholder"
    CLERK_JWT_ISSUER: str = ""
    STRIPE_API_KEY: str = "sk_test_placeholder"
    STRIPE_WEBHOOK_SECRET: str = "whsec_placeholder"
    ENABLE_MOCK_INGESTION: bool = True
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
