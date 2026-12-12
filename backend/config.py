import os
from pathlib import Path
from dotenv import load_dotenv
BASE_DIR=Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')
class Config:
    SECRET_KEY=os.getenv('SECRET_KEY','dev-only-change-this-secret-key')
    SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL','sqlite:///'+str(BASE_DIR/'campus_helpdesk.db'))
    SQLALCHEMY_TRACK_MODIFICATIONS=False
    SESSION_COOKIE_HTTPONLY=True
    SESSION_COOKIE_SAMESITE='Lax'
    SESSION_COOKIE_SECURE=os.getenv('COOKIE_SECURE','false').lower()=='true'
    REMEMBER_COOKIE_HTTPONLY=True
    MAX_CONTENT_LENGTH=5*1024*1024
    UPLOAD_FOLDER=os.getenv('UPLOAD_FOLDER',str(BASE_DIR/'instance'/'uploads'))
    SEED_ENABLED=os.getenv('SEED_ENABLED','false').lower()=='true'
