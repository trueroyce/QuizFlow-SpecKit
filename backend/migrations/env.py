"""Alembic environment. The URL is passed in by tests or read from QUIZFLOW_DATABASE_URL."""
import os

from alembic import context
from sqlalchemy import create_engine, pool

from app.models import Base

url = context.config.attributes.get("database_url") or os.environ.get("QUIZFLOW_DATABASE_URL")
if not url:
    raise RuntimeError("QUIZFLOW_DATABASE_URL 未設定")

engine = create_engine(url, poolclass=pool.NullPool)
try:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
finally:
    engine.dispose()
