
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):

    full_name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    phone_number: str | None = None

    password: str = Field(min_length=8)


class UserResponse(BaseModel):

    id: int

    full_name: str

    email: EmailStr

    phone_number: str | None = None

    class Config:
        from_attributes = True



class UserLogin(BaseModel):
    email: EmailStr
    password: str

