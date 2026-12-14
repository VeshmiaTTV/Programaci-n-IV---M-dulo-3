# 📚 Biblioteca Personal (MariaDB + SQLAlchemy)

Aplicación de consola para gestionar una biblioteca personal. Usa **MariaDB** como base de datos y **SQLAlchemy 2.0** como ORM (driver: PyMySQL).

## Funcionalidades
1. Agregar libro (título, autor, género, estado de lectura)
2. Actualizar libro
3. Eliminar libro
4. Ver listado
5. Buscar por título, autor o género
6. Salir

## Estructura
```
biblioteca/
├── main.py            # Menú y lógica de la aplicación
├── models.py          # Modelo ORM (Libro)
├── database.py        # Conexión, sesiones y creación de tablas
├── schema.sql         # Script SQL manual (opcional)
├── requirements.txt
├── .env.example       # Plantilla de configuración
└── README.md
```

## 1. Instalar MariaDB

**Ubuntu / Debian**
```bash
sudo apt update
sudo apt install mariadb-server
sudo systemctl enable --now mariadb
sudo mariadb-secure-installation
```

**macOS (Homebrew)**
```bash
brew install mariadb
brew services start mariadb
```

**Windows**
1. Descarga el instalador MSI desde <https://mariadb.org/download/>.
2. Durante la instalación define la contraseña del usuario `root` y deja el puerto `3306`.
3. Abre **HeidiSQL** o la consola "MariaDB Command Prompt" para ejecutar los comandos del paso 2.

**Alternativa con Docker (cualquier sistema)**
```bash
docker run -d --name mariadb -p 3306:3306 \
  -e MARIADB_ROOT_PASSWORD=root_pass \
  -e MARIADB_DATABASE=biblioteca \
  -e MARIADB_USER=biblioteca_user \
  -e MARIADB_PASSWORD=cambia_esta_clave \
  mariadb:11
```
Con Docker, el paso 2 ya queda hecho; solo falta (opcionalmente) crear la tabla.

## 2. Crear la base de datos, el usuario y la tabla

Entra a la consola de MariaDB:
```bash
sudo mariadb -u root -p      # Linux/macOS (en Windows: mariadb -u root -p)
```

Ejecuta:
```sql
CREATE DATABASE IF NOT EXISTS biblioteca
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'biblioteca_user'@'localhost' IDENTIFIED BY 'cambia_esta_clave';
GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca_user'@'localhost';
FLUSH PRIVILEGES;
```

**Tabla:** la aplicación la crea automáticamente al iniciar (`Base.metadata.create_all`). Si prefieres crearla a mano, ejecuta todo el script:
```bash
mariadb -u root -p < schema.sql
```

Estructura de la tabla `libros`:

| Columna | Tipo         | Restricciones                                   |
|---------|--------------|-------------------------------------------------|
| id      | INT          | PK, AUTO_INCREMENT                              |
| titulo  | VARCHAR(200) | NOT NULL                                        |
| autor   | VARCHAR(150) | NOT NULL                                        |
| genero  | VARCHAR(100) | NOT NULL                                        |
| estado  | VARCHAR(20)  | NOT NULL, solo `Pendiente`, `Leyendo` o `Leído` |

Además hay una restricción `UNIQUE (titulo, autor)` para evitar duplicados.

## 3. Instalar dependencias de Python (3.10+)

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Configurar la cadena de conexión

Copia la plantilla y edítala:
```bash
cp .env.example .env            # Windows: copy .env.example .env
```

```ini
DB_HOST=localhost
DB_PORT=3306
DB_NAME=biblioteca
DB_USER=biblioteca_user
DB_PASSWORD=cambia_esta_clave
```

Con estos valores, `database.py` construye la cadena de conexión equivalente a:
```
mariadb+pymysql://biblioteca_user:cambia_esta_clave@localhost:3306/biblioteca?charset=utf8mb4
```
> No subas el archivo `.env` a Git (agrégalo a `.gitignore`).

## 5. Ejecutar la aplicación

```bash
python main.py
```

## Manejo de errores

| Situación                                  | Comportamiento                                              |
|--------------------------------------------|-------------------------------------------------------------|
| MariaDB apagada / credenciales incorrectas | Mensaje claro al iniciar y el programa termina (código 1)   |
| Conexión perdida durante el uso            | Mensaje de error; el menú sigue disponible                  |
| Libro duplicado (título + autor)           | `IntegrityError` capturado; se revierte la transacción      |
| Otros errores de SQLAlchemy                | Mensaje genérico con el tipo de error; no se cierra la app  |

## Problemas frecuentes
- **`Access denied for user`**: revisa usuario/contraseña en `.env` y que hayas ejecutado el `GRANT`.
- **`Can't connect to MySQL server`**: verifica que el servicio esté activo (`sudo systemctl status mariadb`) y el puerto sea el correcto.
- **`Unknown database 'biblioteca'`**: ejecuta el `CREATE DATABASE` del paso 2.
