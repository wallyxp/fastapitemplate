from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext

SECRET_KEY = "mysecrethash"
ALGORITHM = "HS256"
TOKEN_EXPIRES = 30

#hash password using bcrypt
pwd_context = CryptContext(schemes=['bcrypt'], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
#tokenUrl="token" doesnt create the endpoint, it points to where
#you will create it