"""A small local API that serves sample student test scores.

Run:  python -m uvicorn problem2_student_scores.api:app --port 8000
"""
from fastapi import FastAPI

app = FastAPI(title="Student Scores API")

# Made-up sample data
SCORES = [
    {"name": "Aarav", "score": 78},
    {"name": "Diya", "score": 92},
    {"name": "Kabir", "score": 65},
    {"name": "Meera", "score": 88},
    {"name": "Rohan", "score": 54},
    {"name": "Sara", "score": 95},
    {"name": "Vivaan", "score": 71},
    {"name": "Zoya", "score": 83},
]


@app.get("/scores")
def get_scores() -> list[dict]:
    return SCORES