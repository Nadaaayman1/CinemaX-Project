from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from backend.database import Base


class Watchlist(Base):
    __tablename__ = "watchlist"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    movie_id = Column(Integer, ForeignKey("movies.id"))


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="user")  # 'admin' or 'user'
    is_active = Column(Boolean, default=True)
    subscription_status = Column(String(50), default="free")  # 'free', 'premium', etc.

    watchlist_items = relationship("MovieOrSeries", secondary="watchlist", backref="watchlisted_by")
    subscriptions = relationship("Subscription", back_populates="user")


class MovieOrSeries(Base):
    __tablename__ = "movies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), index=True, nullable=False)
    rating = Column(Float, default=0.0)
    year = Column(Integer)
    genre = Column(String(255))
    poster = Column(String(1000))
    thumbnail_url = Column(String(1000))
    video_url = Column(String(1000))
    is_premium = Column(Boolean, default=False)
    duration = Column(String(100))
    director = Column(String(255))
    cast = Column(String(1000))
    language = Column(String(100))
    description = Column(String(2000))


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stripe_checkout_id = Column(String(255), unique=True)
    amount = Column(Float)
    status = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="subscriptions")