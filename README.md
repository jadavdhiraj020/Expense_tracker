# Expense Tracker REST API

FastAPI-based REST API for tracking expenses with JWT authentication, category management, and expense reporting.

## Tech Stack

- Python 3.10+, FastAPI, Pydantic v2
- SQLAlchemy 2.0 (async) + PostgreSQL
- JWT Authentication (python-jose + passlib/bcrypt)
- Alembic (async migrations)
- pytest + httpx (async tests)

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app entrypoint
│   │   ├── config.py         # Settings via pydantic-settings
│   │   ├── database.py       # Async engine + session
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── schemas.py        # Pydantic schemas
│   │   ├── security.py       # Password hashing + JWT
│   │   ├── dependencies.py   # Reusable FastAPI dependencies
│   │   └── routers/
│   │       ├── auth.py       # Register, Login, Profile
│   │       ├── categories.py # Category CRUD
│   │       └── expenses.py   # Expense CRUD + Report
│   ├── alembic/              # Database migrations
│   ├── tests/                # Pytest test suite
│   ├── Dockerfile
│   ├── requirements.txt
│   └── alembic.ini
├── docker-compose.yml
├── .env
└── .gitignore
```

## Quick Start

### Run with Docker

```bash
docker-compose up --build
```

API available at `http://localhost:8000`

Swagger docs at `http://localhost:8000/docs`

### Run Tests

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

## API Endpoints

### Auth
| Method | Endpoint         | Description          |
|--------|------------------|----------------------|
| POST   | `/auth/register` | Register new user    |
| POST   | `/auth/login`    | Login (returns JWT)  |
| GET    | `/auth/me`       | Get current profile  |

### Categories
| Method | Endpoint               | Description        |
|--------|------------------------|--------------------|
| POST   | `/categories/`         | Create category    |
| GET    | `/categories/`         | List categories    |
| GET    | `/categories/{id}`     | Get category       |
| PUT    | `/categories/{id}`     | Update category    |
| DELETE | `/categories/{id}`     | Delete category    |

### Expenses
| Method | Endpoint              | Description                    |
|--------|-----------------------|--------------------------------|
| POST   | `/expenses/`          | Create expense                 |
| GET    | `/expenses/`          | List expenses                  |
| GET    | `/expenses/report`    | Filtered report with total sum |
| GET    | `/expenses/{id}`      | Get expense                    |
| PUT    | `/expenses/{id}`      | Update expense                 |
| DELETE | `/expenses/{id}`      | Delete expense                 |

### Report Query Parameters

`GET /expenses/report?start_date=2024-01-01&end_date=2024-01-31&category_id=1`

- `start_date` — filter expenses from this date
- `end_date` — filter expenses until this date
- `category_id` — filter by category

Returns filtered expenses list + aggregated `total` sum.

## Database Schema

- **Users** → has many Categories, has many Expenses
- **Categories** → belongs to User, has many Expenses (cascade delete)
- **Expenses** → belongs to User, belongs to Category

Deleting a category cascades to delete its expenses.

## Environment Variables

| Variable                     | Description              |
|------------------------------|--------------------------|
| `DATABASE_URL`               | PostgreSQL connection URL|
| `SECRET_KEY`                 | JWT signing secret       |
| `ALGORITHM`                  | JWT algorithm (HS256)    |
| `ACCESS_TOKEN_EXPIRE_MINUTES`| Token expiry in minutes  |
