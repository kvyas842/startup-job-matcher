"""
config.py - All app settings live here.

Settings are read from environment variables so that secrets (like the
database password) never get written into the code. Locally we load them
from a .env file; on Render you set them in the dashboard.
"""
import os

from dotenv import load_dotenv

# Read the .env file (if there is one) into os.environ.
load_dotenv()

# Absolute path of the folder this file lives in.
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def _database_url():
    """Return the database URL, falling back to a local SQLite file."""
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        # No DATABASE_URL set: use a simple file-based SQLite database.
        return "sqlite:///" + os.path.join(BASE_DIR, "jobs.db")
    # Name the driver explicitly ("+psycopg2"). A plain "postgresql://" lets
    # SQLAlchemy pick its default driver, which in SQLAlchemy 2.1+ is psycopg
    # version 3, not the psycopg2-binary package we install.
    # Some providers also give "postgres://", which SQLAlchemy doesn't accept.
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = "postgresql+psycopg2://" + url[len(prefix):]
    return url


class Config:
    # Used to sign the session cookie. Always set a real one in production!
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-insecure-key")
    # "Lax" stops other websites from sending requests with your session cookie.
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_HTTPONLY = True  # JavaScript can't read the session cookie

    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # saves memory; we don't need it
    # pool_pre_ping checks a connection is still alive before using it.
    # Neon closes idle connections, so this avoids "connection closed" errors.
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # Temporary folder for uploaded resumes (files are deleted right after parsing).
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    # Flask rejects any request bigger than this with a 413 error.
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    ALLOWED_EXTENSIONS = {"pdf"}

    # Options for the location dropdown on the home page.
    LOCATIONS = ["Any", "Bengaluru", "Mumbai", "Pune", "Hyderabad",
                 "Delhi NCR", "Chennai", "Ahmedabad", "Remote"]
    JOB_TYPES = ["Any", "internship", "full-time"]


class TestConfig(Config):
    """Settings used by pytest: an in-memory database that vanishes after tests."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
