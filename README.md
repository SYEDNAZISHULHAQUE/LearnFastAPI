<div align="center">

# 📦 Product Management API

**Manage products, track stock and see what your inventory is worth.**

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2-D71F00?logo=sqlalchemy&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

[Quick start](#-quick-start) · [First requests](#-your-first-requests) · [Endpoints](#-endpoints) · [Settings](#%EF%B8%8F-settings) · [Tests](#-tests)

<img src="docs/images/swagger-overview.png" alt="Swagger page listing the login, product, inventory and status endpoints" width="800">

</div>

## ✨ Features

- **Login with JWT:** product and inventory endpoints need an access token, and passwords are checked against an Argon2 hash.
- **Full product management:** create, read, replace, edit and delete.
- **Safe edits:** `PATCH` changes only the fields you send.
- **Stock control:** add or remove units, and never drop below zero.
- **Search:** find products by text or category, one page at a time.
- **Inventory reports:** stock value per category, and a low-stock list.

## 🚀 Quick start

You need [Python](https://www.python.org/downloads/) 3.10 or newer and Git.

**1. Get the code**

```bash
git clone https://github.com/SYEDNAZISHULHAQUE/LearnFastAPI.git
cd LearnFastAPI
```

**2. Create and activate a virtual environment**

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Install the packages and start the server**

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

**4. Open http://127.0.0.1:8000/docs**

The database file, `product.db`, is created for you the first time the app starts.

## 👋 Your first requests

You can do all of this on the `/docs` page. For each endpoint, click **Try it out**, fill in the form and click **Execute**.

**1. Log in.** Run `POST /login` with the demo account:

```json
{ "username": "admin", "password": "admin123" }
```

**2. Authorize.** Copy the `access_token` from the response, without the quotes. Click **Authorize** at the top of the page, paste it in and confirm.

**3. Add a product.** Run `POST /products`:

```json
{
  "name": "Desk Lamp",
  "description": "Adjustable LED lamp",
  "price": 34.5,
  "quantity": 25,
  "category": "Home Office"
}
```

The response includes the new product's `id`.

**4. Change its price.** Run `PATCH /products/{product_id}` with that `id`. Everything except the price stays the same:

```json
{ "price": 29.99 }
```

**5. Sell three.** Run `POST /products/{product_id}/stock`:

```json
{ "change": -3 }
```

**6. See what your stock is worth.** Run `GET /inventory/summary`:

```json
{
  "total_products": 1,
  "total_units": 22,
  "total_stock_value": 659.78,
  "categories": [
    { "category": "Home Office", "products": 1, "units": 22, "stock_value": 659.78 }
  ]
}
```

<details>
<summary><b>Prefer the terminal? Log in and list products with curl</b></summary>

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")

curl http://127.0.0.1:8000/products -H "Authorization: Bearer $TOKEN"
```

</details>

## 📚 Endpoints

🔒 means you need to log in first.

| Method | Path | What it does | |
|---|---|---|---|
| `GET` | `/` | Check that the API is running | |
| `POST` | `/login` | Get an access token | |
| `POST` | `/products` | Add a product | 🔒 |
| `GET` | `/products` | List and search products | 🔒 |
| `GET` | `/products/{product_id}` | Show one product | 🔒 |
| `PUT` | `/products/{product_id}` | Replace **every** field | 🔒 |
| `PATCH` | `/products/{product_id}` | Change only the fields you send | 🔒 |
| `DELETE` | `/products/{product_id}` | Delete a product | 🔒 |
| `POST` | `/products/{product_id}/stock` | Add or remove units | 🔒 |
| `GET` | `/inventory/summary` | Units and stock value per category | 🔒 |
| `GET` | `/inventory/low-stock` | Products at or below `threshold` (default 10) | 🔒 |

`GET /products` accepts `search`, `category`, `skip` and `limit` (up to 100). For example: `/products?search=lamp&limit=10`.

<img src="docs/images/swagger-patch.png" alt="The PATCH endpoint in Swagger, with an example that changes only the price" width="800">

### If a request fails

| Code | Meaning | What to do |
|---|---|---|
| `401` | Not logged in, wrong login, or the token expired | Log in again and authorize with the new token |
| `404` | No product has that ID | Check the ID with `GET /products` |
| `409` | Not enough stock | Remove fewer units |
| `422` | A value is missing or invalid | Read `detail` in the response to see which one |

## ⚙️ Settings

The app runs without any setup. To change a setting, copy `.env.example` to `.env`, edit it and restart the server.

| Setting | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | Random at each start | Signs the tokens. Must be at least 32 characters. Set it so that restarts don't log you out |
| `ADMIN_USERNAME` | `admin` | Login name |
| `ADMIN_PASSWORD` | `admin123` | Login password |
| `TOKEN_MINUTES` | `30` | How long a token lasts |
| `DATABASE_URL` | `sqlite:///./product.db` | Where the data is stored |

> [!WARNING]
> The demo login is public. Set your own `SECRET_KEY` and `ADMIN_PASSWORD` before anyone else can reach the app.

## 🗂️ Project structure

```text
├── main.py            Creates the app and connects the routers
├── config.py          Settings from the environment or .env
├── database.py        Database connection and sessions
├── models.py          Database tables
├── schemas.py         Request and response shapes
├── auth.py            Password check and tokens
├── routers/
│   ├── login.py       Login
│   ├── products.py    Products and stock
│   └── inventory.py   Reports
└── tests/             Automated tests
```

## 🧪 Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

The tests use a temporary database, so your own products are never touched.

## 🎓 About this project

I built this while learning FastAPI. It started as a course project, which I extended with partial updates, stock control, search, inventory reports, configurable settings and tests.
