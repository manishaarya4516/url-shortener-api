# URL Shortener API

A Bitly-like URL shortener built with FastAPI, PostgreSQL, and SQLAlchemy.

## Tech Stack

- **FastAPI** - web framework
- **PostgreSQL** - database
- **SQLAlchemy** - ORM
- **Alembic** - migrations
- **JWT** - authentication
- **passlib/bcrypt** - password hashing
- **Redis** (optional) - caching

---

## Project Structure

```
url-shortener/
├── app/
│   ├── main.py          # app entry point
│   ├── database.py      # DB session setup
│   ├── config.py        # env-based settings
│   ├── models/          # SQLAlchemy models
│   ├── schemas/         # Pydantic schemas
│   ├── routes/          # API route handlers
│   ├── services/        # business logic
│   ├── core/            # security / JWT
│   └── utils/           # small helpers
├── alembic/             # DB migrations
├── .env.example
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## Local Setup

### 1. Clone and create a virtual environment

```bash
git clone <your-repo-url>
cd url-shortener

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` with your actual values:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/urlshortener
SECRET_KEY=some-random-secret-key
BASE_URL=http://localhost:8000
```

### 4. Create the database

Make sure PostgreSQL is running, then:

```bash
createdb urlshortener
```

### 5. Run migrations (optional but recommended)

```bash
alembic upgrade head
```

> If you skip migrations, tables are created automatically on startup via `Base.metadata.create_all()`.

### 6. Start the server

```bash
uvicorn app.main:app --reload
```

Server runs at: `http://localhost:8000`  
Swagger docs at: `http://localhost:8000/docs`

---

## Docker Setup

```bash
docker-compose up --build
```

This spins up the API, PostgreSQL, and Redis together.

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/auth/register` | No | Register a new user |
| POST | `/auth/login` | No | Login and get JWT |
| POST | `/urls` | Yes | Create a short URL |
| GET | `/urls` | Yes | Get all your URLs |
| DELETE | `/urls/{id}` | Yes | Delete a URL |
| GET | `/{short_code}` | No | Redirect to original URL |
| GET | `/health` | No | Health check |

---

## Sample cURL Examples

### Register

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}'
```

### Login

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret123"}'
```

Save the `access_token` from the response.

### Create a Short URL

```bash
curl -X POST http://localhost:8000/urls \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"original_url": "https://www.google.com"}'
```

### Create with Custom Code

```bash
curl -X POST http://localhost:8000/urls \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{"original_url": "https://www.github.com", "custom_code": "github"}'
```

### Get My URLs

```bash
curl http://localhost:8000/urls \
  -H "Authorization: Bearer <your_token>"
```

### Delete a URL

```bash
curl -X DELETE http://localhost:8000/urls/1 \
  -H "Authorization: Bearer <your_token>"
```

### Redirect (open in browser or curl -L)

```bash
curl -L http://localhost:8000/abc123
```

---

## Notes

- All protected routes require `Authorization: Bearer <token>` header
- Tokens are valid for 24 hours by default (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`)
- Custom short codes must be 3–20 chars, alphanumeric with `-` and `_` allowed
- Click tracking and `last_accessed_at` are updated on every redirect
