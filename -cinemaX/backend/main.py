from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from backend import models, auth
from backend.database import engine, get_db
from backend.routes import router
from backend.email_config import conf

app = FastAPI(title="CINEMAX API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize Database and Seed Data
@app.on_event("startup")
def startup_populate_db():
    # Create tables
    try:
        models.Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Error creating tables: {e}")

    # Seed initial movies if table is empty
    db = next(get_db())
    if db.query(models.MovieOrSeries).count() == 0:
        initial_movies = [
            {
                "title": "The Crimson Horizon",
                "rating": 4.8,
                "year": 2024,
                "genre": "sci-fi, action",
                "poster": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=400&h=600&fit=crop",
                "thumbnail_url": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=200&h=300&fit=crop",
                "video_url": "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
                "is_premium": True,
                "duration": "2h 05min",
                "director": "Alex Morgan",
                "cast": "Ryan Cooper, Lena Hart, David Cole",
                "language": "English",
                "description": "A thrilling journey through the uncharted territories of the red planet where secrets lie buried deep beneath the dust."
            },
            {
                "title": "Interstellar Void",
                "rating": 4.8,
                "year": 2023,
                "genre": "sci-fi, action",
                "poster": "https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?w=400&h=600&fit=crop",
                "thumbnail_url": "https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?w=200&h=300&fit=crop",
                "video_url": "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
                "is_premium": False,
                "duration": "2h 28min",
                "director": "James Kowalski",
                "cast": "Ryan Harper, Emma Liu, David Chen",
                "language": "English",
                "description": "When a mysterious signal emanates from the darkest region of space, astronaut Captain Ryan Harper leads a daring expedition beyond the known universe."
            }
        ]
        for m_data in initial_movies:
            db_movie = models.MovieOrSeries(**m_data)
            db.add(db_movie)

        # Also seed an admin user
        admin_user = models.User(
            name="Admin User",
            email="admin@cinemax.com",
            hashed_password=auth.get_password_hash("admin123"),
            role="admin",
            subscription_status="premium"
        )
        db.add(admin_user)

        db.commit()
    db.close()


@app.get("/")
def read_root():
    return {"message": "Welcome to CINEMAX API"}


app.include_router(router, prefix="/api")
