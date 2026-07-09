from pydantic import (BaseModel,Field,AnyUrl,
field_validator,model_validator,computed_field,
EmailStr)
from typing import Annotated,Literal,Optional,List
from datetime import datetime
from uuid import UUID

#For Creating Classes

class Dimension_cm(BaseModel):
    length:float
    width:float
    height:float

class Seller(BaseModel):
    seller_id:UUID
    name:Annotated[str,Field(min_length=3,max_length=50,description="Name of the seller")]
    email:Annotated[EmailStr,Field(description="Email of the seller")]
    website:Annotated[AnyUrl,Field(description="Url of the seller website")]
    

class Product(BaseModel):

    id: UUID
    sku: Annotated[
        str,
        Field(
            min_length=8,
            max_length=15,
            title="SKU",
            description="SKU of the product, must be between 8 and 12 characters."
        )
    ]
    name: str
    description: str = None
    category:str
    brand:str
    price:float =Field(ge=0)
    currency:Literal["INR"] = "INR"
    discount_percent:float=Field(ge=0)
    stock:Annotated[int,Field(ge=0,description="Stock must be a non-negative integer.")]
    is_active:bool
    rating:float=Field(ge=0)
    tags:Annotated[Optional[List[str]],
    Field(default=None,max_length=15,description="Upto 10 tags")]
    image:Annotated[List[AnyUrl],
                    Field(max_length=1,
                          description="Atleast 1 image.")]
    dimensions_cm:Dimension_cm
    seller:Seller

    created_at:datetime

    @field_validator("sku",mode="after")
    @classmethod
    def validate_sku(cls, value: str):
        if "-" not in value:
            raise ValueError("SKU must contain a hyphen (-).")
        last_part = value.split("-")[-1]
        if last_part.isdigit() and len(last_part) == 3:
            return value
        raise ValueError("SKU must end with a 3-digit number after the hyphen (-).") 
 

    @model_validator(mode="after")
    @classmethod
    def validate_bussiness(cls,model:"Product"):
        if model.stock == 0 and model.is_active:
            raise ValueError("Product cannot be active if stock is zero.")
        if model.discount_percent > 0 and model.rating == 0:
            raise ValueError("Discounted Product must have rating")
        return model
    
    @computed_field
    @property
    def final_price(self)->float:

        return self.price - (self.price * self.discount_percent / 100) 
    
    @computed_field
    @property
    def volume(self)->float:
        return (self.dimensions_cm.length *
                self.dimensions_cm.width * self.dimensions_cm.height)       
    

#For Updating Classes

class UpdatedDimension_cm(BaseModel):

    length:Optional[float]
    width:Optional[float]
    height:Optional[float]

class UpdateSeller(BaseModel):
    name:Optional[str]=Field(min_length=3,max_length=50,description="Name of the seller")
    email:Optional[EmailStr]=Field(description="Email of the seller")
    website:Optional[AnyUrl]=Field(description="Url of the seller website")


    
class UpdateProduct(BaseModel):    

    
    name: Optional[str] =Field(min_length=3,max_length=50)
    description: Optional[str] =Field(max_length=250)
    category:Optional[str]
    brand:Optional[str]
    price:Optional[float] = Field(ge=0)
    currency:Literal["INR"] = "INR"
    discount_percent:Optional[float] = Field(ge=0)
    stock:Optional[int]=Field(ge=0,description="Stock must be a non-negative integer.")
    is_active:Optional[bool]
    rating:Optional[float]
    tags:Optional[List[str]] = Field(default=None,max_length=15)
    image:Optional[List[AnyUrl]]  
    dimensions_cm:Optional[Dimension_cm]
    seller:Optional[Seller]


    
 

    @model_validator(mode="after")
    @classmethod
    def validate_bussiness(cls,model:"Product"):
        if model.stock == 0 and model.is_active:
            raise ValueError("Product cannot be active if stock is zero.")
        if model.discount_percent > 0 and model.rating == 0:
            raise ValueError("Discounted Product must have rating")
        return model
    
    @computed_field
    @property
    def final_price(self)->float:

        return self.price - (self.price * self.discount_percent / 100) 
    
    @computed_field
    @property
    def volume(self)->float:
        return (self.dimensions_cm.length *
                self.dimensions_cm.width * self.dimensions_cm.height)    