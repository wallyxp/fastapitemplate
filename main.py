from fastapi import Depends, FastAPI, HTTPException
# from sqlalchemy import Column, Integer, String, create_engine
# from sqlalchemy.orm import DeclarativeBase, sessionmaker, Session
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.datamodels import Base, User
from app.models import UserCreate, UserResponse
# from pydantic import BaseModel
from typing import Optional, List
app = FastAPI()

#Database Setup (will go into a different file)
#app.database.py

#Database Model -> will go into a different file
#app.models.py

Base.metadata.create_all(bind=engine)

#Pydantic models --> Data Classes
#app.models.py

# running the db
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close ()

get_db()

#getting an user
@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id:int, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

#creating an user
@app.post("/users/", response_model= UserResponse)
def create_user(user_in: UserCreate, db:Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_in.email).first()

    if user:
        raise HTTPException(status_code=400, detail="user already exists")
    
    #create user
    new_user = User(**user_in.model_dump())
    db.add(new_user)
    db.commit()
    db.refresh(new_user) # gets the id from the database
    return new_user

#updating an user
@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user:UserCreate, db:Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="user not found")
    
    for field, value in user.model_dump().items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user

#delete an user
@app.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id). first()

    if not db_user:
        raise HTTPException(status_code=404, detail="user not found")
    
    db.delete(db_user)
    db.commit()

    return {"message": "user deleted"}


#get all users
@app.get("/users/", response_model=List[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return db.query(User).all()