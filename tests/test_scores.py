"""These tests call the functions directly, so the API does not need to be running."""
import pytest

from problem2_student_scores import scores
from problem2_student_scores.api import get_scores


def test_average_is_correct():
    assert scores.average_score([{"name": "A", "score": 50}, {"name": "B", "score": 75}]) == 62.5


def test_average_of_no_students_gives_a_clear_error():
    with pytest.raises(ValueError, match="No scores"):
        scores.average_score([])


def test_chart_file_is_created(tmp_path):
    path = tmp_path / "chart.png"
    students = get_scores()
    scores.draw_chart(students, scores.average_score(students), str(path))
    assert path.stat().st_size > 0