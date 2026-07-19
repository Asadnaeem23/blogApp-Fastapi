# FastAPI Learning Blog App

A hands-on FastAPI learning project built around a blog-style web application. The goal of this project is to learn FastAPI by building real application features step by step instead of only isolated examples.

This app includes user registration, JWT login, password hashing, password reset logic, protected post actions, ownership checks, pagination, Jinja templates, static/media file handling, async SQLAlchemy, SQLite, and Pydantic schemas.

## Concepts Applied

- FastAPI route handling for API and page routes
- Request and response validation with Pydantic
- Async database access with SQLAlchemy
- SQLite database setup
- User registration and login
- Password hashing with `pwdlib`
- JWT access token creation and verification
- Protected routes using dependency injection
- Authorization checks for post ownership
- Password reset flow with one-time hashed tokens
- CRUD operations for blog posts
- Pagination metadata for list responses
- Jinja2 template rendering
- Static files and media files
- Error handling for API and template pages
- Basic frontend form submission with JavaScript `fetch`

## Features

- Register new users
- Login with email and password
- Store JWT access token in the browser
- Create, read, update, and delete blog posts
- Only post owners can update or delete their own posts
- View posts by user
- Paginated post listing
- Password reset request and confirm flow
- HTML pages rendered with Jinja templates
- JSON API endpoints for frontend interaction

## Tech Stack

- Python
- FastAPI
- SQLAlchemy async ORM
- SQLite
- Pydantic
- Jinja2
- JavaScript
- Bootstrap
- JWT authentication

## Project Structure

```text
fastapi-learning/
|-- app/
|   `-- main.py
|-- routers/
|   |-- posts.py
|   `-- users.py
|-- static/
|-- templates/
|-- media/
|-- auth.py
|-- config.py
|-- database.py
|-- email_utils.py
|-- models.py
|-- pagination.py
|-- schema.py
`-- requirements.txt
```

## Setup

Create and activate a virtual environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Seed the database with demo users and 12 posts:

```powershell
.\.venv\Scripts\python.exe scripts\seed_data.py
```

Create a `.env` file:

```env
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
PASSWORD_RESET_TOKEN_EXPIRE_MINUTES=60
APP_BASE_URL=http://localhost:8000
```

Run the app:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open the app:

```text
http://localhost:8000
```

API docs:

```text
http://localhost:8000/docs
```

## Sample Login Users

If you seed the database with the learning data, these users can be used for testing:

| Username | Email | Password |
|---|---|---|
| `aisha_ai` | `aisha.ai@example.com` | `AishaPass123` |
| `bilal_ml` | `bilal.ml@example.com` | `BilalPass123` |
| `sara_dev` | `sara.dev@example.com` | `SaraPass123` |
| `hamza_sports` | `hamza.sports@example.com` | `HamzaPass123` |

## Database Notes

The app uses SQLite through this database URL:

```python
sqlite+aiosqlite:///./blog_app.db
```

Local database files are not committed to GitHub. To show the demo users and 12 posts after cloning the project, run:

```powershell
.\.venv\Scripts\python.exe scripts\seed_data.py
```

This recreates the demo data in `blog_app.db`. Keep files like `*.db`, `.env`, `.venv/`, and `__pycache__/` out of the repository.

## Password Reset Notes

Password reset links use one-time hashed tokens stored in the database. If SMTP settings are not configured, the reset link is printed in the console during local development.

Optional SMTP environment variables:

```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=your-username
SMTP_PASSWORD=your-password
SMTP_FROM_EMAIL=no-reply@example.com
SMTP_USE_TLS=true
```

## Learning Purpose

This project was created to practice FastAPI concepts in a realistic application. It is useful for understanding how backend APIs, authentication, templates, database models, schemas, and frontend requests work together in one project.
