from pydantic import BaseModel
from typing import Optional
class UserCreate(BaseModel):
    name: str
    email: str
    role: str
    password: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_active: bool

    #read directly from the ORM response
    class Config:
        from_attributes = True

# request schema -> when the user attempts to login    
class UserLogin(BaseModel):
    email: str
    password: str

# response schema that the user recieves after a successful login
class Token(BaseModel):
    access_token: str
    token_type: str

# helper schema used during the token verification phase
class TokenData(BaseModel):
    email: Optional[str] = None