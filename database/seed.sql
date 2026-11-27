INSERT INTO app_user (user_id, given_name, surname, email, affiliation, country, phone_number) VALUES
(1, 'Arman', 'Armanov', 'arman.armanov@example.com', 'Nazarbayev University', 'Kazakhstan', '+77010000001'),
(2, 'Amina', 'Aminova', 'amina.aminova@example.com', 'Nazarbayev University', 'Kazakhstan', '+77010000002'),
(3, 'Dana', 'Sadykova', 'dana.sadykova@example.com', 'KBTU', 'Kazakhstan', '+77010000003'),
(4, 'Timur', 'Bekov', 'timur.bekov@example.com', 'Nazarbayev University', 'Kazakhstan', '+77010000004'),
(5, 'Sara', 'Kim', 'sara.kim@example.com', 'Al-Farabi KazNU', 'Kazakhstan', '+77010000005'),
(6, 'Ali', 'Brown', 'ali.brown@example.com', 'University of Oxford', 'United Kingdom', '+447700900006'),
(7, 'Mira', 'Lee', 'mira.lee@example.com', 'Nazarbayev University', 'Kazakhstan', '+77010000007'),
(8, 'Nurlan', 'Omarov', 'nurlan.omarov@example.com', 'KBTU', 'Kazakhstan', '+77010000008'),
(9, 'Elena', 'Petrova', 'elena.petrova@example.com', 'University of Toronto', 'Canada', '+14165550009'),
(10, 'Omar', 'Hassan', 'omar.hassan@example.com', 'University of Manchester', 'United Kingdom', '+447700900010'),
(11, 'Leila', 'Ahmed', 'leila.ahmed@example.com', 'Al-Farabi KazNU', 'Kazakhstan', '+77010000011'),
(12, 'Pavel', 'Ivanov', 'pavel.ivanov@example.com', 'Charles University', 'Czech Republic', '+420700000012'),
(13, 'Zhan', 'Nurlybek', 'zhan.nurlybek@example.com', 'Nazarbayev University', 'Kazakhstan', '+77010000013'),
(14, 'Julia', 'Martin', 'julia.martin@example.com', 'University of Edinburgh', 'United Kingdom', '+447700900014'),
(15, 'Ilyas', 'Serikov', 'ilyas.serikov@example.com', 'KBTU', 'Kazakhstan', '+77010000015');

INSERT INTO author (author_id, orcid) VALUES
(1, '0000-0001-0001-0001'),
(2, '0000-0001-0001-0002'),
(4, '0000-0001-0001-0004'),
(5, '0000-0001-0001-0005'),
(7, '0000-0001-0001-0007'),
(9, '0000-0001-0001-0009'),
(11, '0000-0001-0001-0011'),
(13, '0000-0001-0001-0013'),
(15, '0000-0001-0001-0015');

INSERT INTO author_research_area (author_id, area_label) VALUES
(1, 'Artificial Intelligence'),
(1, 'Machine Learning'),
(2, 'Database Systems'),
(2, 'Data Science'),
(4, 'Artificial Intelligence'),
(5, 'Natural Language Processing'),
(7, 'Machine Learning'),
(7, 'Computer Vision'),
(9, 'Cybersecurity'),
(11, 'Database Systems'),
(13, 'Software Engineering'),
(15, 'Natural Language Processing');

INSERT INTO reviewer (reviewer_id, years_experience) VALUES
(3, 6),
(4, 4),
(5, 5),
(6, 8),
(8, 3),
(9, 7),
(10, 10),
(12, 2),
(14, 5);

INSERT INTO reviewer_expertise (reviewer_id, area_label) VALUES
(3, 'Databases'),
(3, 'Data Science'),
(4, 'Artificial Intelligence'),
(4, 'Databases'),
(5, 'Natural Language Processing'),
(5, 'Machine Learning'),
(6, 'Databases'),
(6, 'Cybersecurity'),
(8, 'Databases'),
(8, 'Software Engineering'),
(9, 'Artificial Intelligence'),
(9, 'Cybersecurity'),
(10, 'Machine Learning'),
(10, 'Databases'),
(12, 'Computer Vision'),
(14, 'Software Engineering');

INSERT INTO conference (
    conference_id, name, acronym, description, city, country,
    start_date, end_date, submission_deadline, review_deadline
) VALUES
(1, 'International Conference on Artificial Intelligence', 'ICAI',
 'Conference on artificial intelligence and related technologies.',
 'Astana', 'Kazakhstan', '2027-05-10', '2027-05-12', '2027-03-01', '2027-04-15'),
(2, 'International Conference on Computing Research', 'ICCR',
 'Conference covering databases, software engineering, and computing.',
 'Almaty', 'Kazakhstan', '2027-06-15', '2027-06-17', '2027-04-01', '2027-05-20'),
(3, 'International Symposium on Software Systems', 'ISSS',
 'Symposium on modern software systems and technologies.',
 'Prague', 'Czech Republic', '2027-09-01', '2027-09-03', '2027-06-01', '2027-08-01');

INSERT INTO conference_host (conference_id, host_name) VALUES
(1, 'Nazarbayev University'),
(1, 'Astana IT University'),
(2, 'Al-Farabi Kazakh National University'),
(2, 'KBTU'),
(3, 'Charles University');

INSERT INTO conference_reviewer (conference_id, reviewer_id) VALUES
(1, 3),
(1, 4),
(1, 5),
(1, 6),
(1, 8),
(1, 9),
(1, 10),
(2, 4),
(2, 5),
(2, 6),
(2, 8),
(2, 9),
(2, 10),
(2, 12),
(3, 12),
(3, 14);

INSERT INTO track (
    track_id, conference_id, name, description, research_area, coordinator_id
) VALUES
(1, 1, 'Artificial Intelligence', 'Research in AI systems.', 'Artificial Intelligence', 3),
(2, 1, 'Database Systems', 'Research in database technologies.', 'Databases', 4),
(3, 1, 'Computer Vision', 'Research in computer vision.', 'Computer Vision', 5),
(4, 2, 'Natural Language Processing', 'Research in language technologies.', 'Natural Language Processing', 6),
(5, 2, 'Cybersecurity', 'Research in information security.', 'Cybersecurity', 8),
(6, 3, 'Software Engineering', 'Research in software development.', 'Software Engineering', 14);

INSERT INTO conference_session (
    session_id, conference_id, title, session_date,
    start_time, end_time, room_label, chair_id
) VALUES
(1, 1, 'AI Research Presentations', '2027-05-10', '09:00', '11:00', 'Room A101', 3),
(2, 1, 'Database Research Presentations', '2027-05-11', '10:00', '12:00', 'Room B201', 6),
(3, 1, 'Computer Vision Session', '2027-05-12', '14:00', '16:00', 'Room C301', 5),
(4, 2, 'NLP Research Presentations', '2027-06-15', '09:30', '11:30', 'Room D101', 8);

INSERT INTO paper (
    paper_id, track_id, title, abstract, submission_date, status, session_id
) VALUES
(1, 1, 'Deep Learning for Medical Image Analysis',
 'This paper explores machine learning methods for medical image analysis and classification.',
 '2027-02-10', 'accepted', 1),
(2, 2, 'Efficient Query Processing in Distributed Databases',
 'This paper presents optimization techniques for distributed database query processing.',
 '2027-02-12', 'accepted', 2),
(3, 1, 'Machine Learning Approaches to Predictive Analytics',
 'This research investigates machine learning methods for predictive analytics.',
 '2027-02-15', 'under review', NULL),
(4, 2, 'A Scalable Database Management Framework',
 'This paper proposes a scalable framework for modern database management.',
 '2027-02-18', 'rejected', NULL),
(5, 4, 'Transformer Models for Text Classification',
 'This paper studies transformer models for natural language processing and text classification.',
 '2027-03-01', 'submitted', NULL),
(6, 4, 'Multilingual Machine Translation Using Neural Networks',
 'This research presents neural network methods for multilingual machine translation.',
 '2027-03-03', 'accepted', 4),
(7, 1, 'Intelligent Systems for Urban Traffic Prediction',
 'This paper investigates machine learning models for urban traffic prediction.',
 '2027-02-20', 'withdrawn', NULL),
(8, 2, 'A Comparative Study of Database Indexing Methods',
 'This paper compares different indexing strategies for relational databases.',
 '2027-02-22', 'withdrawn', NULL),
(9, 2, 'Improving Transaction Processing Performance',
 'This research evaluates techniques for improving database transaction performance.',
 '2027-03-05', 'accepted', NULL),
(10, 4, 'Sentiment Analysis for Low-Resource Languages',
 'This paper explores machine learning approaches to sentiment analysis.',
 '2027-03-07', 'under review', NULL),
(11, 5, 'A Security Framework for Cloud Applications',
 'This paper presents security mechanisms for cloud-based applications.',
 '2027-03-10', 'submitted', NULL),
(12, 5, 'Detecting Network Intrusions Using Deep Learning',
 'This research applies machine learning to network intrusion detection.',
 '2027-03-12', 'rejected', NULL);

INSERT INTO paper_author (
    paper_id, author_id, author_position, is_corresponding
) VALUES
(1, 4, 1, TRUE),
(1, 7, 2, FALSE),
(2, 5, 1, TRUE),
(2, 11, 2, FALSE),
(3, 7, 1, TRUE),
(3, 13, 2, FALSE),
(4, 9, 1, TRUE),
(4, 13, 2, FALSE),
(5, 11, 1, TRUE),
(5, 15, 2, FALSE),
(6, 4, 1, TRUE),
(6, 15, 2, FALSE),
(7, 1, 1, FALSE),
(7, 2, 2, TRUE),
(8, 1, 1, FALSE),
(8, 2, 2, TRUE),
(8, 13, 3, FALSE),
(9, 5, 1, TRUE),
(9, 7, 2, FALSE),
(10, 9, 1, TRUE),
(10, 11, 2, FALSE),
(11, 13, 1, TRUE),
(11, 15, 2, FALSE),
(12, 7, 1, TRUE),
(12, 11, 2, FALSE);

INSERT INTO paper_keyword (paper_id, keyword) VALUES
(1, 'Deep Learning'),
(1, 'Medical Imaging'),
(1, 'Machine Learning'),
(2, 'Distributed Databases'),
(2, 'Query Optimization'),
(3, 'Machine Learning'),
(3, 'Predictive Analytics'),
(4, 'Database Management'),
(5, 'Transformers'),
(5, 'Text Classification'),
(6, 'Machine Translation'),
(6, 'Neural Networks'),
(7, 'Traffic Prediction'),
(8, 'Database Indexing'),
(9, 'Transaction Processing'),
(10, 'Sentiment Analysis'),
(11, 'Cloud Security'),
(12, 'Network Intrusion Detection');

INSERT INTO paper_version (
    paper_id, version_no, file_location, uploaded_at, change_note
) VALUES
(1, 1, 'papers/1/version1.pdf', '2027-02-10 10:00:00', 'Initial submission'),
(1, 2, 'papers/1/version2.pdf', '2027-02-20 11:00:00', 'Revised methodology'),
(2, 1, 'papers/2/version1.pdf', '2027-02-12 12:00:00', 'Initial submission'),
(2, 2, 'papers/2/version2.pdf', '2027-02-25 13:00:00', 'Updated experiments'),
(3, 1, 'papers/3/version1.pdf', '2027-02-15 09:00:00', 'Initial submission'),
(4, 1, 'papers/4/version1.pdf', '2027-02-18 14:00:00', 'Initial submission'),
(5, 1, 'papers/5/version1.pdf', '2027-03-01 10:00:00', 'Initial submission'),
(6, 1, 'papers/6/version1.pdf', '2027-03-03 11:00:00', 'Initial submission'),
(6, 2, 'papers/6/version2.pdf', '2027-03-15 12:00:00', 'Revised experiments'),
(7, 1, 'papers/7/version1.pdf', '2027-02-20 15:00:00', 'Initial submission'),
(8, 1, 'papers/8/version1.pdf', '2027-02-22 16:00:00', 'Initial submission'),
(9, 1, 'papers/9/version1.pdf', '2027-03-05 10:00:00', 'Initial submission'),
(10, 1, 'papers/10/version1.pdf', '2027-03-07 11:00:00', 'Initial submission'),
(11, 1, 'papers/11/version1.pdf', '2027-03-10 12:00:00', 'Initial submission'),
(12, 1, 'papers/12/version1.pdf', '2027-03-12 13:00:00', 'Initial submission');

INSERT INTO review (
    review_id, paper_id, reviewer_id, overall_score, recommendation,
    comments_for_authors, confidential_comments, review_submission_date
) VALUES
(1, 1, 3, 5, 'accept', 'Strong contribution with clear results.', 'Suitable for acceptance.', '2027-04-01 10:00:00'),
(2, 2, 3, 4, 'accept', 'Good methodology and evaluation.', 'Minor issues only.', '2027-04-02 10:00:00'),
(3, 3, 3, 3, 'reject', 'The evaluation needs improvement.', 'The paper needs substantial revision.', '2027-04-03 10:00:00'),
(4, 7, 3, 3, 'reject', 'The paper was reviewed before withdrawal.', 'The paper was later withdrawn.', '2027-04-04 10:00:00'),
(5, 2, 4, 5, 'accept', 'Excellent database research.', 'Strong acceptance candidate.', '2027-04-05 10:00:00'),
(6, 3, 4, 4, 'accept', 'Interesting approach and useful results.', 'Could be accepted after discussion.', '2027-04-06 10:00:00'),
(7, 4, 4, 2, 'reject', 'The proposed framework lacks sufficient evaluation.', 'Not ready for acceptance.', '2027-04-07 10:00:00'),
(8, 8, 4, 3, 'reject', 'The comparison is incomplete.', 'The paper was later withdrawn.', '2027-04-08 10:00:00'),
(9, 1, 5, 4, 'accept', 'The paper is well structured.', 'Good contribution.', '2027-04-09 10:00:00'),
(10, 3, 5, 3, 'reject', 'More experiments are needed.', 'Borderline paper.', '2027-04-10 10:00:00'),
(11, 5, 5, 4, 'accept', 'Promising results for text classification.', 'Good potential.', '2027-04-11 10:00:00'),
(12, 6, 5, 5, 'accept', 'Excellent multilingual evaluation.', 'Strong paper.', '2027-04-12 10:00:00'),
(13, 1, 6, 5, 'accept', 'Clear contribution and strong experiments.', 'Recommend acceptance.', '2027-04-13 10:00:00'),
(14, 4, 6, 2, 'reject', 'The paper needs more technical detail.', 'Recommend rejection.', '2027-04-14 10:00:00'),
(15, 6, 6, 4, 'accept', 'A useful contribution to machine translation.', 'Recommend acceptance.', '2027-04-15 10:00:00'),
(16, 7, 6, 3, 'reject', 'The results are not sufficiently convincing.', 'The paper was later withdrawn.', '2027-04-16 10:00:00'),
(17, 2, 8, 4, 'accept', 'Good experimental design.', 'Positive recommendation.', '2027-04-17 10:00:00'),
(18, 5, 8, 3, 'reject', 'The comparison with existing models is limited.', 'Needs more work.', '2027-04-18 10:00:00'),
(19, 8, 8, 2, 'reject', 'The paper has several weaknesses.', 'The paper was later withdrawn.', '2027-04-19 10:00:00'),
(20, 9, 8, 5, 'accept', 'Excellent performance analysis.', 'Strong contribution.', '2027-04-20 10:00:00'),
(21, 1, 9, 4, 'accept', 'The work is relevant and clearly presented.', 'Recommend acceptance.', '2027-04-21 10:00:00'),
(22, 2, 9, 3, 'reject', 'The paper needs a clearer comparison.', 'Borderline recommendation.', '2027-04-22 10:00:00'),
(23, 3, 9, 4, 'accept', 'The proposed method is interesting.', 'Positive recommendation.', '2027-04-23 10:00:00'),
(24, 6, 9, 5, 'accept', 'Strong results and clear presentation.', 'Recommend acceptance.', '2027-04-24 10:00:00'),
(25, 4, 10, 2, 'reject', 'The proposed solution is insufficiently evaluated.', 'Recommend rejection.', '2027-04-25 10:00:00'),
(26, 9, 10, 4, 'accept', 'The paper provides useful findings.', 'Recommend acceptance.', '2027-04-26 10:00:00'),
(27, 11, 10, 3, 'reject', 'The security evaluation is incomplete.', 'Needs more experiments.', '2027-04-27 10:00:00');

SELECT setval(pg_get_serial_sequence('app_user', 'user_id'), (SELECT MAX(user_id) FROM app_user));
SELECT setval(pg_get_serial_sequence('conference', 'conference_id'), (SELECT MAX(conference_id) FROM conference));
SELECT setval(pg_get_serial_sequence('track', 'track_id'), (SELECT MAX(track_id) FROM track));
SELECT setval(pg_get_serial_sequence('conference_session', 'session_id'), (SELECT MAX(session_id) FROM conference_session));
SELECT setval(pg_get_serial_sequence('paper', 'paper_id'), (SELECT MAX(paper_id) FROM paper));
SELECT setval(pg_get_serial_sequence('review', 'review_id'), (SELECT MAX(review_id) FROM review));