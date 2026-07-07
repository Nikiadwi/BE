"""
Mahasiswa (Student) router.
CRUD operations for managing student data.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Mahasiswa, User, RoleEnum
from schemas import (
    MahasiswaCreate,
    MahasiswaUpdate,
    MahasiswaResponse,
    MessageResponse,
)
from auth import get_current_user, get_password_hash

router = APIRouter(prefix="/api/mahasiswa", tags=["Mahasiswa"])


@router.get(
    "",
    response_model=List[MahasiswaResponse],
    summary="List semua mahasiswa",
)
def get_all_mahasiswa(
    skip: int = 0,
    limit: int = 100,
    search: str = None,
    db: Session = Depends(get_db),
):
    """Mendapatkan daftar semua mahasiswa dengan pagination dan pencarian."""
    query = db.query(Mahasiswa)
    if search:
        query = query.filter(
            (Mahasiswa.nama.ilike(f"%{search}%"))
            | (Mahasiswa.nim.ilike(f"%{search}%"))
        )
    mahasiswa = query.order_by(Mahasiswa.id.desc()).offset(skip).limit(limit).all()
    return [MahasiswaResponse.model_validate(m) for m in mahasiswa]


@router.get(
    "/{mahasiswa_id}",
    response_model=MahasiswaResponse,
    summary="Detail mahasiswa",
)
def get_mahasiswa(mahasiswa_id: int, db: Session = Depends(get_db)):
    """Mendapatkan detail mahasiswa berdasarkan ID."""
    mahasiswa = db.query(Mahasiswa).filter(Mahasiswa.id == mahasiswa_id).first()
    if not mahasiswa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mahasiswa dengan ID {mahasiswa_id} tidak ditemukan",
        )
    return MahasiswaResponse.model_validate(mahasiswa)


@router.post(
    "",
    response_model=MahasiswaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tambah mahasiswa baru",
)
def create_mahasiswa(
    data: MahasiswaCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menambahkan data mahasiswa baru beserta akun user login."""
    # Check duplicate NIM
    existing = db.query(Mahasiswa).filter(Mahasiswa.nim == data.nim).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"NIM {data.nim} sudah terdaftar",
        )

    # Check duplicate username
    if data.username:
        existing_user = db.query(User).filter(User.username == data.username).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Username '{data.username}' sudah digunakan",
            )
        
        # Create corresponding User account
        new_user = User(
            username=data.username,
            password_hash=get_password_hash(data.password or "mahasiswa123"),
            role=RoleEnum.mahasiswa,
            nama=data.nama,
        )
        db.add(new_user)
        db.flush()

    # Create Mahasiswa
    m_data = data.model_dump(exclude={"password"})
    mahasiswa = Mahasiswa(**m_data)
    db.add(mahasiswa)
    db.commit()
    db.refresh(mahasiswa)
    return MahasiswaResponse.model_validate(mahasiswa)


@router.put(
    "/{mahasiswa_id}",
    response_model=MahasiswaResponse,
    summary="Update data mahasiswa",
)
def update_mahasiswa(
    mahasiswa_id: int,
    data: MahasiswaUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mengupdate data mahasiswa beserta akun user login."""
    mahasiswa = db.query(Mahasiswa).filter(Mahasiswa.id == mahasiswa_id).first()
    if not mahasiswa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mahasiswa dengan ID {mahasiswa_id} tidak ditemukan",
        )

    # Check duplicate NIM if updating
    if data.nim and data.nim != mahasiswa.nim:
        existing = db.query(Mahasiswa).filter(Mahasiswa.nim == data.nim).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"NIM {data.nim} sudah terdaftar",
            )

    # Handle Username and User model updates
    old_username = mahasiswa.username
    new_username = data.username

    # Check duplicate username
    if new_username and new_username != old_username:
        existing_user = db.query(User).filter(User.username == new_username).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Username '{new_username}' sudah digunakan",
            )

    # Sync User Account
    if new_username:
        if old_username:
            # Update existing user
            user_record = db.query(User).filter(User.username == old_username).first()
            if user_record:
                user_record.username = new_username
                user_record.nama = data.nama or mahasiswa.nama
                if data.password:
                    user_record.password_hash = get_password_hash(data.password)
            else:
                # User record missing somehow, create it
                user_record = User(
                    username=new_username,
                    password_hash=get_password_hash(data.password or "mahasiswa123"),
                    role=RoleEnum.mahasiswa,
                    nama=data.nama or mahasiswa.nama,
                )
                db.add(user_record)
        else:
            # Add new user
            user_record = User(
                username=new_username,
                password_hash=get_password_hash(data.password or "mahasiswa123"),
                role=RoleEnum.mahasiswa,
                nama=data.nama or mahasiswa.nama,
            )
            db.add(user_record)
    elif old_username and new_username is None and data.username == "":
        # Explicitly delete user if username is set to empty string
        db.query(User).filter(User.username == old_username).delete()
        mahasiswa.username = None
    elif old_username and data.nama:
        # Just update name in User
        user_record = db.query(User).filter(User.username == old_username).first()
        if user_record:
            user_record.nama = data.nama

    # Update Mahasiswa fields
    update_data = data.model_dump(exclude_unset=True, exclude={"password"})
    for key, value in update_data.items():
        setattr(mahasiswa, key, value)

    db.commit()
    db.refresh(mahasiswa)
    return MahasiswaResponse.model_validate(mahasiswa)


@router.delete(
    "/{mahasiswa_id}",
    response_model=MessageResponse,
    summary="Hapus mahasiswa",
)
def delete_mahasiswa(
    mahasiswa_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menghapus data mahasiswa dan akun login-nya."""
    mahasiswa = db.query(Mahasiswa).filter(Mahasiswa.id == mahasiswa_id).first()
    if not mahasiswa:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mahasiswa dengan ID {mahasiswa_id} tidak ditemukan",
        )

    # Delete corresponding User account if exists
    if mahasiswa.username:
        db.query(User).filter(User.username == mahasiswa.username).delete()

    db.delete(mahasiswa)
    db.commit()
    return MessageResponse(
        message="Mahasiswa berhasil dihapus",
        detail=f"Mahasiswa {mahasiswa.nama} (NIM: {mahasiswa.nim}) telah dihapus beserta akun login-nya",
    )
