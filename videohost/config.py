import os
from pathlib import Path
BASE = Path(__file__).resolve().parent
class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + str(BASE / "instance" / "videohost.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = str(BASE / "uploads")
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "webm", "mov"}
