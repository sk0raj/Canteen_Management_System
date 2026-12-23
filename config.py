"""Application configuration and user-facing constants."""
from pathlib import Path

# ── MEMBER 4: Shared app name, database location, and feature settings ────
APP_NAME = "Campus Canteen Management System"
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "campus_canteen.db"
CATEGORIES = ("Breakfast", "Lunch", "Beverages", "Snacks")
TOKEN_LIFETIME_HOURS = 1
NEW_ARRIVAL_DAYS = 7
