"""Request and response shapes."""

from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    username: str = Field(examples=["admin"])
    password: str = Field(examples=["admin123"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, examples=["Desk Lamp"])
    description: str = Field(examples=["Adjustable LED lamp"])
    price: float = Field(gt=0, examples=[34.5])
    quantity: int = Field(ge=0, examples=[25])
    category: str = Field(min_length=1, examples=["Home Office"])


class ProductUpdate(BaseModel):
    """Every field is optional. Fields left out keep their saved value."""

    name: str = Field(default=None, min_length=2)
    description: str = Field(default=None)
    price: float = Field(default=None, gt=0)
    quantity: int = Field(default=None, ge=0)
    category: str = Field(default=None, min_length=1)


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: float
    quantity: int
    category: str


class StockChange(BaseModel):
    change: int = Field(
        description="Positive to restock, negative to sell or remove", examples=[-3]
    )


class CategorySummary(BaseModel):
    category: str
    products: int
    units: int
    stock_value: float


class InventorySummary(BaseModel):
    total_products: int
    total_units: int
    total_stock_value: float
    categories: list[CategorySummary]
