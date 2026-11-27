import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from .env")

engine = create_engine(DATABASE_URL)


def run_query(task, sql, params=None):
    print(f"\n{'=' * 60}")
    print(task)
    print("=" * 60)
    print("SQL:")
    print(sql)
    print("Parameters:", params or {})

    with engine.connect() as connection:
        result = connection.execute(text(sql), params or {})
        rows = result.mappings().all()

        for row in rows:
            print(dict(row))

        print("Rows returned:", len(rows))


def run_update(task, sql, params=None):
    print(f"\n{'=' * 60}")
    print(task)
    print("=" * 60)
    print("SQL:")
    print(sql)
    print("Parameters:", params or {})

    with engine.begin() as connection:
        result = connection.execute(text(sql), params or {})
        print("Rows affected:", result.rowcount)

def create_schema_and_seed():
    print("\n" + "=" * 60)
    print("PART 2 - TASK 1: CREATE DATABASE TABLES")
    print("PART 2 - TASK 2: INSERT SAMPLE DATA")
    print("=" * 60)

    schema_path = os.path.join("database", "schema.sql")
    seed_path = os.path.join("database", "seed.sql")

    with open(schema_path, "r", encoding="utf-8") as file:
        schema_sql = file.read()

    with open(seed_path, "r", encoding="utf-8") as file:
        seed_sql = file.read()

    task_url = DATABASE_URL.replace(
        "/conference_db",
        "/conference_task1_db"
    )

    task_engine = create_engine(task_url)

    try:
        with task_engine.begin() as connection:
            connection.exec_driver_sql(
                "DROP SCHEMA public CASCADE"
            )
            connection.exec_driver_sql(
                "CREATE SCHEMA public"
            )

            connection.exec_driver_sql(schema_sql)

            print("\nAll tables created.")

            connection.exec_driver_sql(seed_sql)

            print("Sample data inserted.")

        with task_engine.connect() as connection:
            result = connection.execute(
                text("""
                    SELECT table_name
                    FROM information_schema.tables
                    WHERE table_schema = 'public'
                      AND table_type = 'BASE TABLE'
                    ORDER BY table_name
                """)
            )

            tables = result.scalars().all()

            print("\nTABLE COUNTS:")

            total_rows = 0

            for table in tables:
                count = connection.execute(
                    text(f'SELECT COUNT(*) FROM "{table}"')
                ).scalar_one()

                print(f"{table}: {count}")
                total_rows += count

            print("\nTotal tables created:", len(tables))
            print("Total rows inserted:", total_rows)

    finally:
        task_engine.dispose()


def create_schedule_view():
    print("\n" + "=" * 60)
    print("PART 2 - TASK 8: CREATE ACCEPTED PAPER SCHEDULE VIEW")
    print("=" * 60)

    sql = """
        CREATE OR REPLACE VIEW accepted_paper_schedule AS
        SELECT
            p.paper_id,
            p.title AS paper_title,
            c.conference_id,
            c.acronym,
            t.name AS track_name,
            s.session_id,
            s.title AS session_title,
            s.session_date,
            s.start_time,
            s.end_time,
            s.room_label,
            chair.given_name || ' ' || chair.surname AS chair_name,
            author_user.given_name || ' ' || author_user.surname
                AS corresponding_author_name,
            author_user.email AS corresponding_author_email
        FROM paper p
        JOIN track t
            ON p.track_id = t.track_id
        JOIN conference c
            ON t.conference_id = c.conference_id
        JOIN conference_session s
            ON p.session_id = s.session_id
        JOIN app_user chair
            ON s.chair_id = chair.user_id
        JOIN paper_author pa
            ON p.paper_id = pa.paper_id
           AND pa.is_corresponding = TRUE
        JOIN app_user author_user
            ON pa.author_id = author_user.user_id
        WHERE p.status = 'accepted'
    """

    with engine.begin() as connection:
        connection.execute(text(sql))

    print("View accepted_paper_schedule created successfully.")
    print("SQL:")
    print(sql)


def run_update_demo(task, select_sql, update_sql, params, select_params=None):
    print("\n" + "=" * 60)
    print(task)
    print("=" * 60)

    with engine.connect() as connection:
        transaction = connection.begin()

        try:
            print("\nBEFORE UPDATE:")
            print("SQL:", select_sql)

            before = connection.execute(
                text(select_sql),
                select_params or params
            ).mappings().all()

            for row in before:
                print(dict(row))

            print("\nUPDATE SQL:")
            print(update_sql)
            print("Parameters:", params)

            result = connection.execute(text(update_sql), params)
            print("Rows affected:", result.rowcount)

            print("\nAFTER UPDATE:")

            after = connection.execute(
                text(select_sql),
                select_params or params
            ).mappings().all()

            for row in after:
                print(dict(row))

        finally:
            transaction.rollback()
            print("\nTransaction rolled back. Original data preserved.")


def run_delete_demo(task, select_sql, delete_sql, params=None):
    params = params or {}

    print("\n" + "=" * 60)
    print(task)
    print("=" * 60)

    with engine.connect() as connection:
        transaction = connection.begin()

        try:
            print("\nBEFORE DELETE:")
            print("SQL:", select_sql)

            before = connection.execute(
                text(select_sql),
                params
            ).mappings().all()

            for row in before:
                print(dict(row))

            print("Rows found:", len(before))

            print("\nDELETE SQL:")
            print(delete_sql)
            print("Parameters:", params)

            result = connection.execute(
                text(delete_sql),
                params
            )

            print("Rows deleted:", result.rowcount)

            print("\nAFTER DELETE:")

            after = connection.execute(
                text(select_sql),
                params
            ).mappings().all()

            for row in after:
                print(dict(row))

            print("Rows remaining:", len(after))

        finally:
            transaction.rollback()
            print("\nTransaction rolled back. Original data preserved.")


if __name__ == "__main__":
    create_schema_and_seed()

    run_query(
        "CONNECTION TEST",
        "SELECT current_database() AS database_name, current_user AS username"
    )

    run_update_demo(
        "PART 2 - TASK 3.1: UPDATE ARMAN'S PHONE NUMBER",
        """
        SELECT user_id, given_name, surname, email, phone_number
        FROM app_user
        WHERE email = :email
        """,
        """
        UPDATE app_user
        SET phone_number = :phone
        WHERE email = :email
        """,
        {
            "email": "arman.armanov@example.com",
            "phone": "+77773414141"
        }
    )

    run_update_demo(
        "PART 2 - TASK 3.2: UPDATE CONFERENCE REVIEW DEADLINES",
        """
        SELECT conference_id, acronym, city, review_deadline
        FROM conference
        ORDER BY conference_id
        """,
        """
        UPDATE conference
        SET review_deadline = review_deadline +
            CASE
                WHEN city = 'Astana' THEN 7
                ELSE 3
            END
        """,
        {},
        {}
    )

    run_delete_demo(
        "PART 2 - TASK 4.1: DELETE AMINA'S WITHDRAWN PAPERS",
        """
        SELECT
            p.paper_id,
            p.title,
            p.status,
            u.given_name,
            u.surname
        FROM paper p
        JOIN paper_author pa
            ON p.paper_id = pa.paper_id
        JOIN author a
            ON pa.author_id = a.author_id
        JOIN app_user u
            ON a.author_id = u.user_id
        WHERE p.status = 'withdrawn'
          AND pa.is_corresponding = TRUE
          AND u.email = :email
        ORDER BY p.paper_id
        """,
        """
        DELETE FROM paper p
        WHERE p.status = 'withdrawn'
          AND EXISTS (
              SELECT 1
              FROM paper_author pa
              JOIN author a
                  ON pa.author_id = a.author_id
              JOIN app_user u
                  ON a.author_id = u.user_id
              WHERE pa.paper_id = p.paper_id
                AND pa.is_corresponding = TRUE
                AND u.email = :email
          )
        """,
        {"email": "amina.aminova@example.com"}
    )

    run_delete_demo(
        "PART 2 - TASK 4.2: DELETE EMPTY ASTANA SESSIONS",
        """
        SELECT
            s.session_id,
            s.title,
            s.conference_id,
            c.acronym,
            c.city
        FROM conference_session s
        JOIN conference c
            ON s.conference_id = c.conference_id
        WHERE c.city = 'Astana'
          AND NOT EXISTS (
              SELECT 1
              FROM paper p
              WHERE p.session_id = s.session_id
          )
        ORDER BY s.session_id
        """,
        """
        DELETE FROM conference_session s
        USING conference c
        WHERE s.conference_id = c.conference_id
          AND c.city = 'Astana'
          AND NOT EXISTS (
              SELECT 1
              FROM paper p
              WHERE p.session_id = s.session_id
          )
        """
    )

    run_query(
        "PART 2 - TASK 5.1: ACCEPTED PAPERS",
        """
        SELECT
            p.paper_id,
            p.title,
            u.given_name || ' ' || u.surname AS corresponding_author,
            u.email AS corresponding_author_email,
            t.name AS track_name,
            c.conference_id,
            c.acronym
        FROM paper p
        JOIN track t
            ON p.track_id = t.track_id
        JOIN conference c
            ON t.conference_id = c.conference_id
        JOIN paper_author pa
            ON p.paper_id = pa.paper_id
           AND pa.is_corresponding = TRUE
        JOIN author a
            ON pa.author_id = a.author_id
        JOIN app_user u
            ON a.author_id = u.user_id
        WHERE p.status = 'accepted'
        ORDER BY p.paper_id
        """
    )

    run_query(
        "PART 2 - TASK 5.2: PAPERS ABOUT MACHINE LEARNING",
        """
        SELECT
            paper_id,
            title,
            abstract
        FROM paper
        WHERE abstract ILIKE :phrase
        ORDER BY paper_id
        """,
        {"phrase": "%machine learning%"}
    )

    run_query(
        "PART 2 - TASK 5.3: VERSIONS OF A SELECTED PAPER",
        """
        SELECT
            paper_id,
            version_no,
            file_location,
            uploaded_at,
            change_note
        FROM paper_version
        WHERE paper_id = :paper_id
        ORDER BY version_no DESC
        """,
        {"paper_id": 1}
    )

    run_query(
        "PART 2 - TASK 5.4: QUALIFIED DATABASES REVIEWERS",
        """
        SELECT DISTINCT
            r.reviewer_id,
            u.given_name,
            u.surname,
            r.years_experience
        FROM conference_reviewer cr
        JOIN reviewer r
            ON cr.reviewer_id = r.reviewer_id
        JOIN app_user u
            ON r.reviewer_id = u.user_id
        JOIN reviewer_expertise re
            ON r.reviewer_id = re.reviewer_id
        WHERE cr.conference_id = :conference_id
          AND re.area_label = :expertise
          AND r.years_experience >= :min_experience
        ORDER BY r.reviewer_id
        """,
        {
            "conference_id": 1,
            "expertise": "Databases",
            "min_experience": 3
        }
    )

    run_query(
        "PART 2 - TASK 6.1: PAPER AND AUTHOR COUNTS PER TRACK",
        """
        SELECT
            t.track_id,
            t.name AS track_name,
            t.conference_id,
            COUNT(DISTINCT p.paper_id) AS paper_count,
            COUNT(DISTINCT pa.author_id) AS author_count
        FROM track t
        LEFT JOIN paper p
            ON t.track_id = p.track_id
        LEFT JOIN paper_author pa
            ON p.paper_id = pa.paper_id
        GROUP BY t.track_id, t.name, t.conference_id
        ORDER BY t.track_id
        """
    )

    run_query(
        "PART 2 - TASK 6.2: REVIEW COUNTS AND AVERAGE SCORES",
        """
        SELECT
            r.reviewer_id,
            u.given_name || ' ' || u.surname AS reviewer_name,
            COUNT(rv.review_id) AS completed_reviews,
            ROUND(AVG(rv.overall_score), 2) AS avg_overall_score
        FROM reviewer r
        JOIN app_user u
            ON r.reviewer_id = u.user_id
        LEFT JOIN review rv
            ON r.reviewer_id = rv.reviewer_id
        GROUP BY r.reviewer_id, u.given_name, u.surname
        ORDER BY r.reviewer_id
        """
    )

    run_query(
        "PART 2 - TASK 6.3: CONFERENCE STATISTICS",
        """
        WITH paper_stats AS (
            SELECT
                t.conference_id,
                COUNT(p.paper_id) AS paper_count,
                COUNT(p.paper_id) FILTER (
                    WHERE p.status = 'accepted'
                ) AS accepted_count
            FROM track t
            LEFT JOIN paper p
                ON t.track_id = p.track_id
            GROUP BY t.conference_id
        ),
        review_stats AS (
            SELECT
                t.conference_id,
                AVG(rv.overall_score) AS avg_overall_score
            FROM track t
            JOIN paper p
                ON t.track_id = p.track_id
            JOIN review rv
                ON p.paper_id = rv.paper_id
            GROUP BY t.conference_id
        )
        SELECT
            c.conference_id,
            c.acronym,
            COALESCE(ps.paper_count, 0) AS paper_count,
            COALESCE(ps.accepted_count, 0) AS accepted_count,
            ROUND(rs.avg_overall_score, 2) AS avg_overall_score
        FROM conference c
        LEFT JOIN paper_stats ps
            ON c.conference_id = ps.conference_id
        LEFT JOIN review_stats rs
            ON c.conference_id = rs.conference_id
        ORDER BY c.conference_id
        """
    )

    run_query(
        "PART 2 - TASK 6.4: REVIEWERS ABOVE AVERAGE REVIEW COUNT",
        """
        WITH reviewer_stats AS (
            SELECT
                r.reviewer_id,
                u.given_name || ' ' || u.surname AS reviewer_name,
                COUNT(rv.review_id) AS completed_reviews,
                AVG(rv.overall_score) AS avg_overall_score
            FROM reviewer r
            JOIN app_user u
                ON r.reviewer_id = u.user_id
            LEFT JOIN review rv
                ON r.reviewer_id = rv.reviewer_id
            GROUP BY r.reviewer_id, u.given_name, u.surname
        ),
        average_reviews AS (
            SELECT AVG(completed_reviews) AS avg_review_count
            FROM reviewer_stats
        )
        SELECT
            rs.reviewer_id,
            rs.reviewer_name,
            rs.completed_reviews,
            ROUND(rs.avg_overall_score, 2) AS avg_overall_score
        FROM reviewer_stats rs
        CROSS JOIN average_reviews ar
        WHERE rs.completed_reviews > ar.avg_review_count
        ORDER BY rs.reviewer_id
        """
    )

    run_query(
        "PART 2 - TASK 7: ACCEPTANCE RATE PER CONFERENCE",
        """
        SELECT
            c.conference_id,
            c.acronym,
            COUNT(p.paper_id) FILTER (
                WHERE p.status = 'accepted'
            ) AS accepted_count,
            COUNT(p.paper_id) FILTER (
                WHERE p.status = 'rejected'
            ) AS rejected_count,
            ROUND(
                100.0 * COUNT(p.paper_id) FILTER (
                    WHERE p.status = 'accepted'
                )
                / NULLIF(
                    COUNT(p.paper_id) FILTER (
                        WHERE p.status IN ('accepted', 'rejected')
                    ),
                    0
                ),
                2
            ) AS acceptance_rate
        FROM conference c
        LEFT JOIN track t
            ON c.conference_id = t.conference_id
        LEFT JOIN paper p
            ON t.track_id = p.track_id
        GROUP BY c.conference_id, c.acronym
        ORDER BY c.conference_id
        """
    )

    create_schedule_view()

    run_query(
        "PART 2 - TASK 8: QUERY ACCEPTED PAPER SCHEDULE",
        """
        SELECT *
        FROM accepted_paper_schedule
        ORDER BY
            conference_id,
            session_date,
            start_time,
            session_id,
            paper_id
        """
    )


engine.dispose()