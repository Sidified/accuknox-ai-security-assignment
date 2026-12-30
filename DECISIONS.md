# Assumptions and decisions

- A1: No books API was given, so I use the public Open Library API.
- A2: No student scores API was given, so I serve sample scores from a small local FastAPI app and fetch them over HTTP.
- A3: In the CSV import, email is treated as the unique identifier for a user.
- A4: "Publication year" means the year the book was first published (Open Library's `first_publish_year`).
- A5: Books with no author are stored as "Unknown" and a missing year is stored as NULL. Records with no title or key are skipped.
- A6: Open Library's `key` identifies a book, so running the script again updates books instead of duplicating them.
- A7: The student names and scores are made-up sample data, and each score is out of 100.
- A8: The chart image is committed to the repo so reviewers can see the result without running the code.
- A9: Emails are saved in lowercase, so NEHA@example.com and neha@example.com count as the same user.
- A10: If an email appears twice, the first user is kept and later rows are skipped.
- A11: Rows with a missing name or an invalid email are skipped and reported with their line number. The email check only looks at the basic shape, not whether the address exists.
