"""
Pydantic schemas for request/response validation.
Organized by entity: Auth, Mahasiswa, Dosen, MataKuliah, Nilai.
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


# ==================== ENUMS ====================

class RoleEnum(str, Enum):
    admin = "admin"
    dosen = "dosen"
    mahasiswa = "mahasiswa"


class StatusMahasiswaEnum(str, Enum):
    aktif = "Aktif"
    tidak_aktif = "Tidak Aktif"
    cuti = "Cuti"
    lulus = "Lulus"


class StatusDosenEnum(str, Enum):
    dosen_tetap = "Dosen Tetap"
    dosen_tidak_tetap = "Dosen Tidak Tetap"
    dosen_luar_biasa = "Dosen Luar Biasa"


# ==================== AUTH ====================

class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)
    role: RoleEnum


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    username: str
    role: RoleEnum
    nama: Optional[str] = None

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


# ==================== MAHASISWA ====================

class MahasiswaCreate(BaseModel):
    nim: str = Field(..., min_length=1, max_length=20, examples=["2026040101"])
    nama: str = Field(..., min_length=1, max_length=100, examples=["Ahmad Syarif"])
    program_studi: str = Field(
        ..., min_length=1, max_length=100, examples=["Teknik Informatika"]
    )
    angkatan: int = Field(..., ge=2000, le=2100, examples=[2026])
    status: StatusMahasiswaEnum = StatusMahasiswaEnum.aktif
    username: Optional[str] = Field(None, min_length=1, max_length=50)
    password: Optional[str] = Field(None, min_length=1)


class MahasiswaUpdate(BaseModel):
    nim: Optional[str] = Field(None, min_length=1, max_length=20)
    nama: Optional[str] = Field(None, min_length=1, max_length=100)
    program_studi: Optional[str] = Field(None, min_length=1, max_length=100)
    angkatan: Optional[int] = Field(None, ge=2000, le=2100)
    status: Optional[StatusMahasiswaEnum] = None
    username: Optional[str] = Field(None, min_length=1, max_length=50)
    password: Optional[str] = Field(None, min_length=1)


class MahasiswaResponse(BaseModel):
    id: int
    nim: str
    nama: str
    program_studi: str
    angkatan: int
    status: StatusMahasiswaEnum
    username: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== DOSEN ====================

class DosenCreate(BaseModel):
    nidn: str = Field(..., min_length=1, max_length=20, examples=["0012345678"])
    nama: str = Field(
        ..., min_length=1, max_length=100, examples=["Dr. Jonas Schmedtmann"]
    )
    status_dosen: StatusDosenEnum = StatusDosenEnum.dosen_tetap
    jabatan: Optional[str] = Field(None, max_length=100, examples=["Lektor Kepala"])
    keahlian: Optional[str] = Field(
        None, max_length=200, examples=["Web Architecture"]
    )
    username: Optional[str] = Field(None, min_length=1, max_length=50)
    password: Optional[str] = Field(None, min_length=1)


class DosenUpdate(BaseModel):
    nidn: Optional[str] = Field(None, min_length=1, max_length=20)
    nama: Optional[str] = Field(None, min_length=1, max_length=100)
    status_dosen: Optional[StatusDosenEnum] = None
    jabatan: Optional[str] = Field(None, max_length=100)
    keahlian: Optional[str] = Field(None, max_length=200)
    username: Optional[str] = Field(None, min_length=1, max_length=50)
    password: Optional[str] = Field(None, min_length=1)


class DosenResponse(BaseModel):
    id: int
    nidn: str
    nama: str
    status_dosen: StatusDosenEnum
    jabatan: Optional[str] = None
    keahlian: Optional[str] = None
    username: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== MATA KULIAH ====================

class MataKuliahCreate(BaseModel):
    kode_mk: str = Field(..., min_length=1, max_length=20, examples=["IF101"])
    nama_mk: str = Field(
        ..., min_length=1, max_length=100, examples=["Pemrograman Web"]
    )
    sks: int = Field(..., ge=1, le=6, examples=[3])
    dosen_id: Optional[int] = None


class MataKuliahUpdate(BaseModel):
    kode_mk: Optional[str] = Field(None, min_length=1, max_length=20)
    nama_mk: Optional[str] = Field(None, min_length=1, max_length=100)
    sks: Optional[int] = Field(None, ge=1, le=6)
    dosen_id: Optional[int] = None


class MataKuliahResponse(BaseModel):
    id: int
    kode_mk: str
    nama_mk: str
    sks: int
    dosen_id: Optional[int] = None
    dosen_pengampu: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== NILAI ====================

class NilaiCreate(BaseModel):
    mahasiswa_id: int = Field(..., examples=[1])
    mata_kuliah_id: int = Field(..., examples=[1])
    nilai_angka: float = Field(..., ge=0, le=100, examples=[85.5])
    nilai_huruf: str = Field(..., min_length=1, max_length=2, examples=["A"])


class NilaiUpdate(BaseModel):
    mahasiswa_id: Optional[int] = None
    mata_kuliah_id: Optional[int] = None
    nilai_angka: Optional[float] = Field(None, ge=0, le=100)
    nilai_huruf: Optional[str] = Field(None, min_length=1, max_length=2)


class NilaiResponse(BaseModel):
    id: int
    mahasiswa_id: int
    mata_kuliah_id: int
    nilai_angka: float
    nilai_huruf: str
    nama_mahasiswa: Optional[str] = None
    nama_mata_kuliah: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ==================== DASHBOARD ====================

class DashboardResponse(BaseModel):
    total_mahasiswa: int
    total_dosen: int
    total_mata_kuliah: int
    total_nilai: int


# ==================== GENERIC ====================

class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None
