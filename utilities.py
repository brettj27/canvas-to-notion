import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables once when the module is imported
load_dotenv()

def get_env_var(key: str) -> str:
    """Safely get an environment variable."""
    value = os.getenv(key)
    if not value:
        raise EnvironmentError(f"Missing environment variable: {key}")
    return value

def format_date(dt_str):
    """
    Format date strings to ISO 8601 (Notion-compatible).
    Accepts .ics or datetime-like formats.
    """
    try:
        dt = datetime.fromisoformat(dt_str)
    except ValueError:
        # fallback for other formats
        try:
            dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return None
    return dt.isoformat()

def log(msg, status="INFO"):
    """Simple color-coded logger."""
    colors = {"INFO": "\033[94m", "SUCCESS": "\033[92m", "ERROR": "\033[91m", "END": "\033[0m"}
    print(f"{colors.get(status, '')}[{status}] {msg}{colors['END']}")
