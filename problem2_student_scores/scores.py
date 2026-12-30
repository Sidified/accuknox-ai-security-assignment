"""Problem 2: fetch student scores from an API, find the average, draw a bar chart.

Start the API first (see api.py), then run:
    python -m problem2_student_scores.scores
"""
import matplotlib

matplotlib.use("Agg")  # save the chart to a file, no window needed
import matplotlib.pyplot as plt
import requests

API_URL = "http://127.0.0.1:8000/scores"
CHART_PATH = "problem2_student_scores/scores_chart.png"


def fetch_scores(url: str = API_URL) -> list[dict]:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def average_score(students: list[dict]) -> float:
    if not students:
        raise ValueError("No scores to average")
    return sum(s["score"] for s in students) / len(students)


def draw_chart(students: list[dict], average: float, path: str = CHART_PATH) -> None:
    ranked = sorted(students, key=lambda s: s["score"], reverse=True)
    names = [s["name"] for s in ranked]
    scores = [s["score"] for s in ranked]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, scores, color="#2a78d6", width=0.6)
    ax.bar_label(bars, padding=3)
    ax.axhline(average, color="#444444", linestyle="--", linewidth=1.2,
               label=f"Average: {average:.2f}")
    ax.set_title("Student test scores", loc="left", fontweight="bold")
    ax.set_ylabel("Score (out of 100)")
    ax.set_ylim(0, 110)
    ax.set_yticks(range(0, 101, 20))
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    try:
        students = fetch_scores()
    except requests.RequestException as error:
        raise SystemExit(f"Could not fetch scores. Is the API running?\n{error}")

    average = average_score(students)
    draw_chart(students, average)
    print(f"Students: {len(students)}")
    print(f"Average score: {average:.2f}")
    print(f"Chart saved to {CHART_PATH}")


if __name__ == "__main__":
    main()