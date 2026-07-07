"""
SQLAlchemy ORM models for the SIMANTEP academic system.
Defines: User, Mahasiswa, Dosen, MataKuliah, Nilai
"""

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    Enum as SAEnum,
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base
import enum


class RoleEnum(str, enum.Enum):
    """User roles in the system."""
    admin = "admin"
    dosen = "dosen"
    mahasiswa = "mahasiswa"


class StatusMahasiswaEnum(str, enum.Enum):
    """Student enrollment status."""
    aktif = "Aktif"
    tidak_aktif = "Tidak Aktif"
    cuti = "Cuti"
    lulus = "Lulus"


class StatusDosenEnum(str, enum.Enum):
    """Lecturer employment status."""
    dosen_tetap = "Dosen Tetap"
    dosen_tidak_tetap = "Dosen Tidak Tetap"
    dosen_luar_biasa = "Dosen Luar Biasa"


class User(Base):
    """User model for authentication."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(RoleEnum), nullable=False, default=RoleEnum.admin)
    nama = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Mahasiswa(Base):
    """Student (Mahasiswa) model."""
    __tablename__ = "mahasiswa"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nim = Column(String(20), unique=True, index=True, nullable=False)
    nama = Column(String(100), nullable=False)
    program_studi = Column(String(100), nullable=False)
    angkatan = Column(Integer, nullable=False)
    status = Column(
        SAEnum(StatusMahasiswaEnum),
        nullable=False,
        default=StatusMahasiswaEnum.aktif,
    )
    username = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationship
    nilai = relationship("Nilai", back_populates="mahasiswa", cascade="all, delete-orphan")


class Dosen(Base):
    """Lecturer (Dosen) model."""
    __tablename__ = "dosen"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nidn = Column(String(20), unique=True, index=True, nullable=False)
    nama = Column(String(100), nullable=False)
    status_dosen = Column(
        SAEnum(StatusDosenEnum),
        nullable=False,
        default=StatusDosenEnum.dosen_tetap,
    )
    jabatan = Column(String(100), nullable=True)
    keahlian = Column(String(200), nullable=True)
    username = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Temporary non-mapped password field
    password = None

    # Relationship
    mata_kuliah = relationship("MataKuliah", back_populates="dosen")


class MataKuliah(Base):
    """Course (Mata Kuliah) model."""
    __tablename__ = "mata_kuliah"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    kode_mk = Column(String(20), unique=True, index=True, nullable=False)
    nama_mk = Column(String(100), nullable=False)
    sks = Column(Integer, nullable=False)
    dosen_id = Column(Integer, ForeignKey("dosen.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    dosen = relationship("Dosen", back_populates="mata_kuliah")
    nilai = relationship("Nilai", back_populates="mata_kuliah", cascade="all, delete-orphan")


class Nilai(Base):
    """Grade (Nilai) model."""
    __tablename__ = "nilai"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    mahasiswa_id = Column(
        Integer, ForeignKey("mahasiswa.id"), nullable=False
    )
    mata_kuliah_id = Column(
        Integer, ForeignKey("mata_kuliah.id"), nullable=False
    )
    nilai_angka = Column(Float, nullable=False)
    nilai_huruf = Column(String(2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    mahasiswa = relationship("Mahasiswa", back_populates="nilai")
    mata_kuliah = relationship("MataKuliah", back_populates="nilai")


# Event listeners to sync Dosen with User table on insert, update, and delete
from sqlalchemy import event
from sqlalchemy.orm import object_session
from auth import get_password_hash

@event.listens_for(Dosen, 'before_insert')
def before_dosen_insert(mapper, connection, target):
    if target.username:
        session = object_session(target)
        if session:
            # Check duplicate username
            existing_user = session.query(User).filter(User.username == target.username).first()
            if not existing_user:
                new_user = User(
                    username=target.username,
                    password_hash=get_password_hash(target.password or "dosen123"),
                    role=RoleEnum.dosen,
                    nama=target.nama,
                )
                session.add(new_user)

@event.listens_for(Dosen, 'before_update')
def before_dosen_update(mapper, connection, target):
    session = object_session(target)
    if session:
        if target.username:
            user_record = session.query(User).filter(User.username == target.username).first()
            if user_record:
                user_record.nama = target.nama
                if target.password:
                    user_record.password_hash = get_password_hash(target.password)
            else:
                user_record = User(
                    username=target.username,
                    password_hash=get_password_hash(target.password or "dosen123"),
                    role=RoleEnum.dosen,
                    nama=target.nama,
                )
                session.add(user_record)

@event.listens_for(Dosen, 'before_delete')
def before_dosen_delete(mapper, connection, target):
    session = object_session(target)
    if session and target.username:
        session.query(User).filter(User.username == target.username).delete()
