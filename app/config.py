from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "FastAPI Starter API"
    admin_email: str = "admin@example.com"
    items_per_page: int = 20
    
    # JWT authentication settings
    secret_key: str = "9f9353982bc923d38692784cf8f238290f6b4e7235a9689f41b3127453df6efb" # Change in production
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    class Config:
        env_file = ".env"

settings = Settings()
