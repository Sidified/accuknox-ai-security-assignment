# AccuKnox AI Security Engineer Trainee: Assignment

By Siddharth Choudhary

## Where to find each answer

| Question                                                     | Answer                                                                     |
| ------------------------------------------------------------ | -------------------------------------------------------------------------- |
| **Assignment 1:** Books API to SQLite                        | [`problem1_books_api/`](problem1_books_api)                                |
| **Assignment 1:** Student scores, average and chart          | [`problem2_student_scores/`](problem2_student_scores)                      |
| **Assignment 1:** CSV to SQLite                              | [`problem3_csv_import/`](problem3_csv_import)                              |
| **Assignment 1:** Most complex Python and database code      | [Written answers, section 4](WRITTEN_ANSWERS.md#4-my-most-complex-code)    |
| **Assignment 2:** Self-rating, LLM chatbot, vector databases | [Written answers, sections 1 to 3](WRITTEN_ANSWERS.md)                     |
| **Assignment 3:** Project I am proud of                      | [Written answers, section 5](WRITTEN_ANSWERS.md#5-a-project-i-am-proud-of) |
| Assumptions I made                                           | [`DECISIONS.md`](DECISIONS.md)                                             |

## Setup

Needs Python 3.10 or newer. These commands are for Linux, macOS or WSL.

```bash
git clone https://github.com/Sidified/accuknox-ai-security-assignment.git
cd accuknox-ai-security-assignment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

**Problem 1: books** (needs internet)

```bash
python -m problem1_books_api.books --query "machine learning" --limit 10
```

**Problem 2: student scores** (needs two terminals, both with the virtual environment active)

```bash
# Terminal 1: start the sample API
python -m uvicorn problem2_student_scores.api:app --port 8000

# Terminal 2: fetch the scores and draw the chart
python -m problem2_student_scores.scores
```

![Bar chart of student scores with the average line](problem2_student_scores/scores_chart.png)

**Problem 3: CSV import**

```bash
python -m problem3_csv_import.import_users
```

The sample CSV has bad rows on purpose, to show how they are reported and skipped.

## Tests

```bash
python -m pytest -q
```

There are 12 tests. They need no internet and no running server: the books tests use a fake API reply, and the database tests use an in-memory database.