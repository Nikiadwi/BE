from datetime import datetime, timedelta, timezone
from typing import List, Optional
# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
import jwt
from pydantic import BaseModel

from app.config import settings

# 1. Initialize CryptContext for Password Hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# 2. Mock Database of Users with Roles
# In a real application, you would query your database here.
db_users = {
    "admin": {
        "username": "admin",
        "email": "admin@example.com",
        "role": "Admin",
        "hashed_password": get_password_hash("password123"),
        "disabled": False,
    },
    "dosen": {
        "username": "dosen",
        "email": "dosen@example.com",
        "role": "Dosen",
        "hashed_password": get_password_hash("password123"),
        "disabled": False,
    },
    "mahasiswa": {
        "username": "mahasiswa",
        "email": "mahasiswa@example.com",
        "role": "Mahasiswa",
        "hashed_password": get_password_hash("password123"),
        "disabled": False,
    }
}

# 3. Pydantic Schemas
class User(BaseModel):
    username: str
    email: Optional[str] = None
    role: str
    disabled: Optional[bool] = None

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

# 4. OAuth2 & JWT Setup
# The tokenUrl points to the endpoint that will issue the token (POST /token)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

# 5. Dependency to get current logged in user
async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username, role=payload.get("role"))
    except jwt.PyJWTError:
        raise credentials_exception
    
    user_dict = db_users.get(token_data.username)
    if user_dict is None:
        raise credentials_exception
    return User(**user_dict)

# 6. Dynamic Role Authorization Checker
class RoleChecker:
    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Anda tidak memiliki hak akses",
            )
        return current_user

# 7. Helper Dependency to extract current user's role
async def get_current_role(current_user: User = Depends(get_current_user)) -> str:
    return current_user.role

# 8. Initialize Router
router = APIRouter()

@router.post("/token", response_model=Token, tags=["Authentication"])
@router.post("/login", response_model=Token, tags=["Authentication"])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> dict:
    """
    OAuth2 compatible token login.
    Accepts standard form data with 'username' and 'password'.
    Can be used by clicking 'Authorize' in Swagger UI.
    """
    user_dict = db_users.get(form_data.username)
    if not user_dict:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(form_data.password, user_dict["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": form_data.username, "role": user_dict["role"]}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/users/me", response_model=User, tags=["Users"])
async def read_users_me(current_user: User = Depends(get_current_user)) -> User:
    """
    Retrieve current logged-in user info.
    Requires Bearer token authentication in the Authorization header.
    """
    return current_user
