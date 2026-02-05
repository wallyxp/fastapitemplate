
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
import os
from pathlib import Path
from dotenv import load_dotenv


current_dir = Path(__file__).resolve().parent
project_root = current_dir.parent
env_path = project_root / ".env"

load_dotenv(dotenv_path=env_path)

postgres_url = os.getenv("DB_URL")
print(postgres_url)
engine = create_engine(postgres_url)
SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)