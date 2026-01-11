from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import Base, engine, get_db
from models import User
from schemas import UserCreate, UserOut, Login
from auth import hash_password, verify_password, create_token, get_current_user

Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.post("/login")
def login(data: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401)
    token = create_token({"sub": user.id, "role": user.role})
    return {"access_token": token}


@app.post("/user", response_model=UserOut)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    db_user = User(username=user.username, password=hash_password(user.password))
    db.add(db_user)
    db.commit()
    return db_user


@app.get("/user/{user_id}", response_model=UserOut)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return db.query(User).get(user_id)


@app.patch("/user/{user_id}")
def update_user(
    user_id: int,
    user: UserCreate,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current.id != user_id and current.role != "admin":
        raise HTTPException(status_code=403)
    db_user = db.query(User).get(user_id)
    db_user.password = hash_password(user.password)
    db.commit()
    return {"status": "updated"}


@app.delete("/user/{user_id}")
def delete_user(
    user_id: int,
    current: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current.id != user_id and current.role != "admin":
        raise HTTPException(status_code=403)
    db.delete(db.query(User).get(user_id))
    db.commit()
    return {"status": "deleted"}
