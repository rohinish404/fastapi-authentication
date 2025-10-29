# Task Management API

A scalable REST API with JWT authentication, role-based access control, and CRUD operations for task management.


https://github.com/user-attachments/assets/9d380e1d-848a-4bfb-bc7d-7417e81d7107




## Features

### Backend (Primary Focus)
- User registration & login APIs with password hashing (bcrypt)
- JWT authentication with access and refresh tokens
- Role-based access control (user vs admin)
- CRUD APIs for tasks entity
- API versioning (v1)
- Comprehensive error handling and validation
- API documentation (Swagger/OpenAPI)
- PostgreSQL database with SQLAlchemy ORM
- Database migrations with Alembic

### Security Features
- Password hashing using bcrypt
- JWT token-based authentication
- Access token and refresh token mechanism
- HTTP-only secure cookies for refresh tokens
- Role-based authorization (user, admin)
- Input validation using Pydantic models

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **Migrations**: Alembic
- **Python**: 3.12+

## Project Structure

```
fastapi-assignment/
 app/
    __init__.py
    database.py          # Database configuration
    models.py            # SQLAlchemy models (User, Task)
    utils.py             # Utility functions (password hashing, JWT)
    deps.py              # Dependencies (auth, role checking)
    routes/
        __init__.py
        schemas.py       # Pydantic schemas
        auth.py          # Authentication routes
        tasks.py         # Task CRUD routes
 alembic/                 # Database migrations
 main.py                  # Application entry point
 pyproject.toml           # Project dependencies
 .env.example             # Environment variables template
 README.md
```

## Installation & Setup

### Prerequisites
- Python 3.12+
- Docker & Docker Compose (recommended) OR PostgreSQL installed locally
- `uv` package manager (or use `pip`)

### Option A: Quick Setup with Docker (Recommended)

#### 1. Clone the repository

```bash
git clone https://github.com/rohinish404/fastapi-authentication.git
cd fastapi-assignment
```

#### 2. Create environment file

```bash
cp .env.example .env
```

The default `.env` already matches the docker-compose configuration:
```env
DATABASE_URL=postgresql://taskuser:taskpassword@localhost:5432/task_management_db
JWT_SECRET_KEY=your-secret-key-here-change-this-in-production
JWT_REFRESH_SECRET_KEY=your-refresh-secret-key-here-change-this-in-production
ALGORITHM=HS256
```

**IMPORTANT**: Change the JWT secret keys before deploying to production!

#### 3. Start PostgreSQL with Docker

```bash
docker-compose up -d
```

This will start a PostgreSQL database with:
- Database: `task_management_db`
- User: `taskuser`
- Password: `taskpassword`
- Port: `5432`

#### 4. Install Python dependencies

```bash
uv sync
```

#### 5. Run database migrations

```bash
uv run alembic upgrade head
```

#### 6. Run the application

```bash
uv run python main.py
```

The API will be available at `http://localhost:8000`

#### 7. Stop the database (when done)

```bash
docker-compose down
```

---

### Option B: Setup without Docker

#### 1. Clone the repository

```bash
git clone <repository-url>
cd fastapi-assignment
```

#### 2. Create PostgreSQL database manually

```bash
createdb task_management_db
```

#### 3. Create environment file

```bash
cp .env.example .env
```

Edit `.env` with your PostgreSQL credentials:
```env
DATABASE_URL=postgresql://your_user:your_password@localhost:5432/task_management_db
JWT_SECRET_KEY=your-secret-key-here-change-this-in-production
JWT_REFRESH_SECRET_KEY=your-refresh-secret-key-here-change-this-in-production
ALGORITHM=HS256
```

#### 4. Install dependencies

```bash
uv sync
```

#### 5. Run database migrations

```bash
uv run alembic upgrade head
```

#### 6. Run the application

```bash
uv run python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication (`/api/v1/auth`)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/signup` | Register a new user | No |
| POST | `/login` | Login and get tokens | No |
| GET | `/me` | Get current user info | Yes |
| POST | `/refresh_token` | Get new access token | No |

### Tasks (`/api/v1/tasks`)

| Method | Endpoint | Description | Auth Required | Admin Only |
|--------|----------|-------------|---------------|------------|
| POST | `/` | Create a new task | Yes | No |
| GET | `/` | Get user's tasks | Yes | No |
| GET | `/all` | Get all tasks (admin) | Yes | Yes |
| GET | `/{task_id}` | Get specific task | Yes | No |
| PUT | `/{task_id}` | Update task | Yes | No |
| PATCH | `/{task_id}/complete` | Mark as completed | Yes | No |
| DELETE | `/{task_id}` | Delete task | Yes | No |

## Usage Examples

### Register a new user

```bash
curl -X POST "http://localhost:8000/api/v1/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "password123"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=password123"
```

### Create a task

```bash
curl -X POST "http://localhost:8000/api/v1/tasks/" \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete assignment",
    "description": "Finish the backend developer assignment",
    "completed": false
  }'
```

### Get all tasks

```bash
curl -X GET "http://localhost:8000/api/v1/tasks/" \
  -H "Authorization: Bearer <access_token>"
```

## Database Schema

### Users Table
- `_id` (Primary Key)
- `username` (Unique, Indexed)
- `email` (Unique, Indexed)
- `hashed_password`
- `role` (Enum: user, admin)
- `created_at`
- `updated_at`

### Tasks Table
- `_id` (Primary Key)
- `title`
- `description`
- `completed` (Boolean)
- `user_id` (Foreign Key to Users)
- `created_at`
- `updated_at`

## Role-Based Access Control

- **User Role**: Can create, read, update, and delete their own tasks
- **Admin Role**: Can access and manage all tasks from all users

## Database Migrations

### Create a new migration

```bash
uv run alembic revision --autogenerate -m "description"
```

### Apply migrations

```bash
uv run alembic upgrade head
```

### Rollback migration

```bash
uv run alembic downgrade -1
```

## Scalability Considerations

### Current Implementation
1. **Modular Architecture**: Clean separation of concerns with routers, models, and dependencies
2. **Database Indexing**: Indexed fields (username, email) for faster queries
3. **Token-based Authentication**: Stateless JWT tokens for horizontal scaling
4. **API Versioning**: Support for backward compatibility

### Future Enhancements
1. **Caching**: Redis for session management and frequently accessed data
2. **Database**:
   - Read replicas for improved read performance
   - Connection pooling optimization
   - Database sharding for large-scale data
3. **Microservices**: Split into auth service, task service, notification service
4. **Load Balancing**: Deploy behind Nginx or AWS ALB
5. **Containerization**: Docker for consistent deployment
6. **Monitoring**: Prometheus + Grafana for metrics
7. **Logging**: Centralized logging with ELK stack
8. **API Rate Limiting**: Prevent abuse and ensure fair usage
9. **Async Workers**: Celery for background tasks
10. **CDN**: For static assets in frontend

## Development

### Running Tests
```bash
# TODO: Add tests
uv run pytest
```

### Code Formatting
```bash
# TODO: Add linting and formatting
uv run black .
uv run ruff check .
```
