# backend/alembic/env.py

import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context

# App-Pfad hinzufügen
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.models.base import Base

# Alle Models importieren damit Alembic sie kennt
from app.models import (
    benutzer, fachabteilung, ausbilder, beruf,
    lehrgang, klasse, raum, firma, berufsschule,
    kalender, urlaub, wochenplan, planung, konflikte,
)

config = context.config

# DB-URL aus Environment
database_url = os.getenv(
    "DATABASE_URL",
    "postgresql://bildungsplaner:sicheres_passwort_123@localhost:5432/bildungsplaner"
)
config.set_main_option("sqlalchemy.url", database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()