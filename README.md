# CloudQuiz — Scalable Cloud-Based Online Examination Service

**Project type:** Docker / microservices-style cloud application (basic cloud deployment level)  
**Architecture:** Stateless application replicas + Nginx load balancer + PostgreSQL database  
**Main stack:** Python, FastAPI, SQLAlchemy, PostgreSQL, Docker Compose, Nginx

CloudQuiz is a small online examination service. Students answer five cloud-computing questions, receive an automatically calculated result, and see recent results on a leaderboard. The project is designed to demonstrate cloud concepts rather than only form a quiz page: the API can run as multiple independent containers, Nginx distributes requests, and every replica uses one persistent PostgreSQL database.

## 1. Architecture

```text
                         Browser
                            |
                      HTTP :8080
                            |
                    Nginx Load Balancer
                      least connections
                            |
             +--------------+--------------+
             |              |              |
         FastAPI #1     FastAPI #2      FastAPI #3
         (replica)      (replica)       (replica)
             |              |              |
             +--------------+--------------+
                            |
                    PostgreSQL :5432
                       named volume
```

- **Compute:** one or more FastAPI application containers.
- **Network:** a private Docker bridge network; only Nginx publishes a host port.
- **Storage:** PostgreSQL stores quiz attempts. A named Docker volume keeps database files when the database container is replaced.
- **Load balancing:** Nginx distributes incoming requests across the API replicas and dynamically refreshes Docker DNS records.
- **Reliability:** application health checks test both the API and its database connection. Nginx can retry another upstream after an upstream error.
- **Automation:** Docker Compose builds and starts the services from one configuration file.

## 2. Run on your Mac

You need Docker Desktop for Mac. The project uses standard Docker images and is suitable for Apple Silicon.

1. Extract this project folder.
2. Open Terminal and move into the `CloudQuiz_Project` folder.
3. Create your environment file:

   ```bash
   cp .env.example .env
   ```

4. Open `.env` and replace the sample database password with a long alphanumeric-only password (or URL-encode special characters if you know how to edit the database URL safely). Do not commit `.env` to GitHub.
5. Build and start two application replicas:

   ```bash
   docker compose up --build --scale quiz-api=2 -d
   ```

6. Open **http://localhost:8080** in Chrome.
7. Check the API and database:

   ```bash
   curl http://localhost:8080/health
   curl http://localhost:8080/api/status
   docker compose ps
   ```

To see three application replicas:

```bash
docker compose up -d --scale quiz-api=3
```

To stop the system:

```bash
docker compose down
```

To stop the containers but preserve submitted results, do not add `-v`. To erase the database volume and all saved results (destructive):

```bash
docker compose down -v
```

## 3. Demonstrate scaling and load balancing

Start three replicas:

```bash
docker compose up -d --scale quiz-api=3
```

From the project folder, run:

```bash
docker run --rm \
  -v "$PWD:/work:ro" \
  -w /work \
  python:3.12-slim \
  python scripts/load_test.py \
  --url http://host.docker.internal:8080/api/status \
  --requests 60 \
  --workers 12
```

The script sends concurrent requests through Nginx and counts the application container IDs returned by `/api/status`. The exact distribution and response times depend on your Mac and current load; record the values produced by your own run. Do not present sample or expected values as measured results.

You can also refresh the Cloud Runtime panel in the browser. The instance identifier changes as the load balancer sends requests to different replicas.

## 4. Demonstrate failure handling

First, make sure the app works with at least two replicas. Find the running API containers:

```bash
docker compose ps
```

Copy one container name from the `quiz-api` rows, then stop only that container:

```bash
docker stop <one-quiz-api-container-name>
```

Wait a few seconds for Nginx to refresh Docker DNS, then refresh **http://localhost:8080** and run the load test again. Other healthy application replicas should continue serving requests. Restart the stopped container using its name:

```bash
docker start <same-container-name>
```

This demonstrates application-replica failure tolerance after Nginx refreshes Docker DNS. It does **not** claim that the single PostgreSQL instance is highly available; the database remains a single point of failure in this student implementation.

## 5. Demonstrate persistent storage

1. Submit at least one quiz and note the leaderboard result.
2. Recreate the database container without deleting its named volume:

   ```bash
   docker compose up -d --force-recreate db
   ```

3. Refresh the app. The old result should remain because PostgreSQL data is held in `cloudquiz_postgres_data`, not only inside the container.

Do not run `docker compose down -v` before this demonstration, because that deletes the named volume.

## 6. API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Quiz web interface |
| GET | `/api/questions` | Public question list without answers |
| POST | `/api/attempts` | Validate, score, and save a submission |
| GET | `/api/leaderboard` | Return the ten best saved attempts |
| GET | `/api/status` | Return replica ID, request count, DB status, and attempt count |
| GET | `/health` | Health check for the app and database |
| GET | `/docs` | Interactive FastAPI API documentation |

Example submission:

```json
{
  "student_name": "Alex",
  "answers": {
    "q1": "A",
    "q2": "B",
    "q3": "C",
    "q4": "B",
    "q5": "C"
  }
}
```

## 7. Tests

The scoring, answer-hiding, and API persistence logic has seven automated tests. Run them in a Python 3.10+ environment with the requirements installed:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
```

If the Mac's default `python3` is too old, run the tests in a temporary Python 3.12 container instead (after building the app image with Compose):

```bash
docker run --rm -v "$PWD:/work:ro" -w /work -e PYTHONDONTWRITEBYTECODE=1 python:3.12-slim sh -c 'pip install --no-cache-dir -r requirements-dev.txt && python -m pytest -q -p no:cacheprovider'
```

## 8. Deploy to a Linux cloud VM (optional extension)

The same Compose stack can run on an Ubuntu VM from a cloud provider. Install Docker Engine and the Compose plugin, clone this repository, create a secure `.env`, then run the same `docker compose up --build --scale quiz-api=2 -d` command. Allow inbound TCP port `8080` in the VM firewall/security group for the class demonstration. For a public production service, configure HTTPS, backups, access control, stronger secrets, and a managed/high-availability database before exposing it to real users.

This repository does not claim that a public VM has already been provisioned. The local Docker demonstration is the intended baseline; run and verify it on your Mac before the class demo. Complete the optional VM deployment only if you actually provision and test it.

## 9. Known limitations and next improvements

- One PostgreSQL instance is used; it is not a highly available database cluster.
- The demo has no student login, teacher dashboard, exam scheduling, or proctoring.
- The question bank is defined in code rather than managed through a database UI.
- HTTPS and production-grade authentication are not configured in the local demo.
- Next steps could add user authentication, a question-management service, Redis caching, automated CI/CD, metrics dashboards, database backups, and a managed cloud database.

## 10. Suggested individual contribution statement

I designed and implemented the CloudQuiz web application and API, created the database model for persistent quiz attempts, containerized the application, configured Docker Compose networking and health checks, set up Nginx load balancing, and prepared load/failure demonstrations. I also wrote the project documentation and prepared the live demonstration.

## 11. Verification status in this preparation

- Verified locally on Docker Desktop on November 26, 2026; this is a local Docker deployment, not a public-cloud deployment.
- The Compose stack built and ran with three healthy FastAPI replicas, Nginx, and PostgreSQL. The quiz page, `/health`, `/api/status`, `/api/questions`, `/api/attempts`, and `/api/leaderboard` were checked.
- All seven automated tests passed in an isolated Python 3.12 container using SQLite (one upstream Starlette deprecation warning).
- The included load-test script sent 60 requests with 12 workers through Nginx: 60 succeeded, zero errors; the measured distribution was 21, 18, and 21 requests across the three replicas, with 17.2 ms average and 12.3 ms median response time in that run. Results vary with host load.
- After one API replica was stopped and Nginx had time to refresh Docker DNS, 30 of 30 status requests succeeded across the two remaining replicas. The stopped replica was restarted afterward.
- A saved sample quiz result remained in the leaderboard after PostgreSQL's container was recreated without deleting its named volume.
- On this Mac, the shell's default `python3` resolves to Python 3.6 and is not usable for the test/load commands; use a current Python (3.10+) or the temporary Python 3.12 container commands above. The Compose application itself uses Python 3.12 and is running normally.
