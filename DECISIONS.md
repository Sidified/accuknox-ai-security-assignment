# Assumptions and decisions

- A1: No books API was given, so I use the public Open Library API.
- A2: No student scores API was given, so I serve sample scores from a small local FastAPI app and fetch them over HTTP.
- A3: In the CSV import, email is treated as the unique identifier for a user.
