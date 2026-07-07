"""
Database configuration and session management.
Uses SQLAlchemy with PyMySQL driver for MySQL connection.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os
import pymysql

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "simantep_db")


def create_database_if_not_exists():
    """Create the database if it doesn't exist yet."""
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=int(DB_PORT),
            user=DB_USER,
            password=DB_PASSWORD,
        )
        cursor = connection.cursor()
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
            f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        connection.close()
        print(f"[OK] Database '{DB_NAME}' is ready.")
    except Exception as e:
        print(f"[ERROR] Error creating database: {e}")
        raise


# Build the database URL
SQLALCHEMY_DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

engine = create_engine(SQLALCHEMY_DATABASE_URL, echo=False)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_and_update_schema():
    """Dynamically add username columns to mahasiswa and dosen tables if missing."""
    import pymysql
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            port=int(DB_PORT),
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        cursor = connection.cursor()
        
        # Check if 'username' exists in 'mahasiswa'
        cursor.execute("SHOW COLUMNS FROM `mahasiswa` LIKE 'username'")
        if not cursor.fetchone():
            print("[INFO] Adding 'username' column to 'mahasiswa' table...")
            cursor.execute("ALTER TABLE `mahasiswa` ADD COLUMN `username` VARCHAR(50) NULL AFTER `status`")
            connection.commit()
            
        # Check if 'username' exists in 'dosen'
        cursor.execute("SHOW COLUMNS FROM `dosen` LIKE 'username'")
        if not cursor.fetchone():
            print("[INFO] Adding 'username' column to 'dosen' table...")
            cursor.execute("ALTER TABLE `dosen` ADD COLUMN `username` VARCHAR(50) NULL AFTER `keahlian`")
            connection.commit()
            
        connection.close()
        print("[OK] Schema check and updates applied successfully.")
    except Exception as e:
        print(f"[WARNING] Schema update skipped: {e}")

