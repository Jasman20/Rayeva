from pydantic import BaseModel, Field, validator
from typing import Optional


class ProductInput(BaseModel):
    product_name: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    material: Optional[str] = Field(None, max_length=200)
    brand: Optional[str] = Field(None, max_length=100)

    @validator("product_name")
    def name_must_not_be_blank(cls, v):
        if not v.strip():
            raise ValueError("product_name cannot be blank")
        return v.strip()


class ProposalInput(BaseModel):
    client_name: str = Field(..., min_length=2, max_length=200)
    industry: Optional[str] = Field(None, max_length=100)
    budget: float = Field(..., gt=0, le=10_000_000)
    requirements: Optional[str] = Field(None, max_length=2000)
    employee_count: Optional[int] = Field(None, gt=0)
    sustainability_goals: Optional[str] = Field(None, max_length=500)

    @validator("client_name")
    def name_strip(cls, v):
        return v.strip()
