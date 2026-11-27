
import os
from pathlib import Path
import psycopg

base_dir = Path(__file__).resolve().parent
database_url = os.environ["DATABASE_URL"]

schema_file = base_dir / "database" / "schema.sql"
seed_file = base_dir / "database" / "seed.sql"

with psycopg.connect(database_url) as connection:
    with connection.cursor() as cursor:
        cursor.execute("SELECT to_regclass('public.app_user')")
        exists = cursor.fetchone()[0]

        if exists:
            print("Database already initialized. Skipping.")
        else:
            print("Creating database schema...")
            cursor.execute(
                schema_file.read_text(encoding="utf-8"),
                prepare=False
            )

            print("Inserting seed data...")
            cursor.execute(
                seed_file.read_text(encoding="utf-8"),
                prepare=False
            )

            cursor.execute("""
                SELECT
                    (SELECT COUNT(*) FROM app_user),
                    (SELECT COUNT(*) FROM paper),
                    (SELECT COUNT(*) FROM review)
            """)

            users, papers, reviews = cursor.fetchone()

            print("Database initialized successfully.")
            print("Users:", users)
            print("Papers:", papers)
            print("Reviews:", reviews)
