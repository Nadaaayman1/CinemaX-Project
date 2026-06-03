from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class MovieBase(BaseModel):
    title: str
    rating: Optional[float] = 0.0
    year: Optional[int] = None
    genre: Optional[str] = None
    poster: Optional[str] = None
    thumbnail_url: Optional[str] = None
    video_url: Optional[str] = None
    is_premium: Optional[bool] = False
    duration: Optional[str] = None
    director: Optional[str] = None
    cast: Optional[str] = None
    language: Optional[str] = None
    description: Optional[str] = None


class MovieCreate(MovieBase):
    pass


class MovieUpdate(MovieBase):
    title: Optional[str] = None


class MovieOut(MovieBase):
    id: int

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    email: EmailStr
    name: str


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class EmailOnly(BaseModel):
    email: EmailStr


class PasswordReset(BaseModel):
    email: EmailStr
    new_password: str


class PasswordResetOTP(BaseModel):
    email: EmailStr
    otp: str
    new_password: str


class UserOut(UserBase):
    id: int
    role: str
    is_active: bool
    subscription_status: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None


class SubscriptionBase(BaseModel):
    stripe_checkout_id: str
    amount: float
    status: str


class SubscriptionOut(SubscriptionBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class StripeCheckoutSessionCreate(BaseModel):
    success_url: str
    cancel_url: str