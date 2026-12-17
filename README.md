# 📦 ShelfTrack

<img src="docs/images/how-it-works.png" alt="A shop using ShelfTrack: a delivery adds 10 lamps, the shelf lists every product, a customer buys 3 lamps, and the summary shows what the stock is worth" width="850">

A simple API to manage products and track stock, built with **FastAPI** and **SQLite**.

You can log in, add products, search and edit them, add or remove stock, and see what it is all worth.

**Think of a small shop.** When a delivery arrives, you add stock. When a customer buys something, you remove it. At any time, you can check what is on the shelf and what it is worth. ShelfTrack does each of these with one API request.

<img src="docs/images/swagger-overview.png" alt="Swagger page listing all the ShelfTrack endpoints" width="750">

## 🚀 Run it

You need Python 3.10 or newer.

**1. Download the project**

```bash
git clone https://github.com/SYEDNAZISHULHAQUE/LearnFastAPI.git
cd LearnFastAPI
```

**2. Create a virtual environment**

Mac or Linux:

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

## 👋 Try it

On the `/docs` page, open an endpoint, click **Try it out**, then **Execute**.

1. **Log in:** run `POST /login` with username `admin` and password `admin123`.
2. **Use your token:** copy the `access_token` without the quotes, click **Authorize** at the top, and paste it in.
3. **Add a product:** run `POST /products`. The form already has an example filled in.
4. **Change its price:** run `PATCH /products/{product_id}` with the `id` you got back and `{"price": 29.99}`.
5. **Sell three:** run `POST /products/{product_id}/stock` with `{"change": -3}`.
6. **See the totals:** run `GET /summary`.

The token lasts 30 minutes. If you get a `401` error, log in again.

## 📚 Endpoints

All of them need a login, except the first two.

| Method | Path | What it does |
|---|---|---|
| `GET` | `/` | Check that the API is running |
| `POST` | `/login` | Get a token |
| `POST` | `/products` | Add a product |
| `GET` | `/products` | List products (add `?search=lamp` to search by name) |
| `GET` | `/products/{product_id}` | Show one product |
| `PATCH` | `/products/{product_id}` | Change only the fields you send |
| `DELETE` | `/products/{product_id}` | Delete a product |
| `POST` | `/products/{product_id}/stock` | Add or remove stock |
| `GET` | `/summary` | Total products, units and value |

## 🗂️ Files

Reading them in this order is the easiest way to follow the code:

| File | What's inside |
|---|---|
| `database.py` | Connects to the SQLite database |
| `models.py` | The products table |
| `schemas.py` | The data each request and response must contain |
| `auth.py` | Login and tokens |
| `main.py` | All the endpoints |

> **Note:** The login and secret key in `auth.py` are for practice only. Change them before putting the app online.

## 🎓 About

I built this while learning FastAPI. It started as a course project, and I added search, single-product lookup, partial edits, stock changes and a stock summary.
