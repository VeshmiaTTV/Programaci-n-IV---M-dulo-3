-- Script manual (opcional): la aplicación también crea la tabla automáticamente.
CREATE DATABASE IF NOT EXISTS biblioteca
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'biblioteca_user'@'localhost' IDENTIFIED BY 'cambia_esta_clave';
GRANT ALL PRIVILEGES ON biblioteca.* TO 'biblioteca_user'@'localhost';
FLUSH PRIVILEGES;

USE biblioteca;

CREATE TABLE IF NOT EXISTS libros (
  id      INT AUTO_INCREMENT PRIMARY KEY,
  titulo  VARCHAR(200) NOT NULL,
  autor   VARCHAR(150) NOT NULL,
  genero  VARCHAR(100) NOT NULL,
  estado  VARCHAR(20)  NOT NULL DEFAULT 'Pendiente',
  CONSTRAINT uq_libros_titulo_autor UNIQUE (titulo, autor),
  CONSTRAINT ck_libros_estado CHECK (estado IN ('Pendiente', 'Leyendo', 'Leído'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
