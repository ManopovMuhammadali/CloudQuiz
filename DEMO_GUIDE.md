# CloudQuiz — Live Demo and Q&A Preparation

## Your slot

The supplied schedule lists student ID **2025-37299** as a **solo demo on Thursday, December 3, 2026, 9:00–9:10 AM**. Computer setup is expected to take no more than two minutes. The demo guidance says the presentation is 5–10 minutes and may use one or two slides (or no slides); it also lists five minutes per student for Q&A. Confirm with the instructor how the class schedule allocates Q&A relative to the 10-minute slot.

## Verification status to be aware of

Verified locally on Docker Desktop on November 26, 2026. The Compose stack ran with three healthy API replicas, Nginx, and PostgreSQL. All seven automated tests passed against SQLite in a temporary Python 3.12 container (one Starlette deprecation warning). The homepage and `/health`, `/api/status`, `/api/questions`, `/api/attempts`, and `/api/leaderboard` endpoints worked. A sample 5/5 attempt appeared in the leaderboard and remained there after PostgreSQL was recreated without deleting its volume.

The included load-test script completed 60/60 requests through Nginx with 12 workers and zero errors. That run measured 21, 18, and 21 requests across the three replicas, 17.2 ms average response time, and 12.3 ms median. These figures are one local run and can change with Mac load. After stopping one API replica and waiting for Nginx to refresh DNS, 30/30 more requests succeeded across the two remaining replicas; the stopped replica was restarted.

This Mac's default `python3` is Python 3.6 and cannot run the project's current test/load workflow. The commands below use disposable Python 3.12 containers, so install nothing on the Mac. The project has been verified locally only; no public cloud deployment is claimed.

## Before class

- [ ] Run `docker compose up --build --scale quiz-api=3 -d` and verify that the app opens at `http://localhost:8080`.
- [ ] Submit one practice attempt so the database and leaderboard are not empty.
- [ ] Run the load test in a disposable Python 3.12 container and save the output (command below).
- [ ] Test stopping one API container and confirm the other replica(s) still answer requests.
- [ ] Test that results remain after recreating the database container (without deleting the named volume).
- [ ] Keep Docker Desktop running, the project folder open, and the terminal commands ready before entering class.
- [ ] Keep the two-slide deck available, but prioritize the working implementation over slides.

## How the project targets the 30-mark rubric

- **Contribution / effort (5):** describe the individual work listed in the project form and show the extra scaling, failure, and persistence demonstrations.
- **Technical quality (10):** cloud architecture (2); cloud technology implementation (2); scalability and reliability (2); automation and deployment (1.5); network, security, and storage (1); code quality and documentation (1); innovation/problem solving (0.5).
- **Demo and presentation (15):** working system demonstration (4); cloud concepts and architecture (2); failure and scalability demonstration (2); deployment and infrastructure (2); presentation and technical understanding (3); plus the Q&A component described in the instructor's score sheet.

The strongest evidence is the actual working system: a saved quiz attempt, multiple API replica IDs in the load test, one stopped API replica with the service continuing, and a result that survives database-container recreation.

## Suggested 6-minute presentation/demo flow

**0:00–0:40 — Problem and purpose**  
“CloudQuiz is a small online examination service. It demonstrates how a web application can be packaged, deployed, scaled across multiple instances, and connected to persistent cloud-style storage. The focus is the cloud architecture, not only the quiz form.”

**0:40–1:40 — Architecture**  
Show the architecture slide. Explain: browser → Nginx load balancer → multiple stateless FastAPI containers → one PostgreSQL database with a named persistent volume. The app containers do not keep quiz results locally; every replica writes to the same database.

**1:40–2:40 — Functionality**  
Open `http://localhost:8080`, answer a few questions, submit, and show the calculated result and leaderboard. Explain that the backend validates the submission, scores it, and stores it in PostgreSQL.

**2:40–4:10 — Scaling and load balancing**  
Show `docker compose ps` with three API replicas. Run the disposable-container command below. Explain the actual counts printed by the script and point out the different container IDs. Do not promise the same distribution or timings as the preparation run.

**4:10–5:10 — Failure and storage**  
Stop one API replica, wait at least five seconds for DNS refresh, then refresh the site/run the load test. Explain that the remaining replicas continue to serve requests. Mention honestly that PostgreSQL is a single point of failure. If time permits, show that saved attempts remain after recreating the database container without removing its volume.

**5:10–6:00 — Cloud concepts and limitations**  
Summarize compute, networking, storage, horizontal scaling, health checks, deployment automation, and the next improvements (managed database, backups, HTTPS, authentication, monitoring).

## Handy commands

Run these from the `CloudQuiz_Project` folder. For load balancing, `host.docker.internal` lets the temporary Python container reach the Mac's published port:

```bash
# Start three API replicas
docker compose up --build --scale quiz-api=3 -d

# Show services and replicas
docker compose ps

# Load test (uses only the standard library in a temporary Python container)
docker run --rm -v "$PWD:/work:ro" -w /work python:3.12-slim python scripts/load_test.py --url http://host.docker.internal:8080/api/status --requests 60 --workers 12

# Check health and runtime status
curl http://localhost:8080/health
curl http://localhost:8080/api/status

# Recreate PostgreSQL while keeping its named volume
docker compose up -d --force-recreate db
```

For the failure demonstration, copy one `quiz-api` container name from `docker compose ps`, run `docker stop <container-name>`, wait at least five seconds, repeat the health/load check, then run `docker start <container-name>`. Avoid `docker compose down -v` before the persistence demonstration because `-v` deletes the results volume.

To run the seven automated tests before class, start the Compose stack once so the app image is built, then run:

```bash
docker run --rm -v "$PWD:/work:ro" -w /work -e PYTHONDONTWRITEBYTECODE=1 python:3.12-slim sh -c 'pip install --no-cache-dir -r requirements-dev.txt && python -m pytest -q -p no:cacheprovider'
```

## Key technical explanation

- **Why FastAPI?** A Python web framework that provides HTTP API endpoints and input validation. It is lightweight and easy to package into a container.
- **Why Docker?** It packages the app and its dependencies consistently so the same image can run in multiple environments and replicas.
- **Why Nginx?** It is the single public entry point and distributes HTTP requests to application containers.
- **Why stateless replicas?** Any replica can process a request because attempts are saved in the shared database, not local container memory.
- **Why PostgreSQL?** It stores submitted attempts in a structured persistent database.
- **Why a named volume?** The data remains outside the database container's writable layer, so replacing the container does not automatically erase saved results.
- **Which cloud model?** The service is an application delivered over HTTP, so users experience it as SaaS. The infrastructure demonstration itself is Docker-based application deployment on compute/network/storage resources; it is not a full OpenStack implementation.

## Possible questions and prepared answers

**1. What problem does your project solve?**  
It provides a simple online quiz/examination workflow: students answer questions, the system scores the submission, and results are stored for later viewing.

**2. Which cloud concepts does it demonstrate?**  
Containerization, service separation, horizontal scaling, load balancing, private networking, persistent storage, health checks, and automated deployment with Docker Compose.

**3. Explain the architecture.**  
The browser sends requests to Nginx. Nginx distributes them to one of several FastAPI containers. Each API replica uses the same PostgreSQL database. PostgreSQL persists its data in a named Docker volume.

**4. Is this IaaS, PaaS, or SaaS?**  
The quiz service is consumed as a SaaS-style application. The project uses Docker to deploy and operate the application on infrastructure resources; it does not implement an IaaS platform such as OpenStack.

**5. How is scaling demonstrated?**  
I can change the number of API replicas with `docker compose up -d --scale quiz-api=3`. Nginx distributes concurrent requests among the available replicas. The load-test script reports which container handled each request.

**6. What happens if one application container fails?**  
After Docker DNS refreshes, Nginx resolves the remaining API replicas and sends new requests to them. Nginx can retry eligible upstream errors during the transition. The other replicas can keep serving requests because application state is stored in PostgreSQL.

**7. What if PostgreSQL fails?**  
The health endpoint reports the database as unavailable and quiz submissions cannot be saved. The current demo has one database instance, so it is a single point of failure. A production version should use managed or replicated database infrastructure and backups.

**8. How do you verify the system works?**  
I submit quiz answers and verify the saved result in the leaderboard, check `/health` and `/api/status`, run automated unit tests, and issue concurrent requests through Nginx to inspect replica distribution.

**9. What security considerations did you implement?**  
The database is not published to the host, only Nginx exposes a port, request values are validated, database queries use SQLAlchemy parameter binding, and the database password is kept in a local `.env` file excluded from Git. The demo still needs user authentication, HTTPS, and stronger production secret handling.

**10. What is the difference between an image and a container?**  
An image is the packaged template. A container is a running instance created from that image.

**11. Why is this not a microservices architecture?**  
The application API is one service replicated horizontally, with Nginx and PostgreSQL as supporting services. It is a small containerized multi-service deployment, not a collection of independently developed business microservices. The project title and category should be described accurately.

**12. What would you improve next?**  
Add login and role management, teacher-managed questions, exam scheduling, HTTPS, CI/CD, monitoring dashboards, database backups, and a highly available managed database.

## What not to claim

- Do not say you deployed to AWS/OpenStack/a public cloud VM unless you actually did and can show it.
- Do not invent performance numbers. Use the load-test output from your own Mac.
- Do not claim the database is highly available. It is a single PostgreSQL instance in this demo.
- Do not claim the service is production-ready. It is a course demonstration with stated limitations.
