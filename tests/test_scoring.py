from app.questions import QUESTIONS, public_questions, score_answers


def test_public_questions_do_not_reveal_answers():
    public = public_questions()
    assert len(public) == 5
    assert all("answer" not in question for question in public)
    assert all("explanation" not in question for question in public)


def test_all_correct_answers_receive_full_score():
    answers = {question["id"]: question["answer"] for question in QUESTIONS}
    score, review = score_answers(answers)
    assert score == len(QUESTIONS)
    assert all(item["correct"] for item in review)


def test_missing_and_wrong_answers_are_marked_incorrect():
    score, review = score_answers({"q1": "A", "q2": "A"})
    assert score == 1
    assert review[0]["correct"] is True
    assert review[1]["correct"] is False
    assert review[2]["submitted"] is None


def test_answer_review_includes_correct_answer_and_explanation():
    _, review = score_answers({})
    assert review[0]["correct_answer"] == "A"
    assert "Docker" in review[0]["explanation"]
