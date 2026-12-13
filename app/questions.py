"""Small fixed question bank used by the CloudQuiz demonstration."""

QUESTIONS = [
    {
        "id": "q1",
        "question": "What is the main purpose of Docker?",
        "choices": {
            "A": "To package an application and its dependencies into containers",
            "B": "To replace every operating system",
            "C": "To create a physical server",
            "D": "To write SQL queries automatically",
        },
        "answer": "A",
        "explanation": "Docker packages an application and its dependencies into portable containers.",
    },
    {
        "id": "q2",
        "question": "Which cloud service model provides virtual machines, networks, and storage?",
        "choices": {"A": "SaaS", "B": "IaaS", "C": "PaaS", "D": "HTML"},
        "answer": "B",
        "explanation": "Infrastructure as a Service provides configurable computing, networking, and storage resources.",
    },
    {
        "id": "q3",
        "question": "What is a Docker image?",
        "choices": {
            "A": "A running process",
            "B": "A database backup only",
            "C": "A template used to create containers",
            "D": "A load-balancer rule",
        },
        "answer": "C",
        "explanation": "An image is the packaged template from which one or more containers can be created.",
    },
    {
        "id": "q4",
        "question": "What does horizontal scaling mean?",
        "choices": {
            "A": "Giving one server more RAM only",
            "B": "Adding more application instances",
            "C": "Moving a button on the page",
            "D": "Compressing database rows",
        },
        "answer": "B",
        "explanation": "Horizontal scaling adds instances so requests can be handled by more than one application container.",
    },
    {
        "id": "q5",
        "question": "Why does CloudQuiz use a persistent database volume?",
        "choices": {
            "A": "To make the CSS load faster",
            "B": "To give each app replica separate results",
            "C": "To keep submitted results when a database container is recreated",
            "D": "To remove the need for backups",
        },
        "answer": "C",
        "explanation": "The named volume stores PostgreSQL data outside the database container's writable layer.",
    },
]


def public_questions() -> list[dict]:
    """Return questions without exposing correct answers before submission."""
    return [
        {"id": q["id"], "question": q["question"], "choices": q["choices"]}
        for q in QUESTIONS
    ]


def score_answers(answers: dict[str, str]) -> tuple[int, list[dict]]:
    """Score submitted answers and return review details."""
    review = []
    score = 0
    for question in QUESTIONS:
        submitted = answers.get(question["id"], "")
        correct = submitted == question["answer"]
        score += int(correct)
        review.append(
            {
                "id": question["id"],
                "submitted": submitted or None,
                "correct_answer": question["answer"],
                "correct": correct,
                "explanation": question["explanation"],
            }
        )
    return score, review
