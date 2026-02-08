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
    
class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_tokenm: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None