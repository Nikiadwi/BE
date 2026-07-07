# SIMANTEP API - Backend FastAPI

Sistem Informasi Manajemen Terintegrasi (SIMANTEP) - Backend API untuk mengelola data akademik perguruan tinggi.

## Studi Kasus

Aplikasi sistem informasi untuk mempermudah proses input dan pengelolaan nilai mahasiswa di perguruan tinggi.

## Tech Stack

- **Framework**: FastAPI (Python)
- **Database**: MySQL
- **ORM**: SQLAlchemy
- **Authentication**: JWT (JSON Web Token)
- **Password Hashing**: bcrypt

## Fitur

- 🔐 **Autentikasi** - Login dengan role (Admin, Dosen, Mahasiswa) + JWT
- 👨‍🎓 **Kelola Mahasiswa** - CRUD data mahasiswa (NIM, Nama, Program Studi, Angkatan)
- 👨‍🏫 **Kelola Dosen** - CRUD data dosen (NIDN, Nama, Jabatan, Keahlian)
- 📚 **Kelola Mata Kuliah** - CRUD data mata kuliah (Kode MK, SKS, Dosen Pengampu)
- 📝 **Kelola Nilai** - CRUD data nilai (Nilai Angka, Nilai Huruf)
- 📊 **Dashboard** - Statistik total mahasiswa, dosen, mata kuliah

## Instalasi

### Prerequisites
- Python 3.10+
- MySQL Server (Laragon)

### Setup

1. Clone repository:
```bash
git clone https://github.com/Nikiadwi/BE.git
cd BE
git checkout backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Konfigurasi database (buat file `.env`):
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=simantep_db

SECRET_KEY=simantep-secret-key-2026-very-secure
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

4. Jalankan server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

5. Akses API dokumentasi:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Default Login

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |

## API Endpoints

### Authentication
| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| POST | `/api/auth/login` | Login pengguna |
| GET | `/api/auth/me` | Info user saat ini |
| POST | `/api/auth/seed` | Buat akun admin default |

### Dashboard
| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/dashboard` | Statistik dashboard |

### Mahasiswa
| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/mahasiswa` | List semua mahasiswa |
| GET | `/api/mahasiswa/{id}` | Detail mahasiswa |
| POST | `/api/mahasiswa` | Tambah mahasiswa |
| PUT | `/api/mahasiswa/{id}` | Update mahasiswa |
| DELETE | `/api/mahasiswa/{id}` | Hapus mahasiswa |

### Dosen
| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/dosen` | List semua dosen |
| GET | `/api/dosen/{id}` | Detail dosen |
| POST | `/api/dosen` | Tambah dosen |
| PUT | `/api/dosen/{id}` | Update dosen |
| DELETE | `/api/dosen/{id}` | Hapus dosen |

### Mata Kuliah
| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/matakuliah` | List semua mata kuliah |
| GET | `/api/matakuliah/{id}` | Detail mata kuliah |
| POST | `/api/matakuliah` | Tambah mata kuliah |
| PUT | `/api/matakuliah/{id}` | Update mata kuliah |
| DELETE | `/api/matakuliah/{id}` | Hapus mata kuliah |

### Nilai
| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/nilai` | List semua nilai |
| GET | `/api/nilai/{id}` | Detail nilai |
| POST | `/api/nilai` | Tambah nilai |
| PUT | `/api/nilai/{id}` | Update nilai |
| DELETE | `/api/nilai/{id}` | Hapus nilai |

## Struktur Proyek

```
backend/
├── main.py                    # Entry point FastAPI
├── database.py                # Koneksi database
├── models.py                  # SQLAlchemy models
├── schemas.py                 # Pydantic schemas
├── auth.py                    # JWT authentication
├── requirements.txt           # Dependencies
├── .env                       # Environment variables
├── .gitignore                 # Git ignore
├── README.md                  # Dokumentasi
└── routers/
    ├── __init__.py
    ├── auth_router.py         # Auth endpoints
    ├── mahasiswa_router.py    # Mahasiswa CRUD
    ├── dosen_router.py        # Dosen CRUD
    ├── matakuliah_router.py   # Mata Kuliah CRUD
    └── nilai_router.py        # Nilai CRUD
```

## Dibuat Untuk

Tugas Studi Kasus - Layanan Web
