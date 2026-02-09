#fastapi imports
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import hashlib
#sqlalchemy imports
from sqlalchemy.orm import Session

#custom imports
from app.database import SessionLocal, engine
from app.datamodels import Base, User
from app.models import UserCreate, UserResponse, UserLogin, Token, TokenData
from app.secconfig import pwd_context, oauth2_scheme, SECRET_KEY, ALGORITHM, TOKEN_EXPIRES

#sec 2
import jwt
from datetime import datetime, timedelta
from typing import Optional, List

app = FastAPI()

#Database Setup (will go into a different file)
#app.database.py

#Database Model -> will go into a different file
#app.models.py

Base.metadata.create_all(bind=engine)

#Pydantic models --> Data Classes
#app.models.py

#SECURITY CONFIGURATION
#security.py


#security functions
#verify password, create access token
def verify_pwd(plain_pwd: str, hashed_pwd: str )-> bool:
    return pwd_context.verify(plain_pwd, hashed_pwd)

def get_pwd_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data:dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def verify_token(token: str) -> TokenData:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")

        if email is None:
            raise HTTPException(
                status_code=401,
                detail="couldnt verify credentials",
                headers={"WWW-Authenticate":"Bearer"}
            )
        
        return TokenData(email=email)
    except jwt.PyJWKError:
        raise HTTPException(
            status_code=401,
            detail="couldnt verify credentials",
            headers={"WWW-Authenticate":"Bearer"}
        )



# running the db
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close ()

get_db()

#Auth dependencies
def get_current_user(token: str = Depends(oauth2_scheme), db:Session = Depends(get_db)):
    token_data = verify_token(token)
    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="user does not exist",
            headers={"WWW-Authenticate":"Bearer"}
        )
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Forbidden - Inactive User"
        )
    return current_user

#Auth Endpoints
# we need to register the user 
# we need them to login and create the access token
@app.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user.email).first():
        raise HTTPException(
            status_code = 404,
            detail="User already created"
        )
    hashed_password = get_pwd_hash(user.password)
    db_user = User(
        name = user.name,
        email = user.email,
        role = user.role,
        hashed_pwd = hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


@app.post("/token", response_model=Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()

    if not user or not verify_pwd(form_data.password, user.hashed_pwd):
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Inactive User"
        )

    access_token_expires = timedelta(minutes=TOKEN_EXPIRES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta= access_token_expires
    )

    return {"access_token": access_token, "token_type":"bearer"}

# API Endpoints

@app.get("/profile", response_model=UserResponse)
def get_profile(current_user:User = Depends(get_current_active_user)):
    return current_user

@app.get("/verify-token")
def verify_token_endpoint(current_user: User = Depends(get_current_active_user)):
    return{
        "valid": True,
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role
        }
    }



#get all users
@app.get("/users/", response_model=List[UserResponse])
def get_users(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return db.query(User).all()
#getting an user
@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id:int, current_user: User = Depends(get_current_active_user), db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user

#creating an user
@app.post("/users/", response_model= UserResponse)
def create_user(user_in: UserCreate, current_user: User = Depends(get_current_active_user), db:Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_in.email).first()

    if user:
        raise HTTPException(status_code=400, detail="user already exists")
    
    #create user
    hashed_password = get_pwd_hash(user_in.password)

    new_user = User(
        name = user_in.name,
        email = user_in.email,
        role = user_in.role,
        hashed_password = hashed_password
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user) # gets the id from the database
    return new_user

#updating an user
@app.put("/users/{user_id}", response_model=UserResponse)
def update_user(user_id: int,  update_user:UserCreate, current_user: User = Depends(get_current_active_user), db:Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="user not found")
    
    db_user.name = update_user.name
    db_user.email = update_user.email
    db_user.role = update_user.role
    
    db.commit()
    db.refresh(db_user)
    return db_user

#delete an user
@app.delete("/users/{user_id}")
def delete_user(user_id: int, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.id == user_id). first()

    if not db_user:
        raise HTTPException(status_code=404, detail="user not found")
    
    if db_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="bad request")

    db.delete(db_user)
    db.commit()

    return {"message": "user deleted"}

