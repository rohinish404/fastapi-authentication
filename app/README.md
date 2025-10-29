# Task Management API - Backend

A scalable REST API built with FastAPI featuring JWT authentication, role-based access control, CSRF protection, rate limiting, and comprehensive security middleware.

## About This Project

This is a production-ready task management backend API that demonstrates enterprise-level FastAPI development practices. It includes user authentication, authorization, task CRUD operations, security features, and is designed with scalability in mind.

## Demo Video

[Add your demo video link here]

## Features

- JWT authentication with access and refresh tokens stored in HTTP-only cookies
- Role-based access control (User and Admin roles)
- CSRF protection middleware
- Rate limiting to prevent abuse
- Security headers (CSP, X-Frame-Options, etc.)
- Input sanitization and validation
- Comprehensive error handling and logging
- API versioning (v1)
- Database migrations with Alembic
- PostgreSQL with SQLAlchemy ORM
- Interactive API documentation (Swagger UI & ReDoc)

## Tech Stack

- **Framework**: FastAPI 0.115+
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **Migrations**: Alembic
- **Package Manager**: uv
- **Python**: 3.12+

## Project Structure

```
app/
├── __init__.py
├── core/
│   ├── config.py              # Application settings
│   ├── security.py            # Auth & security utilities
│   └── logging_config.py      # Logging configuration
├── middleware/
│   ├── csrf.py                # CSRF protection
│   ├── rate_limit.py          # Rate limiting
│   ├── security_headers.py    # Security headers
│   ├── monitoring.py          # Request monitoring
│   └── error_handlers.py      # Global error handling
├── routes/
│   ├── auth.py                # Authentication endpoints
│   └── tasks.py               # Task CRUD endpoints
├── schemas/
│   ├── user.py                # User Pydantic models
│   └── task.py                # Task Pydantic models
├── models.py                  # SQLAlchemy models
├── database.py                # Database configuration
└── deps.py                    # FastAPI dependencies
```

## Prerequisites

- Python 3.12 or higher
- PostgreSQL 13+ (or use Docker Compose)
- Docker & Docker Compose (recommended)
- uv package manager

Install uv:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Setup and Running Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd fastapi-assignment
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Update the following required environment variables:

```env
DATABASE_URL=postgresql://taskuser:taskpassword@localhost:5432/task_management_db

JWT_SECRET_KEY=your-secret-key-change-in-production-must-be-32-chars-minimum
JWT_REFRESH_SECRET_KEY=your-refresh-secret-key-change-in-production-32-chars-min
CSRF_SECRET_KEY=your-csrf-secret-key-change-in-production-32-chars-minimum

ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=30

ENVIRONMENT=development
```

### 3. Start PostgreSQL Database

Using Docker Compose (recommended):

```bash
docker-compose up -d
```

This starts PostgreSQL on port 5432 with the credentials from docker-compose.yml.

### 4. Install Dependencies

```bash
uv sync
```

### 5. Run Database Migrations

```bash
uv run alembic upgrade head
```

### 6. Start the Backend Server

```bash
uv run python main.py
```

The API will be available at `http://localhost:8000`

### 7. Access API Documentation

Once the server is running:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

### 8. Stop the Database (when done)

```bash
docker-compose down
```

## API Endpoints

### Authentication (`/api/v1/auth`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/signup` | Register new user |
| POST | `/signup/admin` | Register admin (dev only) |
| POST | `/login` | Login & get tokens |
| POST | `/logout` | Logout & clear cookies |
| GET | `/me` | Get current user info |
| POST | `/refresh_token` | Refresh access token |
| POST | `/promote-to-admin` | Promote user to admin |

### Tasks (`/api/v1/tasks`)

| Method | Endpoint | Description | Admin Only |
|--------|----------|-------------|------------|
| POST | `/` | Create task | No |
| GET | `/` | Get user's tasks | No |
| GET | `/all` | Get all tasks | Yes |
| GET | `/{task_id}` | Get specific task | No |
| PUT | `/{task_id}` | Update task | No |
| PATCH | `/{task_id}/complete` | Mark as complete | No |
| DELETE | `/{task_id}` | Delete task | No |

## Testing the API

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "SecurePass123!"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=SecurePass123!" \
  -c cookies.txt
```

### 3. Create a Task

```bash
curl -X POST "http://localhost:8000/api/v1/tasks/" \
  -H "Content-Type: application/json" \
  -b cookies.txt \
  -d '{
    "title": "Complete project",
    "description": "Finish the task management API",
    "completed": false
  }'
```

### 4. Get Tasks

```bash
curl -X GET "http://localhost:8000/api/v1/tasks/" \
  -b cookies.txt
```

## Database Migrations

### Create a New Migration

```bash
uv run alembic revision --autogenerate -m "description of changes"
```

### Apply Migrations

```bash
uv run alembic upgrade head
```

### Rollback Last Migration

```bash
uv run alembic downgrade -1
```

### View Migration History

```bash
uv run alembic history
```

## Development

### Code Style

The project follows Python best practices and uses type hints throughout.

### Logging

Logs are written to both console and `app.log` file. Log level can be configured via the `LOG_LEVEL` environment variable.

### Security Features

1. Password hashing with bcrypt
2. JWT tokens in HTTP-only cookies
3. CSRF protection for state-changing operations
4. Rate limiting (60 requests per minute)
5. Input sanitization
6. Security headers (CSP, X-Frame-Options, etc.)
7. SQL injection protection via ORM

## Troubleshooting

### Database Connection Issues

If you see `connection refused` errors:
- Ensure PostgreSQL is running: `docker-compose ps`
- Check DATABASE_URL in .env matches docker-compose.yml

### Migration Issues

If migrations fail:
```bash
uv run alembic downgrade base
uv run alembic upgrade head
```

### Port Already in Use

If port 8000 is busy:
```bash
lsof -ti:8000 | xargs kill -9
```

## License

MIT
