# CloudQuiz — Repository Guide

GitHub repository:
https://github.com/ManopovMuhammadali/CloudQuiz

## Project contents

This repository contains:
- FastAPI backend
- PostgreSQL database models
- Interactive quiz frontend
- Automated tests
- Docker Compose deployment
- Nginx load balancer
- Load testing script
- Project and demonstration documentation

## Run locally

Requirements:
- Docker Desktop
- Docker Compose

Clone the repository:

    git clone https://github.com/ManopovMuhammadali/CloudQuiz.git

    cd CloudQuiz

Create your environment file:

    cp .env.example .env

Edit .env and set a strong local database password.

Build and start three application replicas:

    docker compose up --build --scale quiz-api=3 -d

Open:

    http://localhost:8080

Check the system:

    docker compose ps

    curl http://localhost:8080/health

Stop the application:

    docker compose down

## Security

Never upload .env or actual database credentials.
Use .env.example as a template.

## Deployment scope

This repository demonstrates a local Docker Compose
deployment. It does not claim an existing public-cloud
deployment.
