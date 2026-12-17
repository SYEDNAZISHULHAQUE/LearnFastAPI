from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from auth import authenticate_user, create_token, get_current_user
from database import Base, engine, get_db
from models import Product
from schemas import (
    LoginRequest,
    ProductCreate,
    ProductResponse,
    ProductUpdate,
    StockChange,
)

# Create the database table if it doesn't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ShelfTrack API",
    description="A simple API to manage products and track stock.",
)

# Add this to an endpoint to make it require a login
login_required = [Depends(get_current_user)]


# Finds one product, or returns a 404 error. Several endpoints below use it.
def find_product(product_id: int, db: Session):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# ---------- Home and login ----------

@app.get("/")
def home():
    return {"message": "ShelfTrack API is running"}


@app.post("/login")
def login(user: LoginRequest):
    if not authenticate_user(user.username, user.password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    return {"access_token": create_token(user.username), "token_type": "bearer"}


# ---------- Products ----------

@app.post("/products", response_model=ProductResponse, dependencies=login_required)
def add_product(data: ProductCreate, db: Session = Depends(get_db)):
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


# Use ?search=lamp to list only products with "lamp" in their name
@app.get("/products", response_model=list[ProductResponse], dependencies=login_required)
def list_products(search: str = "", db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.name.icontains(search)).all()


@app.get("/products/{product_id}", response_model=ProductResponse, dependencies=login_required)
def get_product(product_id: int, db: Session = Depends(get_db)):
    return find_product(product_id, db)


# Changes only the fields you send. The others keep their saved values.
@app.patch("/products/{product_id}", response_model=ProductResponse, dependencies=login_required)
def edit_product(product_id: int, data: ProductUpdate, db: Session = Depends(get_db)):
    product = find_product(product_id, db)

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@app.delete("/products/{product_id}", dependencies=login_required)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    product = find_product(product_id, db)
    db.delete(product)
    db.commit()
    return {"message": "Product deleted"}


# ---------- Stock ----------

# Send a positive number to add stock, or a negative number to remove it
@app.post("/products/{product_id}/stock", response_model=ProductResponse, dependencies=login_required)
def change_stock(product_id: int, data: StockChange, db: Session = Depends(get_db)):
    product = find_product(product_id, db)

    if product.quantity + data.change < 0:
        raise HTTPException(status_code=400, detail="Not enough stock")

    product.quantity += data.change
    db.commit()
    db.refresh(product)
    return product


@app.get("/summary", dependencies=login_required)
def stock_summary(db: Session = Depends(get_db)):
    products = db.query(Product).all()
    return {
        "total_products": len(products),
        "total_units": sum(p.quantity for p in products),
        "total_value": round(sum(p.price * p.quantity for p in products), 2),
    }
