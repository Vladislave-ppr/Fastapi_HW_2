from fastapi import FastAPI
from app.database import Base, engine
from app.routers import auth, user, advertisement

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(advertisement.router)