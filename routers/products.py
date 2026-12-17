"""Create, read, update and delete products, and adjust their stock."""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy import or_, select, update
from sqlalchemy.orm import Session

from auth import get_current_user
from database import get_db
from models import Product
from schemas import ProductCreate, ProductResponse, ProductUpdate, StockChange

router = APIRouter(
    prefix="/products", tags=["Products"], dependencies=[Depends(get_current_user)]
)

NOT_FOUND = {404: {"description": "Product not found"}}


def find_product(product_id: int, db: Session = Depends(get_db)) -> Product:
    """Load the product named in the URL, or answer 404."""
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product


def save_changes(product: Product, values: dict, db: Session) -> Product:
    for field, value in values.items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    return product


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(data: ProductCreate, db: Session = Depends(get_db)):
    """Add a new product."""
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("", response_model=list[ProductResponse])
def list_products(
    search: Annotated[
        str | None, Query(description="Text in the name or description")
    ] = None,
    category: Annotated[str | None, Query(description="Exact category name")] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    db: Session = Depends(get_db),
):
    """List products, with optional search, category filter and paging."""
    query = select(Product).order_by(Product.id)
    if search:
        query = query.where(
            or_(
                Product.name.icontains(search, autoescape=True),
                Product.description.icontains(search, autoescape=True),
            )
        )
    if category:
        query = query.where(Product.category == category)
    return db.scalars(query.offset(skip).limit(limit)).all()


@router.get("/{product_id}", response_model=ProductResponse, responses=NOT_FOUND)
def get_product(product: Product = Depends(find_product)):
    """Show one product."""
    return product


@router.put("/{product_id}", response_model=ProductResponse, responses=NOT_FOUND)
def replace_product(
    data: ProductCreate,
    product: Product = Depends(find_product),
    db: Session = Depends(get_db),
):
    """Replace every field of a product. To change only some, use PATCH."""
    return save_changes(product, data.model_dump(), db)


@router.patch("/{product_id}", response_model=ProductResponse, responses=NOT_FOUND)
def edit_product(
    data: Annotated[
        ProductUpdate,
        Body(
            openapi_examples={
                "price": {"summary": "Change the price", "value": {"price": 29.99}},
                "nothing": {"summary": "Change nothing", "value": {}},
            }
        ),
    ],
    product: Product = Depends(find_product),
    db: Session = Depends(get_db),
):
    """Change only the fields you send."""
    return save_changes(product, data.model_dump(exclude_unset=True), db)


@router.post(
    "/{product_id}/stock",
    response_model=ProductResponse,
    responses={**NOT_FOUND, 409: {"description": "Not enough stock"}},
)
def adjust_stock(
    data: StockChange,
    product: Product = Depends(find_product),
    db: Session = Depends(get_db),
):
    """Add or remove units. Stock can never drop below zero."""
    # One conditional UPDATE, so two sales at once can't oversell.
    result = db.execute(
        update(Product)
        .where(Product.id == product.id, Product.quantity + data.change >= 0)
        .values(quantity=Product.quantity + data.change)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount == 0:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Not enough stock")
    db.commit()
    db.refresh(product)
    return product


@router.delete(
    "/{product_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND
)
def delete_product(
    product: Product = Depends(find_product), db: Session = Depends(get_db)
):
    """Delete a product."""
    db.delete(product)
    db.commit()
