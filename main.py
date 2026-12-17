"""Application entry point: python -m uvicorn main:app --reload"""

from fastapi import FastAPI

from database import Base, engine
from routers import inventory, login, products

# Importing the routers registers the models, so the tables can be created now.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Product Management API",
    description="Manage products, track stock and see what your inventory is worth.",
    version="1.0.0",
)

app.include_router(login.router)
app.include_router(products.router)
app.include_router(inventory.router)


@app.get("/", tags=["Status"])
def home():
    """Check that the API is running."""
    return {"message": "Product Management API is running", "docs": "/docs"}
