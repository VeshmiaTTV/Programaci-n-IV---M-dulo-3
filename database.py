"""Configuración de la conexión a MariaDB con SQLAlchemy."""
import os
from contextlib import contextmanager

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()  # Carga las variables del archivo .env (si existe)


class Base(DeclarativeBase):
    """Clase base de todos los modelos ORM."""


SessionLocal = sessionmaker(autoflush=False, expire_on_commit=False)
engine = None


def construir_url() -> URL:
    """Arma la cadena de conexión a partir de variables de entorno.

    Se usa URL.create para que caracteres especiales en la contraseña
    (@, :, /, etc.) no rompan la cadena de conexión.
    """
    return URL.create(
        drivername="mariadb+pymysql",
        username=os.getenv("DB_USER", "biblioteca_user"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "biblioteca"),
        query={"charset": "utf8mb4"},
    )


def inicializar() -> None:
    """Crea el engine, verifica la conexión y crea las tablas si no existen.

    Lanza sqlalchemy.exc.OperationalError si no se puede conectar.
    """
    global engine
    import models  # noqa: F401  (registra los modelos en Base.metadata)

    engine = create_engine(construir_url(), pool_pre_ping=True)
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))  # Prueba de conexión
    Base.metadata.create_all(engine)
    SessionLocal.configure(bind=engine)


@contextmanager
def session_scope():
    """Sesión transaccional: confirma al terminar o revierte ante errores."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
