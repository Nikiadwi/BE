"""
Nilai (Grade) router.
CRUD operations for managing student grades.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List

from database import get_db
from models import Nilai, Mahasiswa, MataKuliah, User
from schemas import (
    NilaiCreate,
    NilaiUpdate,
    NilaiResponse,
    MessageResponse,
)
from auth import get_current_user

router = APIRouter(prefix="/api/nilai", tags=["Nilai"])


def _to_response(nilai: Nilai) -> NilaiResponse:
    """Convert Nilai ORM object to response with mahasiswa and matakuliah names."""
    return NilaiResponse(
        id=nilai.id,
        mahasiswa_id=nilai.mahasiswa_id,
        mata_kuliah_id=nilai.mata_kuliah_id,
        nilai_angka=nilai.nilai_angka,
        nilai_huruf=nilai.nilai_huruf,
        nama_mahasiswa=nilai.mahasiswa.nama if nilai.mahasiswa else None,
        nama_mata_kuliah=nilai.mata_kuliah.nama_mk if nilai.mata_kuliah else None,
        created_at=nilai.created_at,
        updated_at=nilai.updated_at,
    )


@router.get(
    "",
    response_model=List[NilaiResponse],
    summary="List semua nilai",
)
def get_all_nilai(
    skip: int = 0,
    limit: int = 100,
    mahasiswa_id: int = None,
    mata_kuliah_id: int = None,
    db: Session = Depends(get_db),
):
    """
    Mendapatkan daftar semua nilai dengan pagination.
    Bisa difilter berdasarkan mahasiswa_id atau mata_kuliah_id.
    """
    query = db.query(Nilai).options(
        joinedload(Nilai.mahasiswa), joinedload(Nilai.mata_kuliah)
    )
    if mahasiswa_id:
        query = query.filter(Nilai.mahasiswa_id == mahasiswa_id)
    if mata_kuliah_id:
        query = query.filter(Nilai.mata_kuliah_id == mata_kuliah_id)

    nilai_list = query.order_by(Nilai.id.desc()).offset(skip).limit(limit).all()
    return [_to_response(n) for n in nilai_list]


@router.get(
    "/{nilai_id}",
    response_model=NilaiResponse,
    summary="Detail nilai",
)
def get_nilai(nilai_id: int, db: Session = Depends(get_db)):
    """Mendapatkan detail nilai berdasarkan ID."""
    nilai = (
        db.query(Nilai)
        .options(joinedload(Nilai.mahasiswa), joinedload(Nilai.mata_kuliah))
        .filter(Nilai.id == nilai_id)
        .first()
    )
    if not nilai:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nilai dengan ID {nilai_id} tidak ditemukan",
        )
    return _to_response(nilai)


@router.post(
    "",
    response_model=NilaiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Tambah nilai baru",
)
def create_nilai(
    data: NilaiCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menambahkan data nilai baru."""
    # Validate mahasiswa exists
    mahasiswa = (
        db.query(Mahasiswa)
        .filter(Mahasiswa.id == data.mahasiswa_id)
        .first()
    )
    if not mahasiswa:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mahasiswa dengan ID {data.mahasiswa_id} tidak ditemukan",
        )

    # Validate mata_kuliah exists
    mk = (
        db.query(MataKuliah)
        .filter(MataKuliah.id == data.mata_kuliah_id)
        .first()
    )
    if not mk:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mata kuliah dengan ID {data.mata_kuliah_id} tidak ditemukan",
        )

    # Check if grade already exists for this student-course combination
    existing = (
        db.query(Nilai)
        .filter(
            Nilai.mahasiswa_id == data.mahasiswa_id,
            Nilai.mata_kuliah_id == data.mata_kuliah_id,
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nilai untuk mahasiswa dan mata kuliah ini sudah ada. Gunakan update.",
        )

    nilai = Nilai(**data.model_dump())
    db.add(nilai)
    db.commit()
    db.refresh(nilai)

    # Reload with relationships
    nilai = (
        db.query(Nilai)
        .options(joinedload(Nilai.mahasiswa), joinedload(Nilai.mata_kuliah))
        .filter(Nilai.id == nilai.id)
        .first()
    )
    return _to_response(nilai)


@router.put(
    "/{nilai_id}",
    response_model=NilaiResponse,
    summary="Update data nilai",
)
def update_nilai(
    nilai_id: int,
    data: NilaiUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mengupdate data nilai berdasarkan ID."""
    nilai = db.query(Nilai).filter(Nilai.id == nilai_id).first()
    if not nilai:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nilai dengan ID {nilai_id} tidak ditemukan",
        )

    # Validate mahasiswa if updating
    if data.mahasiswa_id is not None:
        mahasiswa = (
            db.query(Mahasiswa)
            .filter(Mahasiswa.id == data.mahasiswa_id)
            .first()
        )
        if not mahasiswa:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Mahasiswa dengan ID {data.mahasiswa_id} tidak ditemukan",
            )

    # Validate mata_kuliah if updating
    if data.mata_kuliah_id is not None:
        mk = (
            db.query(MataKuliah)
            .filter(MataKuliah.id == data.mata_kuliah_id)
            .first()
        )
        if not mk:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Mata kuliah dengan ID {data.mata_kuliah_id} tidak ditemukan",
            )

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(nilai, key, value)

    db.commit()
    db.refresh(nilai)

    # Reload with relationships
    nilai = (
        db.query(Nilai)
        .options(joinedload(Nilai.mahasiswa), joinedload(Nilai.mata_kuliah))
        .filter(Nilai.id == nilai.id)
        .first()
    )
    return _to_response(nilai)


@router.delete(
    "/{nilai_id}",
    response_model=MessageResponse,
    summary="Hapus nilai",
)
def delete_nilai(
    nilai_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Menghapus data nilai berdasarkan ID."""
    nilai = (
        db.query(Nilai)
        .options(joinedload(Nilai.mahasiswa), joinedload(Nilai.mata_kuliah))
        .filter(Nilai.id == nilai_id)
        .first()
    )
    if not nilai:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Nilai dengan ID {nilai_id} tidak ditemukan",
        )

    nama_mhs = nilai.mahasiswa.nama if nilai.mahasiswa else "Unknown"
    nama_mk = nilai.mata_kuliah.nama_mk if nilai.mata_kuliah else "Unknown"

    db.delete(nilai)
    db.commit()
    return MessageResponse(
        message="Nilai berhasil dihapus",
        detail=f"Nilai {nama_mhs} - {nama_mk} telah dihapus",
    )
