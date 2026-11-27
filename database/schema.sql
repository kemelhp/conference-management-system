CREATE TABLE app_user (
    user_id SERIAL PRIMARY KEY,
    given_name VARCHAR(100) NOT NULL,
    surname VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    affiliation VARCHAR(255) NOT NULL,
    country VARCHAR(100) NOT NULL,
    phone_number VARCHAR(30)
);

CREATE TABLE author (
    author_id INTEGER PRIMARY KEY
        REFERENCES app_user(user_id) ON DELETE CASCADE,
    orcid VARCHAR(30) UNIQUE
);

CREATE TABLE author_research_area (
    author_id INTEGER NOT NULL
        REFERENCES author(author_id) ON DELETE CASCADE,
    area_label VARCHAR(150) NOT NULL,
    PRIMARY KEY (author_id, area_label)
);

CREATE TABLE reviewer (
    reviewer_id INTEGER PRIMARY KEY
        REFERENCES app_user(user_id) ON DELETE CASCADE,
    years_experience INTEGER NOT NULL
        CHECK (years_experience >= 0)
);

CREATE TABLE reviewer_expertise (
    reviewer_id INTEGER NOT NULL
        REFERENCES reviewer(reviewer_id) ON DELETE CASCADE,
    area_label VARCHAR(150) NOT NULL,
    PRIMARY KEY (reviewer_id, area_label)
);

CREATE TABLE conference (
    conference_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    acronym VARCHAR(30) NOT NULL,
    description TEXT,
    city VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    submission_deadline DATE NOT NULL,
    review_deadline DATE NOT NULL,
    CHECK (end_date >= start_date)
);

CREATE TABLE conference_host (
    conference_id INTEGER NOT NULL
        REFERENCES conference(conference_id) ON DELETE CASCADE,
    host_name VARCHAR(255) NOT NULL,
    PRIMARY KEY (conference_id, host_name)
);

CREATE TABLE conference_reviewer (
    conference_id INTEGER NOT NULL
        REFERENCES conference(conference_id) ON DELETE CASCADE,
    reviewer_id INTEGER NOT NULL
        REFERENCES reviewer(reviewer_id) ON DELETE CASCADE,
    PRIMARY KEY (conference_id, reviewer_id)
);

CREATE TABLE track (
    track_id SERIAL PRIMARY KEY,
    conference_id INTEGER NOT NULL
        REFERENCES conference(conference_id) ON DELETE CASCADE,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    research_area VARCHAR(150) NOT NULL,
    coordinator_id INTEGER NOT NULL
        REFERENCES reviewer(reviewer_id) ON DELETE RESTRICT
);

CREATE TABLE conference_session (
    session_id SERIAL PRIMARY KEY,
    conference_id INTEGER NOT NULL
        REFERENCES conference(conference_id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    session_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    room_label VARCHAR(100) NOT NULL,
    chair_id INTEGER NOT NULL
        REFERENCES reviewer(reviewer_id) ON DELETE RESTRICT,
    CHECK (end_time > start_time)
);

CREATE TABLE paper (
    paper_id SERIAL PRIMARY KEY,
    track_id INTEGER NOT NULL
        REFERENCES track(track_id) ON DELETE RESTRICT,
    title VARCHAR(255) NOT NULL,
    abstract TEXT NOT NULL,
    submission_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN (
            'submitted',
            'under review',
            'accepted',
            'rejected',
            'withdrawn'
        )),
    session_id INTEGER
        REFERENCES conference_session(session_id) ON DELETE SET NULL
);

CREATE TABLE paper_keyword (
    paper_id INTEGER NOT NULL
        REFERENCES paper(paper_id) ON DELETE CASCADE,
    keyword VARCHAR(100) NOT NULL,
    PRIMARY KEY (paper_id, keyword)
);

CREATE TABLE paper_author (
    paper_id INTEGER NOT NULL
        REFERENCES paper(paper_id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL
        REFERENCES author(author_id) ON DELETE RESTRICT,
    author_position INTEGER NOT NULL
        CHECK (author_position > 0),
    is_corresponding BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (paper_id, author_id),
    UNIQUE (paper_id, author_position)
);

CREATE TABLE paper_version (
    paper_id INTEGER NOT NULL
        REFERENCES paper(paper_id) ON DELETE CASCADE,
    version_no INTEGER NOT NULL
        CHECK (version_no > 0),
    file_location VARCHAR(500) NOT NULL,
    uploaded_at TIMESTAMP NOT NULL,
    change_note TEXT,
    PRIMARY KEY (paper_id, version_no)
);

CREATE TABLE review (
    review_id SERIAL PRIMARY KEY,
    paper_id INTEGER NOT NULL
        REFERENCES paper(paper_id) ON DELETE CASCADE,
    reviewer_id INTEGER NOT NULL
        REFERENCES reviewer(reviewer_id) ON DELETE RESTRICT,
    overall_score INTEGER NOT NULL
        CHECK (overall_score BETWEEN 1 AND 5),
    recommendation VARCHAR(10) NOT NULL
        CHECK (recommendation IN ('accept', 'reject')),
    comments_for_authors TEXT NOT NULL,
    confidential_comments TEXT,
    review_submission_date TIMESTAMP NOT NULL,
    UNIQUE (paper_id, reviewer_id)
);