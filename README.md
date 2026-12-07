# Stockroom

> Project #64 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A small inventory manager: products, stock in/out movements, reorder thresholds and a low-stock view. Every adjustment is logged.

## Features

- Product catalogue with SKU, category, unit price and reorder level
- Stock in / stock out adjustments with a note
- Every adjustment writes an audit movement row
- Stock-out above the available quantity is rejected
- Low-stock list and total inventory value

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/products/` | List Products |
| GET/POST | `/t/products/new` | Create Product |
| GET/POST | `/t/products/<id>/edit` | Edit Product |
| POST | `/t/products/<id>/delete` | Delete Product |
| GET | `/t/movements/` | List Movements |
| GET/POST | `/t/movements/new` | Create Movement |
| GET/POST | `/t/movements/<id>/edit` | Edit Movement |
| POST | `/t/movements/<id>/delete` | Delete Movement |
| GET | `/products` | Stock cards |
| POST | `/products/<id>/adjust` | Stock in/out |
| GET | `/low-stock` | Reorder list |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Stock is stored on the product row, and `/products/<id>/adjust` is the only route that changes it. Each successful change also inserts a movement, so the current quantity and the audit trail always agree.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/inventory-management)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t inventory-management .
docker run -p 8000:8000 -e PORT=8000 inventory-management
```
