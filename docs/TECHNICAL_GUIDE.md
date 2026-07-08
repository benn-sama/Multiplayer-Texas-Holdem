# Online Texas Hold'em — Technical Guide

**Team 5 Capstone Project | University of West Florida**

> A technical team member should be able to deploy this application from scratch using only the instructions in this document.

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [Prerequisites](#2-prerequisites)
3. [Repository Setup](#3-repository-setup)
4. [Database Setup (PostgreSQL)](#4-database-setup-postgresql)
5. [Backend Setup and Configuration](#5-backend-setup-and-configuration)
6. [Running the Backend](#6-running-the-backend)
7. [Frontend Setup and Configuration](#7-frontend-setup-and-configuration)
8. [Running the Frontend](#8-running-the-frontend)
9. [Running with Docker (Alternative)](#9-running-with-docker-alternative)
10. [Running Tests](#10-running-tests)
11. [Database Schema and Migrations](#11-database-schema-and-migrations)
12. [Admin Functions](#12-admin-functions)
13. [Production Deployment Considerations](#13-production-deployment-considerations)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. Architecture Overview

| Layer | Technology | Version |
|---|---|---|
| Frontend | JavaFX desktop application | Java 11, JavaFX 13, Maven |
| Backend API | FastAPI (Python) | FastAPI 0.128, Uvicorn 0.41 |
| Real-time | python-socketio (Socket.IO) | 5.16 |
| Database | PostgreSQL | 16 |
| ORM / Migrations | SQLAlchemy 2, Alembic | — |
| Auth | JWT via python-jose, bcrypt via passlib | — |

The frontend communicates with the backend over two channels:
- **HTTP/REST** on port `8000` — login, sign-up, user lookup, friends
- **Socket.IO** on port `8000` (same server, `/socket.io` path) — matchmaking, game state, chat, presence

---

## 2. Prerequisites

Install the following before proceeding.

### Backend

| Requirement | Minimum version | How to verify |
|---|---|---|
| Python | 3.10+ | `python3 --version` |
| PostgreSQL | 14+ | `psql --version` |

### Frontend

| Requirement | Minimum version | How to verify |
|---|---|---|
| Java JDK | 11 | `java -version` |
| Maven | 3.6+ | `mvn -version` |

> **Note:** The frontend's `pom.xml` targets Java 11. Using a higher JDK is fine; using a lower JDK will fail to compile.

---

## 3. Repository Setup

Clone the repository and enter the project root:

```bash
git clone <repository-url>
cd capstone-project-team-5-texas-holdem
```

---

## 4. Database Setup (PostgreSQL)

### 4a. Install PostgreSQL (Ubuntu / WSL)

```bash
sudo apt update
sudo apt install -y postgresql postgresql-contrib
sudo service postgresql start
```

Verify the service is running:

```bash
sudo service postgresql status
```

![PostgreSQL running status](../screenshots/technical/db_running.png)

### 4b. Create a Database User

Enter the PostgreSQL shell as the system postgres user:

```bash
sudo -u postgres psql
```

**Option A — Set a password on the default `postgres` user (easiest):**

```sql
ALTER USER postgres PASSWORD 'your_password_here';
```

**Option B — Create a dedicated user (recommended for shared environments):**

```sql
CREATE USER pokeruser WITH PASSWORD 'your_password_here';
ALTER USER pokeruser CREATEDB;
\q
```

Then re-enter the shell as your new user:

```bash
psql -U pokeruser -d postgres
```

### 4c. Create the Database

Inside the PostgreSQL shell:

```sql
CREATE DATABASE poker;
\q
```

Or from the system shell:

```bash
createdb -U pokeruser poker
```

### 4d. Verify the Connection

Connect to the new database and run `\conninfo`:

```bash
psql -U pokeruser -d poker
```

```
\conninfo
```

The output will look like:

```
You are connected to database "poker" as user "pokeruser" via socket in "/var/run/postgresql" at port "5432".
```

Record the **user**, **password**, **host** (`localhost`), **port** (`5432`), and **database name** (`poker`) — you will need them in the next step.

![Database connection info](../screenshots/technical/conninfo.png)

---

## 5. Backend Setup and Configuration

### 5a. Create the Python Virtual Environment

Make sure you have pip and venv installed.

From the project root:

```bash
python3 -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 5b. Create the `.env` File

Create a file named `.env` inside the `backend/src/` directory:

```
backend/src/.env
```

Its contents must include:

```
DATABASE_URL=postgresql://pokeruser:your_password_here@localhost:5432/poker
SECRET_KEY=replace_this_with_a_long_random_string
```

**DATABASE_URL format:**

```
postgresql://<user>:<password>@<host>:<port>/<database>
```

**Generating a SECRET_KEY:**

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

> **IMPORTANT:** Never commit the `.env` file to version control. It is already listed in `.gitignore`.

![.env file configuration](../screenshots/technical/env.png)

### 5c. Run Database Migrations

From the `backend/` directory (with the virtual environment active):

```bash
cd backend
alembic upgrade head
cd ..
```

This creates all tables in the `poker` database. Running this command a second time is safe — Alembic only applies new migrations.

![Database migrations applied](../screenshots/technical/db_migration.png)

---

## 6. Running the Backend

With the virtual environment active, navigate to `backend/src/` and start the server:

```bash
cd backend/src
python3 main.py
```

You should see output from Uvicorn indicating the server is running:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

The backend serves both the REST API and the Socket.IO endpoint on port **8000**. Leave this terminal running.

You can verify the API is up by opening `http://127.0.0.1:8000/docs` in a browser, which shows the auto-generated FastAPI documentation.

![FastAPI docs page](../screenshots/technical/fastapi_docs.png)

Alternatively, use the convenience script from the project root:

```bash
bash scripts/run-backend.sh
```

---

## 7. Frontend Setup and Configuration

The frontend is a Maven project. Maven downloads all dependencies (JavaFX, Jackson, Socket.IO client) automatically on first run — no manual installation is needed beyond Java 11 and Maven.

### Backend URL

The frontend hardcodes the backend address as `http://127.0.0.1:8000`. If you are running the backend on a different machine or port, search for `127.0.0.1:8000` in the frontend source files and update all occurrences before building.

Key files that reference the backend URL:

- `frontend/src/main/java/edu/uwf/capstone/poker/client/pages/LoginScreen.java`
- `frontend/src/main/java/edu/uwf/capstone/poker/client/pages/HomeScreen.java`
- `frontend/src/main/java/edu/uwf/capstone/poker/client/pages/FriendsScreen.java`
- `frontend/src/main/java/edu/uwf/capstone/poker/client/utils/SocketService.java`

---

## 8. Running the Frontend

Open a **new terminal** (keep the backend terminal running). Navigate to the `frontend/` directory:

```bash
cd frontend
mvn clean javafx:run
```

Maven will compile the project and launch the JavaFX application window.

![Maven build and frontend launch](../screenshots/technical/frontend_maven.png)

Alternatively, use the convenience script from the project root:

```bash
bash scripts/run-frontend.sh
```

> **Note:** The first run takes longer because Maven downloads all dependencies. Subsequent runs are much faster.

---

## 9. Running with Docker (Alternative)

A `docker-compose.yml` is provided that runs PostgreSQL and the backend together. This is useful for quickly spinning up the backend without manually installing PostgreSQL.

### Prerequisites

- Docker Desktop (or Docker Engine + Docker Compose plugin) installed and running.

### Start the Stack

From the project root:

```bash
docker-compose up --build
```

This starts:

| Container | Port | Description |
|---|---|---|
| `poker-postgres` | 5432 | PostgreSQL 16 with user/db `poker` |
| `poker-backend` | 8000 | FastAPI + Uvicorn backend |

The database URL used inside Docker is:

```
postgresql+psycopg2://poker:poker@postgres:5432/poker
```

The `SECRET_KEY` defaults to `dev-secret-key-change-in-production`. To override it in production, set it as an environment variable before running:

```bash
export SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
docker-compose up --build
```

![Docker compose up](../screenshots/technical/docker_compose.png)

The frontend is **not** containerized. Run it with Maven as described in Section 8 — it will connect to the Dockerized backend on `127.0.0.1:8000` automatically.

### Stop the Stack

```bash
docker-compose down
```

To also delete all stored database data:

```bash
docker-compose down -v
```

---

## 10. Running Tests

### Backend Tests

With the virtual environment active, from the project root:

```bash
pytest
```

This runs all backend unit and integration tests. A coverage report can be generated with:

```bash
pytest --cov=backend/src
```

Alternatively, use the convenience script (runs tests inside Docker so no local PostgreSQL is required):

```bash
bash scripts/run-tests-docker.sh
```

![pytest output with all tests passing](../screenshots/technical/tests.png)

### Frontend Tests

From the `frontend/` directory:

```bash
mvn test
```

---

## 11. Database Schema and Migrations

The schema is managed with **Alembic**. Migration scripts live in `backend/alembic/versions/`.

### Apply all pending migrations

```bash
cd backend
alembic upgrade head
```

### Roll back one migration

```bash
cd backend
alembic downgrade -1
```

### Show current migration state

```bash
cd backend
alembic current
```

### Create a new migration (after changing a SQLAlchemy model)

```bash
cd backend
alembic revision --autogenerate -m "describe_your_change_here"
alembic upgrade head
```

### Core Tables

| Table | Purpose |
|---|---|
| `users` | Account credentials and profile data |
| `friends` | Friend relationships and request status |
| `messages` | Direct messages between friends |
| `game` | Active game sessions |
| `game_table` | Table configuration |
| `player` | Players in a game (chips, status, role) |
| `player_actions` | Record of every action taken in a hand |
| `betting_rounds` | Betting round state per hand |
| `main_pot` / `side_pot` | Pot tracking |
| `game_metadata` / `game_table_metadata` / `betting_rounds_metadata` | Hand-level metadata |

---

## 12. Admin Functions

There is no GUI admin panel. Administrative operations are performed directly via the database or the FastAPI interactive docs.

### Accessing the Interactive API Docs

With the backend running, open:

```
http://127.0.0.1:8000/docs
```

All REST endpoints are listed here. You can execute requests directly from the browser (click an endpoint → "Try it out" → fill in parameters → "Execute").

![FastAPI endpoint expanded](../screenshots/technical/admin_panel.png)

### Common Admin Operations

**Create a user manually (via API):**

```
POST /create-user/register
Body: { "username": "adminuser", "password": "securepass" }
```

**Look up a user by ID:**

```
GET /users/{user_id}
```

**Look up a user by name:**

```
GET /users/search?name=<username>
```

**Seed the database with test data:**

A seed script is provided at `backend/src/seed.py`. Run it with the virtual environment active:

```bash
cd backend/src
python3 seed.py
```

**Direct database access (psql):**

```bash
psql -U pokeruser -d poker
```

Useful queries:

```sql
-- List all users
SELECT id, username FROM users;

-- See all active friendships
SELECT * FROM friends WHERE status = 'accepted';

-- View recent messages
SELECT * FROM messages ORDER BY sent_at DESC LIMIT 20;
```

---

## 13. Troubleshooting

### "Could not connect to server" on the Login screen

The backend is not running or is unreachable on port 8000. Verify:

```bash
# Is the backend process running?
ps aux | grep "python3 main.py"

# Is port 8000 open?
curl http://127.0.0.1:8000/docs
```

Start the backend if it is not running (see Section 6).

### `alembic upgrade head` fails with a connection error

The DATABASE_URL in `.env` is wrong or PostgreSQL is not running. Verify:

```bash
sudo service postgresql status
psql -U pokeruser -d poker -c "SELECT 1;"
```

### Maven build fails with "package org.openjfx does not exist" or similar

Maven is downloading JavaFX modules on first run. Check your internet connection and try again. If you are behind a corporate proxy, configure Maven's `settings.xml` with your proxy details.

### Frontend launches but immediately shows "Could not connect to server"

The backend URL may be wrong (if you changed it from the default). It may also indicate the backend is not running. Verify port 8000 is accessible from the machine running the frontend.

### Socket.IO events are not firing (no matchmaking, no game state)

Socket.IO falls back to HTTP polling if WebSockets are unavailable. Confirm:

1. No firewall is blocking port 8000.
2. If using a reverse proxy, WebSocket upgrade headers are configured (see Section 13).

### PostgreSQL "role does not exist" error

The user you specified in DATABASE_URL was not created. Follow Section 4b to create the user, then re-run `alembic upgrade head`.

### "Address already in use" when starting the backend

Something else is using port 8000. Find and stop it:

```bash
lsof -i :8000
kill -9 <PID>
```

Or change the port in `backend/src/main.py` and update all frontend source files that reference `127.0.0.1:8000`.
