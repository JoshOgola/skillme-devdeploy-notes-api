
# DevDeploy – Notes API

A Dockerized REST API built with Python, Flask and PostgreSQL as part of the SkillMe DevOps Internship.

The project demonstrates an end-to-end application delivery workflow, including application development, database integration, Docker containerization, automated testing, continuous integration, cloud deployment, health checks and production request logging.

**Live application:** https://skillme-devdeploy-notes-api.onrender.com/

**GitHub repository:** https://github.com/JoshOgola/skillme-devdeploy-notes-api

## Project Overview

DevDeploy is a lightweight Notes API that allows users to:

- Retrieve a welcome message.
- Create notes.
- Retrieve saved notes from PostgreSQL.
- Check application and database health.

The application has evolved through four development stages:

| Stage | Implementation |
|---|---|
| Week 1 | Flask API, in-memory notes, Dockerfile and Gunicorn |
| Week 2 | PostgreSQL integration, Docker Compose, environment variables and persistent storage |
| Week 3 | Automated testing, Ruff linting, GitHub Actions CI and Docker image build |
| Week 4 | Neon-hosted PostgreSQL, Render deployment, database-aware health checks, automated deployment and structured request logging |

## Features

- Flask REST API.
- Create and retrieve notes.
- PostgreSQL database integration using Psycopg 3.
- Database initialization and connection retry mechanism.
- Environment-based database configuration.
- Docker multi-stage application build.
- Docker Compose local development environment.
- PostgreSQL health checks and persistent named volumes locally.
- Automated code linting with Ruff.
- Automated application testing with pytest.
- GitHub Actions continuous integration.
- Automated Docker image build validation.
- GitHub Actions deployment trigger for Render.
- Neon-hosted PostgreSQL in production.
- Database-aware application health endpoint.
- Structured HTTP request logging.
- Production deployment through Render.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Application programming language |
| Flask | REST API framework |
| Gunicorn | WSGI application server |
| Psycopg 3 | PostgreSQL database connectivity |
| PostgreSQL 17 | Relational database |
| Neon | Hosted PostgreSQL |
| Docker | Application containerization |
| Docker Compose | Local multi-container orchestration |
| Git | Version control |
| GitHub | Source code hosting |
| GitHub Actions | CI/CD automation |
| Ruff | Python linting |
| pytest | Automated testing |
| Render | Cloud application hosting |

## Application Architecture

### Local Development

The local environment uses Docker Compose to run the Flask application and PostgreSQL database.

```text
Client
  |
  | HTTP requests
  v
Flask Notes API
  |
  | Psycopg / DATABASE_URL
  v
PostgreSQL Database
  |
  v
postgres_data named volume
```

The application is exposed on `localhost:8001`, while PostgreSQL data is stored in a Docker named volume.

### Production Environment

The production application is hosted on Render and connects to a PostgreSQL database hosted by Neon.

```text
                 GitHub Repository
                        |
                        | Push to main
                        v
                 GitHub Actions
                        |
                        v
              Quality and Test Job
                 /     |      \
                /      |       \
             Ruff    pytest   Docker Build
                \      |       /
                 \     |      /
                  All checks pass
                        |
                        v
               Render Deploy Hook
                        |
                        v
                 Render Web Service
                        |
                        | DATABASE_URL
                        v
                  Neon PostgreSQL
                        |
                        v
                 Live Notes API
```

## Continuous Integration and Deployment

The GitHub Actions workflow is defined in:

`.github/workflows/ci.yml`

### CI Pipeline

The quality-and-test job performs the following steps:

1. Checks out the repository.
2. Sets up Python 3.14.
3. Installs application and development dependencies.
4. Runs Ruff to check code quality.
5. Runs pytest to execute automated tests.
6. Builds the Docker image.

### CD Pipeline

The deploy-to-render job:

1. Waits for the quality-and-test job to succeed.
2. Runs only for pushes to the `main` branch.
3. Calls the Render deployment hook.
4. Triggers a new production deployment.

The Render service's automatic deployment setting is disabled. Deployment is controlled by GitHub Actions.

If linting, testing or Docker image building fails, the deployment job does not proceed.

### Deployment Secret

The Render deployment hook is stored in GitHub repository Actions secrets as:

`RENDER_DEPLOY_HOOK`

The hook is accessed securely through:

`${{ secrets.RENDER_DEPLOY_HOOK }}`

The actual secret is never stored in the repository or committed to source control.

## Production Deployment

### Hosting Configuration

| Component | Configuration |
|---|---|
| Application host | Render |
| Database host | Neon |
| Application runtime | Docker |
| Deployment branch | `main` |
| Health check path | `/health` |
| Database connection variable | `DATABASE_URL` |
| Deployment trigger | GitHub Actions |
| Render automatic deployment | Disabled |

### Live Application

**URL:** https://skillme-devdeploy-notes-api.onrender.com/

The application is publicly accessible.

Render's free service may sleep after periods of inactivity. The first request after inactivity can take approximately 30–60 seconds while the service starts.

### Environment Variables

The production application uses:

`DATABASE_URL`

This variable contains the Neon PostgreSQL connection string and is configured in the Render environment settings.

Never commit database credentials or deployment hooks to GitHub.

## API Endpoints

Base URL:

`https://skillme-devdeploy-notes-api.onrender.com`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the welcome message |
| GET | `/notes` | Retrieves all saved notes |
| POST | `/notes` | Creates a new note |
| GET | `/health` | Checks application and database health |

### 1. Welcome Endpoint

Request:

```http
GET /
```

Returns a welcome message from the API.

### 2. Retrieve Notes

Request:

```http
GET /notes
```

Example response:

```json
[
  {
    "id": 1,
    "content": "Week 4 production deployment test",
    "created_at": "Wed, 23 Dec 2026 00:04:50 GMT"
  }
]
```

### 3. Create a Note

Request:

```http
POST /notes
Content-Type: application/json
```

Example request body:

```json
{
  "content": "Learning automated cloud deployment"
}
```

A successful creation returns HTTP `201 Created`.

The application rejects missing, empty or whitespace-only note content with HTTP `400 Bad Request`.

### 4. Database-Aware Health Check

Request:

```http
GET /health
```

Successful response:

```json
{
  "status": "ok",
  "database": "connected"
}
```

HTTP status: `200 OK`

If the database is unavailable, the endpoint returns:

```json
{
  "status": "error",
  "database": "unavailable"
}
```

HTTP status: `503 Service Unavailable`

The health endpoint executes a database query to verify connectivity rather than checking only whether the Flask application is running.

## Structured Request Logging

The application records HTTP request information using Flask's application logger.

Each request generates a JSON-formatted log entry containing:

- `method` – HTTP request method.
- `path` – Requested endpoint.
- `status` – HTTP response status code.
- `duration_ms` – Request processing duration in milliseconds.

Example production log:

```json
{
  "method": "GET",
  "path": "/health",
  "status": 200,
  "duration_ms": 28.47
}
```

These logs are available through the Render service Logs dashboard.

## Getting Started – Local Development

### Prerequisites

Ensure the following tools are installed:

- Python 3
- pip
- Git
- Docker Desktop or Docker Engine
- Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/JoshOgola/skillme-devdeploy-notes-api.git
```

Navigate into the project directory:

```bash
cd skillme-devdeploy-notes-api
```

### 2. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure your local database credentials:

```dotenv
POSTGRES_DB=devdeploy
POSTGRES_USER=devdeploy_user
POSTGRES_PASSWORD=replace_with_a_secure_password
DATABASE_URL=postgresql://devdeploy_user:replace_with_a_secure_password@db:5432/devdeploy
```

Use the same password in `POSTGRES_PASSWORD` and the `DATABASE_URL` connection string.

These credentials are examples for local development only.

**Security:** Never commit `.env` or production secrets to GitHub. Only `.env.example` should contain placeholder configuration.

### 3. Build and Start the Application

From the project root:

```bash
docker compose up --build -d
```

This builds the application image, creates the Docker network, starts PostgreSQL and starts the Flask application after the database becomes healthy.

### 4. Verify Running Services

```bash
docker compose ps
```

The expected services are:

- `app` – Flask application.
- `db` – PostgreSQL database.

### 5. View Application Logs

```bash
docker compose logs app
```

Follow application logs:

```bash
docker compose logs -f app
```

View database logs:

```bash
docker compose logs db
```

### 6. Access the Local Application

The local application is available at:

`http://localhost:8001`

Test the endpoints:

```bash
curl http://localhost:8001/
curl http://localhost:8001/health
curl http://localhost:8001/notes
```

### 7. Create and Retrieve Notes

Create a note:

```bash
curl -i -X POST http://localhost:8001/notes \
  -H "Content-Type: application/json" \
  -d '{"content":"My first PostgreSQL note"}'
```

Retrieve notes:

```bash
curl -i http://localhost:8001/notes
```

## Automated Testing

Install development dependencies in a Python virtual environment:

```bash
python -m pip install -r requirements-dev.txt
```

Run Ruff:

```bash
ruff check .
```

Run pytest:

```bash
python -m pytest -v
```

The Week 4 test suite includes:

- Health endpoint database connectivity.
- Health endpoint database failure handling.
- Welcome endpoint.
- Note creation validation.
- Valid note creation.

The latest verified local test run completed with **7 tests passed**.

## Database Persistence – Local Environment

PostgreSQL data is stored in a Docker named volume:

`postgres_data`

This separates persistent database storage from the lifecycle of the PostgreSQL container.

To verify persistence:

1. Create one or more notes.
2. Retrieve the notes.
3. Stop and remove the containers:

```bash
docker compose down
```

4. Start the services again:

```bash
docker compose up -d
```

5. Retrieve the notes again:

```bash
curl http://localhost:8001/notes
```

Previously created notes should remain available.

**Important:** Do not use `docker compose down -v` when you want to preserve the local database volume.

In production, PostgreSQL is hosted separately by Neon rather than inside the Render application container.

## Verification and Testing

The following Week 4 activities have been completed and verified:

- Flask application runs using Gunicorn.
- PostgreSQL integration works locally and in production.
- Docker application image builds successfully.
- Docker Compose starts the local application and database.
- Ruff linting passes.
- Automated pytest suite passes with seven tests.
- GitHub Actions quality-and-test job succeeds.
- GitHub Actions deploy-to-render job succeeds.
- Render deployment completes successfully.
- Production `/health` endpoint returns HTTP `200 OK`.
- Production health check confirms database connectivity.
- Production note creation returns HTTP `201 Created`.
- Production note retrieval returns HTTP `200 OK`.
- Structured request logs are visible in Render.
- Production logs record request method, path, status and duration.

## Current Limitations

- The API currently supports creating and retrieving notes.
- Update and delete operations are not implemented.
- The application is a learning project and does not implement authentication or authorization.
- Render's free service may sleep when inactive.
- Production secrets must be configured securely through hosting and repository settings.

## What I Learned

Through Weeks 1–4, I gained practical experience in:

- Developing REST APIs with Flask.
- Managing Python dependencies and virtual environments.
- Using Git and GitHub for version control.
- Building and managing Docker containers.
- Using Gunicorn as a WSGI application server.
- Connecting Python applications to PostgreSQL.
- Managing application configuration through environment variables.
- Orchestrating containers with Docker Compose.
- Implementing database health checks and connection retries.
- Managing persistent database storage.
- Writing automated tests with pytest.
- Applying code quality checks with Ruff.
- Building CI workflows with GitHub Actions.
- Automating cloud deployment after successful CI.
- Deploying Dockerized applications to Render.
- Connecting a production application to Neon PostgreSQL.
- Implementing database-aware health checks.
- Capturing structured application logs.
- Troubleshooting production deployments and application behavior.

## Author

**Joshua Ogola**

SkillMe DevOps Internship Project.

GitHub: https://github.com/JoshOgola

---

*Built as part of the SkillMe DevOps Internship – Weeks 1 to 4.*
