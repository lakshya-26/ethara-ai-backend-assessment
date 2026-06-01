# Inventory & Order Management — Backend API

FastAPI backend for managing products, customers, orders, and inventory with PostgreSQL.

## Tech Stack

- Python 3.12 + FastAPI
- PostgreSQL 16
- SQLAlchemy ORM
- Docker & Docker Compose

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/dashboard/summary` | Dashboard stats & low stock |
| POST/GET/GET/PUT/DELETE | `/products` | Product CRUD |
| POST/GET/GET/DELETE | `/customers` | Customer CRUD |
| POST/GET/GET/DELETE | `/orders` | Order management |

Interactive docs: `http://localhost:8000/docs`

## Business Rules

- Product SKU must be unique
- Customer email must be unique
- Stock quantity cannot be negative
- Orders blocked when inventory is insufficient
- Order creation automatically reduces stock
- Order total calculated by backend
- Deleting an order restores stock

## Local Development

### Option 1: Docker Compose (full stack)

Clone both repos as siblings:

```
parent/
  ethara-ai-backend-assessment/
  ethara-ai-frontend-assessment/
```

From the backend repo:

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000
- Frontend: http://localhost:5173
- PostgreSQL: localhost:5432

### Option 2: Backend only

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Start PostgreSQL locally and update DATABASE_URL
uvicorn app.main:app --reload --port 8000
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | required in production |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173` |
| `LOW_STOCK_THRESHOLD` | Low stock alert threshold | `10` |

## Deploy Backend (Render — free tier)

1. Push this repo to GitHub
2. Go to [render.com](https://render.com) → **New +** → **Web Service**
3. Connect your GitHub repo
4. Settings:
   - **Root Directory**: (leave blank)
   - **Runtime**: Docker
   - **Instance Type**: Free
5. Add environment variables:
   - `DATABASE_URL` — from Render PostgreSQL (see below)
   - `CORS_ORIGINS` — your frontend URL (e.g. `https://your-app.vercel.app`)
   - `LOW_STOCK_THRESHOLD` — `10`
6. Create a **PostgreSQL** database on Render (free tier)
7. Copy the **Internal Database URL** into `DATABASE_URL` on the web service
8. Deploy and note your API URL: `https://your-api.onrender.com`

## Push Docker Image to Docker Hub

```bash
# Login
docker login

# Build
docker build -t YOUR_DOCKERHUB_USERNAME/inventory-backend:latest .

# Push
docker push YOUR_DOCKERHUB_USERNAME/inventory-backend:latest
```

Submit the Docker Hub link: `https://hub.docker.com/r/YOUR_DOCKERHUB_USERNAME/inventory-backend`

## Submission Checklist

- [ ] GitHub repo link
- [ ] Docker Hub backend image link
- [ ] Live backend API URL (Render/Railway/Fly.io)
- [ ] Live frontend URL (Vercel/Netlify — see frontend repo README)
