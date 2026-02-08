from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, String, Boolean

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__="users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable= False)
    email = Column(String, nullable=False, unique=True)
    role = Column(String, nullable=False)
    hashed_pwd = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)