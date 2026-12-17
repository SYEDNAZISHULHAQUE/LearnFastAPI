from pydantic import BaseModel, ConfigDict, Field


# What you send to log in
class LoginRequest(BaseModel):
    username: str = Field(examples=["admin"])
    password: str = Field(examples=["admin123"])


# What you send to add a product
class ProductCreate(BaseModel):
    name: str = Field(min_length=2, examples=["Desk Lamp"])
    description: str = Field(examples=["Adjustable LED lamp"])
    price: float = Field(gt=0, examples=[34.5])
    quantity: int = Field(ge=0, examples=[25])
    category: str = Field(examples=["Home Office"])


# What you send to edit a product: every field is optional
class ProductUpdate(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {"price": 29.99}})

    name: str = Field(default=None, min_length=2)
    description: str = Field(default=None)
    price: float = Field(default=None, gt=0)
    quantity: int = Field(default=None, ge=0)
    category: str = Field(default=None)


# What you send to add or remove stock
class StockChange(BaseModel):
    change: int = Field(examples=[-3])


# What the API sends back for a product
class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    price: float
    quantity: int
    category: str
