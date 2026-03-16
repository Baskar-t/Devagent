import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
SECRET_KEY = os.getenv("SECRET_KEY", "change_me")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./devagent_v23.db")
DEMO_MODE = os.getenv("DEMO_MODE", "false").lower() == "false"
APP_ENV = os.getenv("APP_ENV", "development")
RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "60"))
SESSION_COOKIE_NAME = os.getenv("SESSION_COOKIE_NAME", "devagent_session")
WORKSPACE_ROOT = os.getenv("WORKSPACE_ROOT", "workspace_runs")

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPO = os.getenv("GITHUB_REPO", "")
GITHUB_BASE_BRANCH = os.getenv("GITHUB_BASE_BRANCH", "main")
GITHUB_ENABLE_LIVE = os.getenv("GITHUB_ENABLE_LIVE", "false").lower() == "true"

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")
SLACK_ENABLE_LIVE = os.getenv("SLACK_ENABLE_LIVE", "false").lower() == "true"

GMAIL_ACCESS_TOKEN = os.getenv("GMAIL_ACCESS_TOKEN", "")
