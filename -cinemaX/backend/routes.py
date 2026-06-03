import os
import random
import stripe
from dotenv import load_dotenv

load_dotenv()

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi_mail import FastMail, MessageSchema
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta
from backend import models, schemas, auth, database
from backend.email_config import conf

router = APIRouter()

# Stripe Configuration
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")

otp_store = {}

# --- Auth Routes ---
@router.post("/auth/signup", response_model=schemas.UserOut)
def signup(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(
        email=user.email,
        name=user.name,
        hashed_password=hashed_password,
        role="user"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/auth/login", response_model=schemas.Token)
def login(user_credentials: schemas.UserLogin, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.email).first()
    if not user or not auth.verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email, "role": user.role}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/auth/send-otp")
async def send_otp(data: schemas.EmailOnly, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=404, detail="Email not found")

    otp = str(random.randint(100000, 999999))
    otp_store[data.email] = otp
    print(f"\n\n--- OTP for {data.email} is: {otp} ---\n\n")

    message = MessageSchema(
        subject="Your OTP Code",
        recipients=[data.email],
        body=f"Your OTP code is: {otp}",
        subtype="plain"
    )

    fm = FastMail(conf)
    await fm.send_message(message)

    return {"message": "OTP sent to your email!"}


@router.post("/auth/verify-reset")
def verify_reset(data: schemas.PasswordResetOTP, db: Session = Depends(database.get_db)):
    if otp_store.get(data.email) != data.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    user = db.query(models.User).filter(models.User.email == data.email).first()
    user.hashed_password = auth.get_password_hash(data.new_password)
    db.commit()
    return {"message": "Password reset success"}


@router.get("/auth/me", response_model=schemas.UserOut)
def get_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user


# --- Movie Routes ---
@router.get("/movies", response_model=List[schemas.MovieOut])
def get_movies(db: Session = Depends(database.get_db)):
    return db.query(models.MovieOrSeries).all()


@router.get("/movies/{movie_id}", response_model=schemas.MovieOut)
def get_movie(movie_id: int, db: Session = Depends(database.get_db)):
    movie = db.query(models.MovieOrSeries).filter(models.MovieOrSeries.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.post("/movies", response_model=schemas.MovieOut)
def create_movie(movie: schemas.MovieCreate, db: Session = Depends(database.get_db), admin: models.User = Depends(auth.get_current_admin)):
    db_movie = models.MovieOrSeries(**movie.dict())
    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie


@router.put("/movies/{movie_id}", response_model=schemas.MovieOut)
def update_movie(movie_id: int, movie_update: schemas.MovieUpdate, db: Session = Depends(database.get_db), admin: models.User = Depends(auth.get_current_admin)):
    db_movie = db.query(models.MovieOrSeries).filter(models.MovieOrSeries.id == movie_id).first()
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    update_data = movie_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_movie, key, value)

    db.commit()
    db.refresh(db_movie)
    return db_movie


@router.delete("/movies/{movie_id}")
def delete_movie(movie_id: int, db: Session = Depends(database.get_db), admin: models.User = Depends(auth.get_current_admin)):
    db_movie = db.query(models.MovieOrSeries).filter(models.MovieOrSeries.id == movie_id).first()
    if not db_movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    db.delete(db_movie)
    db.commit()
    return {"message": "Movie deleted successfully"}


# --- Watchlist Routes ---
@router.get("/watchlist", response_model=List[schemas.MovieOut])
def get_watchlist(current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(database.get_db)):
    return current_user.watchlist_items


@router.post("/watchlist/{movie_id}")
def add_to_watchlist(movie_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(database.get_db)):
    movie = db.query(models.MovieOrSeries).filter(models.MovieOrSeries.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if movie in current_user.watchlist_items:
        return {"message": "Movie already in watchlist"}

    current_user.watchlist_items.append(movie)
    db.commit()
    return {"message": "Movie added to watchlist"}


@router.delete("/watchlist/{movie_id}")
def remove_from_watchlist(movie_id: int, current_user: models.User = Depends(auth.get_current_user), db: Session = Depends(database.get_db)):
    movie = db.query(models.MovieOrSeries).filter(models.MovieOrSeries.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")

    if movie not in current_user.watchlist_items:
        raise HTTPException(status_code=400, detail="Movie not in watchlist")

    current_user.watchlist_items.remove(movie)
    db.commit()
    return {"message": "Movie removed from watchlist"}


# --- Payment Routes ---
@router.post("/payment/create-checkout-session")
def create_checkout_session(data: schemas.StripeCheckoutSessionCreate, current_user: models.User = Depends(auth.get_current_user)):
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': 'CINEMAX Premium Subscription',
                        },
                        'unit_amount': 999,
                    },
                    'quantity': 1,
                },
            ],
            mode='payment',
            success_url=data.success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=data.cancel_url,
            customer_email=current_user.email,
            client_reference_id=str(current_user.id)
        )
        return {"id": checkout_session.id, "url": checkout_session.url}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/payment/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(database.get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        user_id = session.get('client_reference_id')
        if user_id:
            user = db.query(models.User).filter(models.User.id == int(user_id)).first()
            if user:
                user.subscription_status = "premium"
                new_sub = models.Subscription(
                    user_id=user.id,
                    stripe_checkout_id=session.get('id'),
                    amount=session.get('amount_total') / 100.0,
                    status="completed"
                )
                db.add(new_sub)
                db.commit()

    return {"status": "success"}