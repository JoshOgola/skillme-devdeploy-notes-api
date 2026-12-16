# DevDeploy – Notes API

A REST API built with Python, Flask and PostgreSQL as part of the SkillMe DevOps Internship.

This project demonstrates practical DevOps skills through application development, Git version control, Docker containerization, Docker Compose orchestration, database integration, environment configuration and persistent storage.

The project evolved from a simple in-memory Notes API in Week 1 to a Flask application backed by PostgreSQL in Week 2.

## Project Overview

DevDeploy is a lightweight Notes API that allows users to:

- Retrieve a welcome message.
- Create notes.
- Retrieve saved notes from PostgreSQL.
- Check application health.

The application runs in Docker containers managed by Docker Compose. PostgreSQL stores application data in a named Docker volume to ensure persistence across container recreation.

## Project Evolution

| Stage | Implementation |
|---|---|
| Week 1 | Flask API, in-memory notes, Dockerfile and Gunicorn |
| Week 2 | PostgreSQL integration, REST API write operations, Docker Compose, environment variables and persistent storage |

## Features

- Flask REST API.
- Create notes using `POST /notes`.
- Retrieve notes using `GET /notes`.
- PostgreSQL database integration using Psycopg.
- Database table creation during application startup.
- Database connection retry mechanism.
- Environment-based database configuration.
- Docker Compose application and database services.
- PostgreSQL health check.
- Application startup dependent on database health.
- Named volume for persistent database storage.
- Gunicorn application server.
- Container logging and management.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14 | Application programming language |
| Flask | REST API framework |
| Gunicorn | WSGI application server |
| Psycopg 3 | PostgreSQL database connectivity |
| PostgreSQL 17 | Relational database |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| Git | Version control |
| GitHub | Source code hosting |

## Project Structure

```text
skillme-week1-devdeploy/
├── app.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env
├── .env.example
├── .dockerignore
├── .gitignore
└── README.md
```

### File Descriptions

- `app.py` – Flask application, API endpoints, PostgreSQL connection and database initialization.
- `requirements.txt` – Python application dependencies.
- `Dockerfile` – Instructions for building the Flask application image.
- `docker-compose.yml` – Defines the Flask application and PostgreSQL services.
- `.env` – Local database configuration and credentials; excluded from Git.
- `.env.example` – Example environment configuration without actual credentials.
- `.dockerignore` – Files excluded from the Docker build context.
- `.gitignore` – Files and directories excluded from version control.
- `README.md` – Project documentation and setup instructions.

## Application Architecture

The application uses two Docker Compose services:

**1. App service**

Runs the Flask application using Gunicorn.

- Container port: `8000`
- Host port: `8001`
- Connects to PostgreSQL using `DATABASE_URL`.

**2. Database service**

Runs PostgreSQL 17 using the official PostgreSQL Alpine image.

- Database: `devdeploy`
- User: configured through environment variables.
- Persistent storage: `postgres_data` named volume.
- Health check: `pg_isready`.

The application depends on the database service being healthy before startup.

### Architecture Flow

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

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns the welcome message |
| GET | `/notes` | Retrieves all saved notes |
| POST | `/notes` | Creates a new note |
| GET | `/health` | Checks application health |

### 1. Welcome Endpoint

Request:

```http
GET /
```

Example response:

```json
{
  "message": "Welcome to DevDeploy Notes API!",
  "project": "SkillMe Week 2 DevOps Assignment"
}
```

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
    "content": "My first note stored in PostgreSQL using Docker Compose",
    "created_at": "Tue, 15 Dec 2026 13:57:44 GMT"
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
  "content": "Learning Docker Compose and PostgreSQL"
}
```

Example response:

```json
{
  "id": 2,
  "content": "Learning Docker Compose and PostgreSQL",
  "created_at": "Tue, 15 Dec 2026 13:58:29 GMT"
}
```

A successful creation returns HTTP `201 Created`.

The application validates incoming note content and rejects missing or empty content with HTTP `400 Bad Request`.

### 4. Health Endpoint

Request:

```http
GET /health
```

Example response:

```json
{
  "status": "ok"
}
```

## Getting Started

### Prerequisites

Ensure the following tools are installed:

- Python 3
- pip
- Git
- Docker Desktop or Docker Engine
- Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/JoshOgola/skillme-week1-devdeploy.git
```

Navigate into the project directory:

```bash
cd skillme-week1-devdeploy
```

### 2. Configure Environment Variables

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and configure your database credentials:

```dotenv
POSTGRES_DB=devdeploy
POSTGRES_USER=devdeploy_user
POSTGRES_PASSWORD=replace_with_a_secure_password
DATABASE_URL=postgresql://devdeploy_user:replace_with_a_secure_password@db:5432/devdeploy
```

Use the same password in `POSTGRES_PASSWORD` and the `DATABASE_URL` connection string.

**Security:** Never commit `.env` to GitHub. The `.env` file is excluded through `.gitignore`. Only `.env.example` should be committed.

The example credentials are for local development only. Use strong credentials for any deployed environment.

### 3. Build and Start the Application

From the project root, run:

```bash
docker compose up --build -d
```

This command:

1. Builds the Flask application image.
2. Creates the Docker Compose network.
3. Starts the PostgreSQL database.
4. Waits for PostgreSQL to become healthy.
5. Starts the Flask application.

### 4. Verify Running Services

```bash
docker compose ps
```

The expected services are:

- `app` – Flask application.
- `db` – PostgreSQL database.

PostgreSQL should report a healthy status.

### 5. View Application Logs

```bash
docker compose logs app
```

View database logs:

```bash
docker compose logs db
```

Follow application logs in real time:

```bash
docker compose logs -f app
```

### 6. Access the Application

The application is available at:

`http://localhost:8001`

Test the endpoints:

```bash
curl http://localhost:8001/
curl http://localhost:8001/health
curl http://localhost:8001/notes
```

## Testing the Notes API

### Create a Note

```bash
curl -i -X POST http://localhost:8001/notes \
  -H "Content-Type: application/json" \
  -d '{"content":"My first PostgreSQL note"}'
```

### Retrieve All Notes

```bash
curl -i http://localhost:8001/notes
```

### Test Invalid Input

```bash
curl -i -X POST http://localhost:8001/notes \
  -H "Content-Type: application/json" \
  -d '{"content":""}'
```

The application should reject empty note content with HTTP `400 Bad Request`.

## Database Persistence

PostgreSQL data is stored in a Docker named volume:

```yaml
volumes:
  postgres_data:
```

The database service mounts this volume at:

```text
/var/lib/postgresql/data
```

This separates persistent database storage from the lifecycle of the PostgreSQL container.

### Verify Persistence

1. Create one or more notes.
2. Retrieve the notes and confirm they exist.
3. Stop and remove the Compose containers:

```bash
docker compose down
```

4. Start the services again:

```bash
docker compose up -d
```

5. Verify the application and database:

```bash
docker compose ps
```

6. Retrieve the notes again:

```bash
curl http://localhost:8001/notes
```

Previously created notes should still be available.

**Important:** Do not use `docker compose down -v` when you want to preserve database data. The `-v` option removes the named volume.

## Database Initialization and Startup Reliability

The application reads its database connection string from the `DATABASE_URL` environment variable.

During startup, it:

1. Attempts to connect to PostgreSQL.
2. Retries failed operational connections up to 10 times.
3. Waits two seconds between attempts.
4. Creates the `notes` table if it does not already exist.
5. Stops startup with an error if the database remains unavailable.

The database table is created automatically:

```sql
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Docker Compose also uses a PostgreSQL health check:

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
  interval: 5s
  timeout: 5s
  retries: 5
```

The application service uses:

```yaml
depends_on:
  db:
    condition: service_healthy
```

This ensures that the application waits for the database health check before starting.

## Managing the Docker Compose Environment

### Start Services

```bash
docker compose up -d
```

### Rebuild and Start

```bash
docker compose up --build -d
```

### Check Service Status

```bash
docker compose ps
```

### View Logs

```bash
docker compose logs
```

### Stop and Remove Containers

```bash
docker compose down
```

This preserves the named database volume.

### Inspect Docker Volumes

```bash
docker volume ls
```

Inspect the project volume:

```bash
docker volume inspect skillme-week1-devdeploy_postgres_data
```

The actual volume name is generated from the Compose project name and volume definition.

## Verification and Testing

The following tests have been performed during Week 2 development:

- Flask application imported successfully.
- Python syntax validation passed.
- Docker Compose configuration validation passed.
- Flask application image built successfully.
- PostgreSQL container started successfully.
- PostgreSQL health check reported healthy.
- Flask application started successfully using Gunicorn.
- Welcome endpoint returned HTTP `200 OK`.
- Health endpoint returned HTTP `200 OK`.
- Notes retrieval endpoint returned HTTP `200 OK`.
- Note creation endpoint returned HTTP `201 Created`.
- Two notes were successfully inserted into PostgreSQL.
- Both notes were retrieved successfully.
- Docker Compose containers were removed and recreated.
- Both notes remained available after the restart, confirming persistent storage.

## Notes and Limitations

- The application currently supports creating and retrieving notes.
- Update and delete operations are not implemented.
- The health endpoint reports application status; it is not a separate database readiness endpoint.
- The project is intended for local development and learning.
- Production deployment would require additional security, secrets management, monitoring and operational configuration.

## What I Learned

Through Weeks 1 and 2, I gained practical experience in:

- Creating and managing Git repositories.
- Developing REST APIs with Flask.
- Managing Python application dependencies.
- Building Docker images and running containers.
- Using Gunicorn as a WSGI application server.
- Connecting Python applications to PostgreSQL.
- Managing application configuration through environment variables.
- Orchestrating multiple containers with Docker Compose.
- Configuring container health checks and service dependencies.
- Implementing database connection retries.
- Creating database tables automatically.
- Using named Docker volumes for persistent storage.
- Testing application endpoints using curl.
- Verifying database persistence after container recreation.
- Troubleshooting container startup and application issues.

## Author

**Joshua Ogola**

SkillMe DevOps Internship Project.

GitHub: https://github.com/JoshOgola

---

*Built as part of the SkillMe DevOps Internship – Weeks 1 and 2.*
