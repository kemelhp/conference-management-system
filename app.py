
import os
from datetime import date
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing from .env")

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "conference-management-secret")

engine = create_engine(DATABASE_URL)


def fetch_all(sql, params=None):
    with engine.connect() as connection:
        return connection.execute(
            text(sql), params or {}
        ).mappings().all()


def fetch_one(sql, params=None):
    with engine.connect() as connection:
        return connection.execute(
            text(sql), params or {}
        ).mappings().first()


def execute_sql(sql, params=None):
    with engine.begin() as connection:
        return connection.execute(text(sql), params or {})


@app.route("/")
def index():
    stats = fetch_one("""
        SELECT
            (SELECT COUNT(*) FROM app_user) AS users,
            (SELECT COUNT(*) FROM paper) AS papers,
            (SELECT COUNT(*) FROM review) AS reviews,
            (SELECT COUNT(*) FROM conference_session) AS sessions
    """)

    recent_papers = fetch_all("""
        SELECT paper_id, title, status
        FROM paper
        ORDER BY paper_id DESC
        LIMIT 5
    """)

    return render_template(
        "index.html",
        stats=stats,
        recent_papers=recent_papers
    )


@app.route("/users", methods=["GET", "POST"])
def users():
    if request.method == "POST":
        try:
            with engine.begin() as connection:
                result = connection.execute(
                    text("""
                        INSERT INTO app_user
                            (given_name, surname, email, affiliation,
                             country, phone_number)
                        VALUES
                            (:given_name, :surname, :email, :affiliation,
                             :country, :phone_number)
                        RETURNING user_id
                    """),
                    {
                        "given_name": request.form["given_name"].strip(),
                        "surname": request.form["surname"].strip(),
                        "email": request.form["email"].strip(),
                        "affiliation": request.form["affiliation"].strip(),
                        "country": request.form["country"].strip(),
                        "phone_number": request.form.get("phone_number", "").strip() or None
                    }
                )

                user_id = result.scalar_one()
                role = request.form.get("role")

                if role in ("author", "both"):
                    connection.execute(
                        text("""
                            INSERT INTO author (author_id, orcid)
                            VALUES (:user_id, :orcid)
                        """),
                        {
                            "user_id": user_id,
                            "orcid": request.form.get("orcid", "").strip() or None
                        }
                    )

                    areas = request.form.get("research_areas", "")
                    for area in set(x.strip() for x in areas.split(",") if x.strip()):
                        connection.execute(
                            text("""
                                INSERT INTO author_research_area
                                    (author_id, area_label)
                                VALUES (:user_id, :area)
                            """),
                            {"user_id": user_id, "area": area}
                        )

                if role in ("reviewer", "both"):
                    connection.execute(
                        text("""
                            INSERT INTO reviewer (reviewer_id, years_experience)
                            VALUES (:user_id, :years)
                        """),
                        {
                            "user_id": user_id,
                            "years": int(request.form.get("years_experience") or 0)
                        }
                    )

                    expertise = request.form.get("expertise", "")
                    for area in set(x.strip() for x in expertise.split(",") if x.strip()):
                        connection.execute(
                            text("""
                                INSERT INTO reviewer_expertise
                                    (reviewer_id, area_label)
                                VALUES (:user_id, :area)
                            """),
                            {"user_id": user_id, "area": area}
                        )

            flash("User created successfully.", "success")

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not create user: {error}", "error")

        return redirect(url_for("users"))

    user_list = fetch_all("""
        SELECT
            u.user_id,
            u.given_name,
            u.surname,
            u.email,
            u.affiliation,
            u.country,
            u.phone_number,
            CASE
                WHEN a.author_id IS NOT NULL AND r.reviewer_id IS NOT NULL
                    THEN 'Author and Reviewer'
                WHEN a.author_id IS NOT NULL THEN 'Author'
                WHEN r.reviewer_id IS NOT NULL THEN 'Reviewer'
                ELSE 'User'
            END AS role
        FROM app_user u
        LEFT JOIN author a ON u.user_id = a.author_id
        LEFT JOIN reviewer r ON u.user_id = r.reviewer_id
        ORDER BY u.user_id
    """)

    return render_template("users.html", users=user_list)

@app.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
def edit_user(user_id):
    if request.method == "POST":
        try:
            with engine.begin() as connection:
                connection.execute(
                    text("""
                        UPDATE app_user
                        SET given_name = :given_name,
                            surname = :surname,
                            email = :email,
                            affiliation = :affiliation,
                            country = :country,
                            phone_number = :phone_number
                        WHERE user_id = :user_id
                    """),
                    {
                        "user_id": user_id,
                        "given_name": request.form["given_name"].strip(),
                        "surname": request.form["surname"].strip(),
                        "email": request.form["email"].strip(),
                        "affiliation": request.form["affiliation"].strip(),
                        "country": request.form["country"].strip(),
                        "phone_number": request.form.get("phone_number", "").strip() or None
                    }
                )

            flash("User updated successfully.", "success")
            return redirect(url_for("users"))

        except SQLAlchemyError as error:
            flash(f"Could not update user: {error}", "error")

    user = fetch_one(
        "SELECT * FROM app_user WHERE user_id = :user_id",
        {"user_id": user_id}
    )

    if not user:
        flash("User not found.", "error")
        return redirect(url_for("users"))

    return render_template("edit_user.html", user=user)


@app.route("/users/<int:user_id>/delete", methods=["POST"])
def delete_user(user_id):
    try:
        with engine.begin() as connection:
            linked = connection.execute(
                text("""
                    SELECT
                        EXISTS (
                            SELECT 1 FROM paper_author
                            WHERE author_id = :user_id
                        )
                        OR EXISTS (
                            SELECT 1 FROM review
                            WHERE reviewer_id = :user_id
                        )
                        OR EXISTS (
                            SELECT 1 FROM track
                            WHERE coordinator_id = :user_id
                        )
                        OR EXISTS (
                            SELECT 1 FROM conference_session
                            WHERE chair_id = :user_id
                        ) AS is_linked
                """),
                {"user_id": user_id}
            ).scalar_one()

            if linked:
                raise ValueError(
                    "This user is linked to papers, reviews, tracks, or sessions. "
                    "Remove those relationships before deleting the user."
                )

            result = connection.execute(
                text("DELETE FROM app_user WHERE user_id = :user_id"),
                {"user_id": user_id}
            )

            if result.rowcount == 0:
                raise ValueError("User not found.")

        flash("User deleted successfully.", "success")

    except (SQLAlchemyError, ValueError) as error:
        flash(f"Could not delete user: {error}", "error")

    return redirect(url_for("users"))


@app.route("/papers", methods=["GET", "POST"])
def papers():
    if request.method == "POST":
        try:
            author_ids = list(dict.fromkeys(
                int(x.strip())
                for x in request.form.get("author_ids", "").split(",")
                if x.strip()
            ))

            corresponding_id = int(request.form["corresponding_author_id"])

            if not author_ids or corresponding_id not in author_ids:
                raise ValueError(
                    "Add at least one author and select a corresponding author from that list."
                )

            with engine.begin() as connection:
                result = connection.execute(
                    text("""
                        INSERT INTO paper
                            (track_id, title, abstract, submission_date, status)
                        VALUES
                            (:track_id, :title, :abstract, :submission_date, :status)
                        RETURNING paper_id
                    """),
                    {
                        "track_id": int(request.form["track_id"]),
                        "title": request.form["title"].strip(),
                        "abstract": request.form["abstract"].strip(),
                        "submission_date": request.form["submission_date"],
                        "status": request.form["status"]
                    }
                )

                paper_id = result.scalar_one()

                for position, author_id in enumerate(author_ids, start=1):
                    connection.execute(
                        text("""
                            INSERT INTO paper_author
                                (paper_id, author_id, author_position, is_corresponding)
                            VALUES
                                (:paper_id, :author_id, :position, :is_corresponding)
                        """),
                        {
                            "paper_id": paper_id,
                            "author_id": author_id,
                            "position": position,
                            "is_corresponding": author_id == corresponding_id
                        }
                    )

                keywords = request.form.get("keywords", "")
                for keyword in set(x.strip() for x in keywords.split(",") if x.strip()):
                    connection.execute(
                        text("""
                            INSERT INTO paper_keyword (paper_id, keyword)
                            VALUES (:paper_id, :keyword)
                        """),
                        {"paper_id": paper_id, "keyword": keyword}
                    )

                connection.execute(
                    text("""
                        INSERT INTO paper_version
                            (paper_id, version_no, file_location, uploaded_at, change_note)
                        VALUES
                            (:paper_id, 1, :file_location, CURRENT_TIMESTAMP, :change_note)
                    """),
                    {
                        "paper_id": paper_id,
                        "file_location": request.form.get("file_location", "").strip()
                            or f"papers/{paper_id}/version1.pdf",
                        "change_note": "Initial submission"
                    }
                )

            flash("Paper and its initial version created successfully.", "success")

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not create paper: {error}", "error")

        return redirect(url_for("papers"))

    paper_list = fetch_all("""
        SELECT
            p.paper_id,
            p.title,
            p.status,
            t.name AS track_name,
            c.acronym,
            u.given_name || ' ' || u.surname AS corresponding_author
        FROM paper p
        JOIN track t ON p.track_id = t.track_id
        JOIN conference c ON t.conference_id = c.conference_id
        LEFT JOIN paper_author pa
            ON p.paper_id = pa.paper_id
           AND pa.is_corresponding = TRUE
        LEFT JOIN app_user u ON pa.author_id = u.user_id
        ORDER BY p.paper_id
    """)

    tracks = fetch_all("""
        SELECT track_id, name, conference_id
        FROM track
        ORDER BY conference_id, track_id
    """)

    authors = fetch_all("""
        SELECT a.author_id, u.given_name, u.surname
        FROM author a
        JOIN app_user u ON a.author_id = u.user_id
        ORDER BY a.author_id
    """)

    return render_template(
        "papers.html",
        papers=paper_list,
        tracks=tracks,
        authors=authors
    )



@app.route("/papers/<int:paper_id>/edit", methods=["GET", "POST"])
def edit_paper(paper_id):
    if request.method == "POST":
        try:
            author_ids = list(dict.fromkeys(
                int(x.strip())
                for x in request.form.get("author_ids", "").split(",")
                if x.strip()
            ))
            corresponding_id = int(request.form["corresponding_author_id"])

            if not author_ids or corresponding_id not in author_ids:
                raise ValueError("Select at least one author and a corresponding author from that list.")

            with engine.begin() as connection:
                paper = connection.execute(
                    text("""
                        SELECT p.session_id, p.status, t.conference_id
                        FROM paper p
                        JOIN track t ON p.track_id = t.track_id
                        WHERE p.paper_id = :paper_id
                    """),
                    {"paper_id": paper_id}
                ).mappings().first()

                if not paper:
                    raise ValueError("Paper not found.")

                track_conference = connection.execute(
                    text("""
                        SELECT conference_id
                        FROM track
                        WHERE track_id = :track_id
                    """),
                    {"track_id": int(request.form["track_id"])}
                ).scalar_one_or_none()

                if track_conference is None:
                    raise ValueError("Selected track does not exist.")

                new_status = request.form["status"]

                if paper["session_id"] is not None:
                    session_conference = connection.execute(
                        text("""
                            SELECT conference_id
                            FROM conference_session
                            WHERE session_id = :session_id
                        """),
                        {"session_id": paper["session_id"]}
                    ).scalar_one()

                    if new_status != "accepted" or track_conference != session_conference:
                        raise ValueError("A scheduled paper must remain accepted and belong to the session's conference.")

                self_review = connection.execute(
                    text("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM review
                            WHERE paper_id = :paper_id
                              AND reviewer_id = ANY(:author_ids)
                        )
                    """),
                    {"paper_id": paper_id, "author_ids": author_ids}
                ).scalar_one()

                if self_review:
                    raise ValueError("A paper author cannot also be one of its reviewers.")

                connection.execute(
                    text("""
                        UPDATE paper
                        SET track_id = :track_id,
                            title = :title,
                            abstract = :abstract,
                            submission_date = :submission_date,
                            status = :status
                        WHERE paper_id = :paper_id
                    """),
                    {
                        "paper_id": paper_id,
                        "track_id": int(request.form["track_id"]),
                        "title": request.form["title"].strip(),
                        "abstract": request.form["abstract"].strip(),
                        "submission_date": request.form["submission_date"],
                        "status": new_status
                    }
                )

                connection.execute(
                    text("DELETE FROM paper_author WHERE paper_id = :paper_id"),
                    {"paper_id": paper_id}
                )

                for position, author_id in enumerate(author_ids, start=1):
                    connection.execute(
                        text("""
                            INSERT INTO paper_author
                                (paper_id, author_id, author_position, is_corresponding)
                            VALUES
                                (:paper_id, :author_id, :position, :is_corresponding)
                        """),
                        {
                            "paper_id": paper_id,
                            "author_id": author_id,
                            "position": position,
                            "is_corresponding": author_id == corresponding_id
                        }
                    )

                connection.execute(
                    text("DELETE FROM paper_keyword WHERE paper_id = :paper_id"),
                    {"paper_id": paper_id}
                )

                keywords = request.form.get("keywords", "")
                for keyword in set(x.strip() for x in keywords.split(",") if x.strip()):
                    connection.execute(
                        text("""
                            INSERT INTO paper_keyword (paper_id, keyword)
                            VALUES (:paper_id, :keyword)
                        """),
                        {"paper_id": paper_id, "keyword": keyword}
                    )

            flash("Paper updated successfully.", "success")
            return redirect(url_for("papers"))

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not update paper: {error}", "error")

    paper = fetch_one(
        "SELECT * FROM paper WHERE paper_id = :paper_id",
        {"paper_id": paper_id}
    )

    if not paper:
        flash("Paper not found.", "error")
        return redirect(url_for("papers"))

    tracks = fetch_all("SELECT track_id, name, conference_id FROM track ORDER BY conference_id, track_id")
    authors = fetch_all("""
        SELECT a.author_id, u.given_name, u.surname
        FROM author a
        JOIN app_user u ON a.author_id = u.user_id
        ORDER BY a.author_id
    """)
    selected_authors = fetch_all("""
        SELECT author_id, is_corresponding
        FROM paper_author
        WHERE paper_id = :paper_id
        ORDER BY author_position
    """, {"paper_id": paper_id})
    keywords = fetch_all(
        "SELECT keyword FROM paper_keyword WHERE paper_id = :paper_id ORDER BY keyword",
        {"paper_id": paper_id}
    )

    return render_template(
        "edit_paper.html",
        paper=paper,
        tracks=tracks,
        authors=authors,
        selected_authors=selected_authors,
        keywords=keywords
    )


@app.route("/papers/<int:paper_id>/delete", methods=["POST"])
def delete_paper(paper_id):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("DELETE FROM paper WHERE paper_id = :paper_id"),
                {"paper_id": paper_id}
            )

            if result.rowcount == 0:
                raise ValueError("Paper not found.")

        flash("Paper and its related records deleted successfully.", "success")

    except (SQLAlchemyError, ValueError) as error:
        flash(f"Could not delete paper: {error}", "error")

    return redirect(url_for("papers"))


@app.route("/reviews", methods=["GET", "POST"])
def reviews():
    if request.method == "POST":
        try:
            paper_id = int(request.form["paper_id"])
            reviewer_id = int(request.form["reviewer_id"])

            with engine.begin() as connection:
                is_author = connection.execute(
                    text("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM paper_author
                            WHERE paper_id = :paper_id
                              AND author_id = :reviewer_id
                        )
                    """),
                    {
                        "paper_id": paper_id,
                        "reviewer_id": reviewer_id
                    }
                ).scalar_one()

                if is_author:
                    raise ValueError("A reviewer cannot review their own paper.")

                connection.execute(
                    text("""
                        INSERT INTO review
                            (paper_id, reviewer_id, overall_score,
                             recommendation, comments_for_authors,
                             confidential_comments, review_submission_date)
                        VALUES
                            (:paper_id, :reviewer_id, :score,
                             :recommendation, :comments,
                             :confidential, CURRENT_TIMESTAMP)
                    """),
                    {
                        "paper_id": paper_id,
                        "reviewer_id": reviewer_id,
                        "score": int(request.form["overall_score"]),
                        "recommendation": request.form["recommendation"],
                        "comments": request.form["comments"].strip(),
                        "confidential": request.form.get("confidential_comments", "").strip() or None
                    }
                )

            flash("Review submitted successfully.", "success")

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not submit review: {error}", "error")

        return redirect(url_for("reviews"))

    review_list = fetch_all("""
        SELECT
            rv.review_id,
            p.title AS paper_title,
            u.given_name || ' ' || u.surname AS reviewer_name,
            rv.overall_score,
            rv.recommendation,
            rv.review_submission_date
        FROM review rv
        JOIN paper p ON rv.paper_id = p.paper_id
        JOIN reviewer r ON rv.reviewer_id = r.reviewer_id
        JOIN app_user u ON r.reviewer_id = u.user_id
        ORDER BY rv.review_id
    """)

    paper_list = fetch_all("""
        SELECT paper_id, title
        FROM paper
        ORDER BY paper_id
    """)

    reviewer_list = fetch_all("""
        SELECT r.reviewer_id, u.given_name, u.surname
        FROM reviewer r
        JOIN app_user u ON r.reviewer_id = u.user_id
        ORDER BY r.reviewer_id
    """)

    return render_template(
        "reviews.html",
        reviews=review_list,
        papers=paper_list,
        reviewers=reviewer_list
    )



@app.route("/reviews/<int:review_id>/edit", methods=["GET", "POST"])
def edit_review(review_id):
    if request.method == "POST":
        try:
            paper_id = int(request.form["paper_id"])
            reviewer_id = int(request.form["reviewer_id"])

            with engine.begin() as connection:
                is_author = connection.execute(
                    text("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM paper_author
                            WHERE paper_id = :paper_id
                              AND author_id = :reviewer_id
                        )
                    """),
                    {"paper_id": paper_id, "reviewer_id": reviewer_id}
                ).scalar_one()

                if is_author:
                    raise ValueError("A reviewer cannot review their own paper.")

                result = connection.execute(
                    text("""
                        UPDATE review
                        SET paper_id = :paper_id,
                            reviewer_id = :reviewer_id,
                            overall_score = :score,
                            recommendation = :recommendation,
                            comments_for_authors = :comments,
                            confidential_comments = :confidential
                        WHERE review_id = :review_id
                    """),
                    {
                        "review_id": review_id,
                        "paper_id": paper_id,
                        "reviewer_id": reviewer_id,
                        "score": int(request.form["overall_score"]),
                        "recommendation": request.form["recommendation"],
                        "comments": request.form["comments"].strip(),
                        "confidential": request.form.get("confidential_comments", "").strip() or None
                    }
                )

                if result.rowcount == 0:
                    raise ValueError("Review not found.")

            flash("Review updated successfully.", "success")
            return redirect(url_for("reviews"))

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not update review: {error}", "error")

    review = fetch_one(
        "SELECT * FROM review WHERE review_id = :review_id",
        {"review_id": review_id}
    )

    if not review:
        flash("Review not found.", "error")
        return redirect(url_for("reviews"))

    paper_list = fetch_all(
        "SELECT paper_id, title FROM paper ORDER BY paper_id"
    )

    reviewer_list = fetch_all("""
        SELECT r.reviewer_id, u.given_name, u.surname
        FROM reviewer r
        JOIN app_user u ON r.reviewer_id = u.user_id
        ORDER BY r.reviewer_id
    """)

    return render_template(
        "edit_review.html",
        review=review,
        papers=paper_list,
        reviewers=reviewer_list
    )


@app.route("/reviews/<int:review_id>/delete", methods=["POST"])
def delete_review(review_id):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("DELETE FROM review WHERE review_id = :review_id"),
                {"review_id": review_id}
            )

            if result.rowcount == 0:
                raise ValueError("Review not found.")

        flash("Review deleted successfully.", "success")

    except (SQLAlchemyError, ValueError) as error:
        flash(f"Could not delete review: {error}", "error")

    return redirect(url_for("reviews"))


@app.route("/sessions", methods=["GET", "POST"])
def sessions():
    if request.method == "POST":
        try:
            with engine.begin() as connection:
                connection.execute(
                    text("""
                        INSERT INTO conference_session
                            (conference_id, title, session_date,
                             start_time, end_time, room_label, chair_id)
                        VALUES
                            (:conference_id, :title, :session_date,
                             :start_time, :end_time, :room_label, :chair_id)
                    """),
                    {
                        "conference_id": int(request.form["conference_id"]),
                        "title": request.form["title"].strip(),
                        "session_date": request.form["session_date"],
                        "start_time": request.form["start_time"],
                        "end_time": request.form["end_time"],
                        "room_label": request.form["room_label"].strip(),
                        "chair_id": int(request.form["chair_id"])
                    }
                )

            flash("Session created successfully.", "success")

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not create session: {error}", "error")

        return redirect(url_for("sessions"))

    session_list = fetch_all("""
        SELECT
            s.session_id,
            s.title,
            s.session_date,
            s.start_time,
            s.end_time,
            s.room_label,
            c.acronym,
            c.city,
            u.given_name || ' ' || u.surname AS chair_name,
            COUNT(p.paper_id) AS paper_count
        FROM conference_session s
        JOIN conference c ON s.conference_id = c.conference_id
        JOIN app_user u ON s.chair_id = u.user_id
        LEFT JOIN paper p ON p.session_id = s.session_id
        GROUP BY
            s.session_id, s.title, s.session_date, s.start_time,
            s.end_time, s.room_label, c.acronym, c.city,
            u.given_name, u.surname
        ORDER BY s.session_date, s.start_time
    """)

    conferences = fetch_all("""
        SELECT conference_id, acronym, city
        FROM conference
        ORDER BY conference_id
    """)

    chairs = fetch_all("""
        SELECT r.reviewer_id, u.given_name, u.surname
        FROM reviewer r
        JOIN app_user u ON r.reviewer_id = u.user_id
        ORDER BY r.reviewer_id
    """)

    accepted_papers = fetch_all("""
        SELECT paper_id, title
        FROM paper
        WHERE status = 'accepted'
        ORDER BY paper_id
    """)

    return render_template(
        "sessions.html",
        sessions=session_list,
        conferences=conferences,
        chairs=chairs,
        accepted_papers=accepted_papers
    )


@app.route("/sessions/assign", methods=["POST"])
def assign_paper():
    try:
        paper_id = int(request.form["paper_id"])
        session_id = int(request.form["session_id"])

        with engine.begin() as connection:
            paper = connection.execute(
                text("""
                    SELECT p.status, t.conference_id
                    FROM paper p
                    JOIN track t ON p.track_id = t.track_id
                    WHERE p.paper_id = :paper_id
                """),
                {"paper_id": paper_id}
            ).mappings().first()

            session = connection.execute(
                text("""
                    SELECT conference_id
                    FROM conference_session
                    WHERE session_id = :session_id
                """),
                {"session_id": session_id}
            ).mappings().first()

            if not paper or not session:
                raise ValueError("The selected paper or session does not exist.")

            if paper["status"] != "accepted":
                raise ValueError("Only accepted papers can be assigned to sessions.")

            if paper["conference_id"] != session["conference_id"]:
                raise ValueError(
                    "The paper and session must belong to the same conference."
                )

            connection.execute(
                text("""
                    UPDATE paper
                    SET session_id = :session_id
                    WHERE paper_id = :paper_id
                """),
                {
                    "paper_id": paper_id,
                    "session_id": session_id
                }
            )

        flash("Paper assigned to session successfully.", "success")

    except (SQLAlchemyError, ValueError) as error:
        flash(f"Could not assign paper: {error}", "error")

    return redirect(url_for("sessions"))



@app.route("/sessions/<int:session_id>/edit", methods=["GET", "POST"])
def edit_session(session_id):
    if request.method == "POST":
        try:
            conference_id = int(request.form["conference_id"])

            with engine.begin() as connection:
                session = connection.execute(
                    text("""
                        SELECT session_id
                        FROM conference_session
                        WHERE session_id = :session_id
                    """),
                    {"session_id": session_id}
                ).first()

                if not session:
                    raise ValueError("Session not found.")

                invalid_papers = connection.execute(
                    text("""
                        SELECT EXISTS (
                            SELECT 1
                            FROM paper p
                            JOIN track t ON p.track_id = t.track_id
                            WHERE p.session_id = :session_id
                              AND (
                                  p.status != 'accepted'
                                  OR t.conference_id != :conference_id
                              )
                        )
                    """),
                    {
                        "session_id": session_id,
                        "conference_id": conference_id
                    }
                ).scalar_one()

                if invalid_papers:
                    raise ValueError(
                        "Cannot change conference because assigned papers must be accepted and belong to that conference."
                    )

                connection.execute(
                    text("""
                        UPDATE conference_session
                        SET conference_id = :conference_id,
                            title = :title,
                            session_date = :session_date,
                            start_time = :start_time,
                            end_time = :end_time,
                            room_label = :room_label,
                            chair_id = :chair_id
                        WHERE session_id = :session_id
                    """),
                    {
                        "session_id": session_id,
                        "conference_id": conference_id,
                        "title": request.form["title"].strip(),
                        "session_date": request.form["session_date"],
                        "start_time": request.form["start_time"],
                        "end_time": request.form["end_time"],
                        "room_label": request.form["room_label"].strip(),
                        "chair_id": int(request.form["chair_id"])
                    }
                )

            flash("Session updated successfully.", "success")
            return redirect(url_for("sessions"))

        except (SQLAlchemyError, ValueError) as error:
            flash(f"Could not update session: {error}", "error")

    session = fetch_one(
        "SELECT * FROM conference_session WHERE session_id = :session_id",
        {"session_id": session_id}
    )

    if not session:
        flash("Session not found.", "error")
        return redirect(url_for("sessions"))

    conferences = fetch_all("""
        SELECT conference_id, acronym, city
        FROM conference
        ORDER BY conference_id
    """)

    chairs = fetch_all("""
        SELECT r.reviewer_id, u.given_name, u.surname
        FROM reviewer r
        JOIN app_user u ON r.reviewer_id = u.user_id
        ORDER BY r.reviewer_id
    """)

    return render_template(
        "edit_session.html",
        session=session,
        conferences=conferences,
        chairs=chairs
    )


@app.route("/sessions/<int:session_id>/delete", methods=["POST"])
def delete_session(session_id):
    try:
        with engine.begin() as connection:
            result = connection.execute(
                text("""
                    DELETE FROM conference_session
                    WHERE session_id = :session_id
                """),
                {"session_id": session_id}
            )

            if result.rowcount == 0:
                raise ValueError("Session not found.")

        flash("Session deleted successfully. Assigned papers are now unscheduled.", "success")

    except (SQLAlchemyError, ValueError) as error:
        flash(f"Could not delete session: {error}", "error")

    return redirect(url_for("sessions"))


@app.errorhandler(404)
def page_not_found(error):
    return render_template("base.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
