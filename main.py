"""Biblioteca personal - versión MariaDB + SQLAlchemy (ORM)."""
import sys
from functools import wraps

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

import database
from database import session_scope
from models import ESTADOS, Libro


# ---------------------------------------------------------------- utilidades
def con_manejo_errores(func):
    """Captura los errores comunes de base de datos sin cerrar el programa."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except IntegrityError as exc:
            print(f"❌ Error de integridad: ya existe un libro con ese título y autor "
                  f"o algún dato no es válido.\n   Detalle: {exc.orig}")
        except OperationalError as exc:
            print(f"❌ Se perdió la conexión con MariaDB.\n   Detalle: {exc.orig}")
        except SQLAlchemyError as exc:
            print(f"❌ Error de base de datos ({exc.__class__.__name__}): {exc}")

    return wrapper


def pedir_texto(mensaje, max_len, actual=None):
    """Pide un texto obligatorio. Si hay valor actual, Enter lo conserva."""
    while True:
        sufijo = f" [{actual}]" if actual is not None else ""
        valor = input(f"{mensaje}{sufijo}: ").strip()
        if not valor:
            if actual is not None:
                return actual
            print("⚠ Este campo es obligatorio.")
            continue
        if len(valor) > max_len:
            print(f"⚠ Máximo {max_len} caracteres.")
            continue
        return valor


def pedir_estado(actual=None):
    print("Estado de lectura:")
    for i, estado in enumerate(ESTADOS, 1):
        print(f"  {i}. {estado}")
    while True:
        sufijo = f" [{actual}]" if actual else ""
        op = input(f"Elige una opción{sufijo}: ").strip()
        if not op and actual:
            return actual
        if op.isdigit() and 1 <= int(op) <= len(ESTADOS):
            return ESTADOS[int(op) - 1]
        print("⚠ Opción no válida.")


def pedir_id(mensaje="ID del libro"):
    valor = input(f"{mensaje}: ").strip()
    if not valor.isdigit():
        print("⚠ El ID debe ser un número entero.")
        return None
    return int(valor)


def imprimir_libros(libros):
    if not libros:
        print("📭 No se encontraron libros.")
        return
    print(f"\n{'ID':<5}{'Título':<35}{'Autor':<25}{'Género':<18}{'Estado':<10}")
    print("-" * 93)
    for l in libros:
        print(f"{l.id:<5}{l.titulo[:33]:<35}{l.autor[:23]:<25}{l.genero[:16]:<18}{l.estado:<10}")
    print(f"\nTotal: {len(libros)} libro(s)")


# ------------------------------------------------------------- funcionalidades
@con_manejo_errores
def agregar_libro():
    print("\n--- Agregar libro ---")
    libro = Libro(
        titulo=pedir_texto("Título", 200),
        autor=pedir_texto("Autor", 150),
        genero=pedir_texto("Género", 100),
        estado=pedir_estado(),
    )
    with session_scope() as session:
        session.add(libro)
    print(f"✅ Libro agregado con ID {libro.id}.")


@con_manejo_errores
def actualizar_libro():
    print("\n--- Actualizar libro ---")
    libro_id = pedir_id()
    if libro_id is None:
        return
    with session_scope() as session:
        libro = session.get(Libro, libro_id)
        if libro is None:
            print("⚠ No existe un libro con ese ID.")
            return
        print("Presiona Enter para conservar el valor actual.")
        libro.titulo = pedir_texto("Título", 200, libro.titulo)
        libro.autor = pedir_texto("Autor", 150, libro.autor)
        libro.genero = pedir_texto("Género", 100, libro.genero)
        libro.estado = pedir_estado(libro.estado)
    print("✅ Libro actualizado.")


@con_manejo_errores
def eliminar_libro():
    print("\n--- Eliminar libro ---")
    libro_id = pedir_id()
    if libro_id is None:
        return
    with session_scope() as session:
        libro = session.get(Libro, libro_id)
        if libro is None:
            print("⚠ No existe un libro con ese ID.")
            return
        confirma = input(f"¿Eliminar '{libro.titulo}' de {libro.autor}? (s/n): ").strip().lower()
        if confirma != "s":
            print("Operación cancelada.")
            return
        session.delete(libro)
    print("🗑️  Libro eliminado.")


@con_manejo_errores
def listar_libros():
    print("\n--- Listado de libros ---")
    with session_scope() as session:
        libros = session.scalars(select(Libro).order_by(Libro.titulo)).all()
        imprimir_libros(libros)


@con_manejo_errores
def buscar_libros():
    print("\n--- Buscar libros ---")
    print("Buscar por:  1. Título   2. Autor   3. Género")
    campos = {"1": Libro.titulo, "2": Libro.autor, "3": Libro.genero}
    columna = campos.get(input("Opción: ").strip())
    if columna is None:
        print("⚠ Opción no válida.")
        return
    termino = pedir_texto("Texto a buscar", 200)
    with session_scope() as session:
        consulta = (
            select(Libro)
            .where(columna.icontains(termino, autoescape=True))
            .order_by(Libro.titulo)
        )
        imprimir_libros(session.scalars(consulta).all())


def salir():
    print("👋 ¡Hasta pronto!")
    return True


# ------------------------------------------------------------------- programa
MENU = """
===== BIBLIOTECA PERSONAL =====
1. Agregar nuevo libro
2. Actualizar información de un libro
3. Eliminar libro
4. Ver listado de libros
5. Buscar libros
6. Salir
"""

ACCIONES = {
    "1": agregar_libro,
    "2": actualizar_libro,
    "3": eliminar_libro,
    "4": listar_libros,
    "5": buscar_libros,
    "6": salir,
}


def main() -> int:
    try:
        database.inicializar()
    except OperationalError as exc:
        print("❌ No se pudo conectar a MariaDB. Revisa que el servicio esté activo y "
              "que los datos de tu archivo .env sean correctos.")
        print(f"   Detalle: {exc.orig}")
        return 1
    except ValueError:
        print("❌ DB_PORT en el archivo .env debe ser un número.")
        return 1
    except SQLAlchemyError as exc:
        print(f"❌ Error al inicializar la base de datos: {exc}")
        return 1

    try:
        while True:
            print(MENU)
            accion = ACCIONES.get(input("Elige una opción: ").strip())
            if accion is None:
                print("⚠ Opción no válida.")
            elif accion():  # solo 'salir' devuelve True
                break
    except (KeyboardInterrupt, EOFError):
        print("\n👋 Programa terminado.")
    finally:
        if database.engine is not None:
            database.engine.dispose()
    return 0


if __name__ == "__main__":
    sys.exit(main())
