"""
SIMANTEP - Sistem Informasi Manajemen Terintegrasi
Backend API menggunakan FastAPI

Studi Kasus: Sistem Informasi Penilaian Mahasiswa
Perguruan Tinggi
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from database import Base, engine, get_db, create_database_if_not_exists, check_and_update_schema
from models import Mahasiswa, Dosen, MataKuliah, Nilai, User, RoleEnum
from schemas import DashboardResponse
from auth import get_password_hash

# Import routers
from routers import auth_router, mahasiswa_router, dosen_router, matakuliah_router, nilai_router

# Create database if not exists
try:
    create_database_if_not_exists()
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("[OK] All tables created successfully.")
    # Run dynamic schema updates
    check_and_update_schema()
except Exception as e:
    print(f"[WARNING] Database not available: {e}")
    print("[INFO] Server will start but database features won't work until MySQL is running.")

# Initialize FastAPI app
app = FastAPI(
    title="SIMANTEP API",
    description=(
        "API Backend untuk Sistem Informasi Manajemen Terintegrasi (SIMANTEP). "
        "Mengelola data Mahasiswa, Dosen, Mata Kuliah, dan Nilai."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware - allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router.router)
app.include_router(mahasiswa_router.router)
app.include_router(dosen_router.router)
app.include_router(matakuliah_router.router)
app.include_router(nilai_router.router)


@app.on_event("startup")
def startup_event():
    """Seed default admin user and sample data on startup."""
    db = next(get_db())
    try:
        # Create default admin if not exists
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role=RoleEnum.admin,
                nama="Administrator",
            )
            db.add(admin)
            db.commit()
            print("[OK] Default admin created (username: admin, password: admin123)")

        # Seed sample data if empty
        if db.query(Mahasiswa).count() == 0:
            sample_mahasiswa = Mahasiswa(
                nim="2026040101",
                nama="Ahmad Syarif",
                program_studi="Teknik Informatika",
                angkatan=2026,
                status="Aktif",
            )
            db.add(sample_mahasiswa)
            db.commit()
            print("[OK] Sample mahasiswa data created")

        if db.query(Dosen).count() == 0:
            sample_dosen = Dosen(
                nidn="0012345678",
                nama="Dr. Jonas Schmedtmann",
                status_dosen="Dosen Tetap",
                jabatan="Lektor Kepala",
                keahlian="Web Architecture",
            )
            db.add(sample_dosen)
            db.commit()
            print("[OK] Sample dosen data created")

        if db.query(MataKuliah).count() == 0:
            # Get the first dosen
            dosen = db.query(Dosen).first()
            sample_mk = MataKuliah(
                kode_mk="IF101",
                nama_mk="Pemrograman Web",
                sks=3,
                dosen_id=dosen.id if dosen else None,
            )
            db.add(sample_mk)
            db.commit()
            print("[OK] Sample mata kuliah data created")

    except Exception as e:
        print(f"[WARNING] Seed error (non-critical): {e}")
        db.rollback()
    finally:
        db.close()


@app.get("/", tags=["Root"])
def root():
    """Root endpoint - API info."""
    return {
        "nama": "SIMANTEP API",
        "versi": "1.0.0",
        "deskripsi": "Sistem Informasi Manajemen Terintegrasi - Backend API",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get(
    "/api/dashboard",
    response_model=DashboardResponse,
    tags=["Dashboard"],
    summary="Dashboard statistik",
)
def get_dashboard(db: Session = Depends(get_db)):
    """
    Mendapatkan statistik dashboard:
    - Total mahasiswa
    - Total dosen
    - Total mata kuliah
    - Total nilai
    """
    return DashboardResponse(
        total_mahasiswa=db.query(Mahasiswa).count(),
        total_dosen=db.query(Dosen).count(),
        total_mata_kuliah=db.query(MataKuliah).count(),
        total_nilai=db.query(Nilai).count(),
    )
