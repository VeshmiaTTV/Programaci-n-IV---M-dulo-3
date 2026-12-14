"""Modelos ORM de la aplicación."""
from sqlalchemy import CheckConstraint, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

ESTADOS = ("Pendiente", "Leyendo", "Leído")


class Libro(Base):
    __tablename__ = "libros"
    __table_args__ = (
        UniqueConstraint("titulo", "autor", name="uq_libros_titulo_autor"),
        CheckConstraint(
            "estado IN (" + ", ".join(f"'{e}'" for e in ESTADOS) + ")",
            name="ck_libros_estado",
        ),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4"},
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False)
    autor: Mapped[str] = mapped_column(String(150), nullable=False)
    genero: Mapped[str] = mapped_column(String(100), nullable=False)
    estado: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Pendiente", server_default="Pendiente"
    )

    def __repr__(self) -> str:
        return f"<Libro id={self.id} titulo={self.titulo!r} autor={self.autor!r}>"
