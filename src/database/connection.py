import os
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()
DEFAULT_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/causal"


def get_engine():
    return create_engine(os.getenv("DATABASE_URL", DEFAULT_URL))
