"""
Dosen (Lecturer) router.
CRUD operations for managing lecturer data.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Dosen, User
from schemas import (
    DosenCreate,
    DosenUpdate,
    DosenResponse,
    MessageResponse,
)
from auth import get_current_user

router = APIRouter(prefix="/api/dosen", tags=["Dosen"])


@router.get(
    "",
    response_model=List[DosenResponse],
    summary="List semua dosen",
)
def get_all_dosen(
    skip: int = 0,
    limit: int = 100,
    search: str = None,
    db: Session = Depends(get_db),
):
    """Mendapatkan daftar semua dosen dengan pagination dan pencarian."""
    query = db.query(Dosen)
    if search:
        query = query.filter(
            (Dosen.nama.ilike(f"%{search}%"))
            | (Dosen.nidn.ilike(f"%{search}%"))
        )
    dosen_list = query.order_by(Dosen.id.desc()).offset(skip).limit(limit).all()
    return [DosenResponse.model_validate(d) for d in dosen_list]


@router.get(
    "/{dosen_id}",
    response_model=DosenResponse,
    summary="Detail dosen",
)
def get_dosen(dosen_id: int, db: Session = Depends(get_db)):
    """Mendapatkan detail dosen berdasarkan ID."""
    dosen = db.query(Dosen).filter(Dosen.id == dosen_id).first()
    if not dosen:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dosen dengan ID {dosen_id} tidak ditemukan",
        )
    return DosenResponse.model_validate(dosen)


@router.post(
    "",
    response_model=DosenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tambah dosen baru",
)
def create_dosen(
    data: DosenCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menambahkan data dosen baru. Hanya user yang login yang bisa."""
    # Check duplicate NIDN
    existing = db.query(Dosen).filter(Dosen.nidn == data.nidn).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"NIDN {data.nidn} sudah terdaftar",
        )

    dosen = Dosen(**data.model_dump())
    db.add(dosen)
    db.commit()
    db.refresh(dosen)
    return DosenResponse.model_validate(dosen)


@router.put(
    "/{dosen_id}",
    response_model=DosenResponse,
    summary="Update data dosen",
)
def update_dosen(
    dosen_id: int,
    data: DosenUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mengupdate data dosen berdasarkan ID."""
    dosen = db.query(Dosen).filter(Dosen.id == dosen_id).first()
    if not dosen:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dosen dengan ID {dosen_id} tidak ditemukan",
        )

    # Check duplicate NIDN if updating
    if data.nidn and data.nidn != dosen.nidn:
        existing = db.query(Dosen).filter(Dosen.nidn == data.nidn).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"NIDN {data.nidn} sudah terdaftar",
            )

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(dosen, key, value)

    db.commit()
    db.refresh(dosen)
    return DosenResponse.model_validate(dosen)


@router.delete(
    "/{dosen_id}",
    response_model=MessageResponse,
    summary="Hapus dosen",
)
def delete_dosen(
    dosen_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menghapus data dosen berdasarkan ID."""
    dosen = db.query(Dosen).filter(Dosen.id == dosen_id).first()
    if not dosen:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Dosen dengan ID {dosen_id} tidak ditemukan",
        )

    db.delete(dosen)
    db.commit()
    return MessageResponse(
        message="Dosen berhasil dihapus",
        detail=f"Dosen {dosen.nama} (NIDN: {dosen.nidn}) telah dihapus",
    )
