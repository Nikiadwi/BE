"""
Mata Kuliah (Course) router.
CRUD operations for managing course data.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List

from database import get_db
from models import MataKuliah, Dosen, User
from schemas import (
    MataKuliahCreate,
    MataKuliahUpdate,
    MataKuliahResponse,
    MessageResponse,
)
from auth import get_current_user

router = APIRouter(prefix="/api/matakuliah", tags=["Mata Kuliah"])


def _to_response(mk: MataKuliah) -> MataKuliahResponse:
    """Convert MataKuliah ORM object to response with dosen name."""
    return MataKuliahResponse(
        id=mk.id,
        kode_mk=mk.kode_mk,
        nama_mk=mk.nama_mk,
        sks=mk.sks,
        dosen_id=mk.dosen_id,
        dosen_pengampu=mk.dosen.nama if mk.dosen else None,
        created_at=mk.created_at,
        updated_at=mk.updated_at,
    )


@router.get(
    "",
    response_model=List[MataKuliahResponse],
    summary="List semua mata kuliah",
)
def get_all_matakuliah(
    skip: int = 0,
    limit: int = 100,
    search: str = None,
    db: Session = Depends(get_db),
):
    """Mendapatkan daftar semua mata kuliah dengan pagination dan pencarian."""
    query = db.query(MataKuliah).options(joinedload(MataKuliah.dosen))
    if search:
        query = query.filter(
            (MataKuliah.nama_mk.ilike(f"%{search}%"))
            | (MataKuliah.kode_mk.ilike(f"%{search}%"))
        )
    matakuliah_list = (
        query.order_by(MataKuliah.id.desc()).offset(skip).limit(limit).all()
    )
    return [_to_response(mk) for mk in matakuliah_list]


@router.get(
    "/{mk_id}",
    response_model=MataKuliahResponse,
    summary="Detail mata kuliah",
)
def get_matakuliah(mk_id: int, db: Session = Depends(get_db)):
    """Mendapatkan detail mata kuliah berdasarkan ID."""
    mk = (
        db.query(MataKuliah)
        .options(joinedload(MataKuliah.dosen))
        .filter(MataKuliah.id == mk_id)
        .first()
    )
    if not mk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mata kuliah dengan ID {mk_id} tidak ditemukan",
        )
    return _to_response(mk)


@router.post(
    "",
    response_model=MataKuliahResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tambah mata kuliah baru",
)
def create_matakuliah(
    data: MataKuliahCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menambahkan data mata kuliah baru."""
    # Check duplicate kode_mk
    existing = (
        db.query(MataKuliah).filter(MataKuliah.kode_mk == data.kode_mk).first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Kode MK {data.kode_mk} sudah terdaftar",
        )

    # Validate dosen_id if provided
    if data.dosen_id:
        dosen = db.query(Dosen).filter(Dosen.id == data.dosen_id).first()
        if not dosen:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Dosen dengan ID {data.dosen_id} tidak ditemukan",
            )

    mk = MataKuliah(**data.model_dump())
    db.add(mk)
    db.commit()
    db.refresh(mk)

    # Reload with relationship
    mk = (
        db.query(MataKuliah)
        .options(joinedload(MataKuliah.dosen))
        .filter(MataKuliah.id == mk.id)
        .first()
    )
    return _to_response(mk)


@router.put(
    "/{mk_id}",
    response_model=MataKuliahResponse,
    summary="Update data mata kuliah",
)
def update_matakuliah(
    mk_id: int,
    data: MataKuliahUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mengupdate data mata kuliah berdasarkan ID."""
    mk = db.query(MataKuliah).filter(MataKuliah.id == mk_id).first()
    if not mk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mata kuliah dengan ID {mk_id} tidak ditemukan",
        )

    # Check duplicate kode_mk if updating
    if data.kode_mk and data.kode_mk != mk.kode_mk:
        existing = (
            db.query(MataKuliah)
            .filter(MataKuliah.kode_mk == data.kode_mk)
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Kode MK {data.kode_mk} sudah terdaftar",
            )

    # Validate dosen_id if provided
    if data.dosen_id is not None:
        if data.dosen_id:
            dosen = db.query(Dosen).filter(Dosen.id == data.dosen_id).first()
            if not dosen:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Dosen dengan ID {data.dosen_id} tidak ditemukan",
                )

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(mk, key, value)

    db.commit()
    db.refresh(mk)

    # Reload with relationship
    mk = (
        db.query(MataKuliah)
        .options(joinedload(MataKuliah.dosen))
        .filter(MataKuliah.id == mk.id)
        .first()
    )
    return _to_response(mk)


@router.delete(
    "/{mk_id}",
    response_model=MessageResponse,
    summary="Hapus mata kuliah",
)
def delete_matakuliah(
    mk_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menghapus data mata kuliah berdasarkan ID."""
    mk = db.query(MataKuliah).filter(MataKuliah.id == mk_id).first()
    if not mk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mata kuliah dengan ID {mk_id} tidak ditemukan",
        )

    db.delete(mk)
    db.commit()
    return MessageResponse(
        message="Mata kuliah berhasil dihapus",
        detail=f"Mata kuliah {mk.nama_mk} (Kode: {mk.kode_mk}) telah dihapus",
    )
