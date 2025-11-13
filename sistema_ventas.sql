-- crear_bd.sql: crea la base de datos y tablas y añade producto demo
DROP DATABASE IF EXISTS sistema_ventas;
CREATE DATABASE sistema_ventas CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sistema_ventas;

CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    correo VARCHAR(150) UNIQUE,
    password VARCHAR(255) NOT NULL,
    rol ENUM('admin','cliente') DEFAULT 'cliente',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    descripcion TEXT,
    precio DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    stock INT NOT NULL DEFAULT 0,
    imagen VARCHAR(255),
    categoria VARCHAR(100),
    estado ENUM('activo','inactivo') DEFAULT 'activo',
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_usuario INT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(12,2) DEFAULT 0.00,
    metodo_pago VARCHAR(50),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE SET NULL
);

CREATE TABLE venta_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_venta INT,
    id_producto INT,
    cantidad INT DEFAULT 1,
    precio_unitario DECIMAL(10,2) DEFAULT 0.00,
    FOREIGN KEY (id_venta) REFERENCES ventas(id) ON DELETE CASCADE,
    FOREIGN KEY (id_producto) REFERENCES productos(id) ON DELETE SET NULL
);

-- Producto demo
INSERT INTO productos (nombre, descripcion, precio, stock, categoria)
VALUES ('Producto demo', 'Producto de prueba para el sistema', 10000.00, 5, 'General');



-- === MODIFICACIONES PARA V3: imagenes, ventas, procedimientos y admin ===
USE sistema_ventas;

-- agregar columnas imagen y categoria si no existen (MySQL 8+ supports ADD COLUMN IF NOT EXISTS)
ALTER TABLE productos
  ADD COLUMN IF NOT EXISTS imagen VARCHAR(255) DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS categoria VARCHAR(100) DEFAULT NULL;

-- asegurar rol en usuarios
ALTER TABLE usuarios
  MODIFY COLUMN rol ENUM('admin','cliente') NOT NULL DEFAULT 'cliente';

-- tabla ventas para registrar compras
CREATE TABLE IF NOT EXISTS ventas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT NOT NULL,
  producto_id INT NOT NULL,
  cantidad INT NOT NULL DEFAULT 1,
  fecha_compra DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
  FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
);

-- Procedimientos almacenados para productos (si no los tienes ya, se añaden)
DELIMITER $$
CREATE PROCEDURE IF NOT EXISTS sp_crear_producto(
    IN p_nombre VARCHAR(150),
    IN p_descripcion TEXT,
    IN p_precio DECIMAL(10,2),
    IN p_stock INT,
    IN p_imagen VARCHAR(255),
    IN p_categoria VARCHAR(100)
)
BEGIN
    INSERT INTO productos (nombre, descripcion, precio, stock, imagen, categoria)
    VALUES (p_nombre, p_descripcion, p_precio, p_stock, p_imagen, p_categoria);
    SELECT LAST_INSERT_ID() AS last_id;
END$$

CREATE PROCEDURE IF NOT EXISTS sp_actualizar_producto(
    IN p_id INT,
    IN p_nombre VARCHAR(150),
    IN p_descripcion TEXT,
    IN p_precio DECIMAL(10,2),
    IN p_stock INT,
    IN p_imagen VARCHAR(255),
    IN p_categoria VARCHAR(100),
    IN p_estado ENUM('activo','inactivo')
)
BEGIN
    UPDATE productos SET nombre=p_nombre, descripcion=p_descripcion, precio=p_precio, stock=p_stock, imagen=p_imagen, categoria=p_categoria, estado=p_estado
    WHERE id=p_id;
    SELECT ROW_COUNT() AS affected;
END$$

CREATE PROCEDURE IF NOT EXISTS sp_eliminar_producto(IN p_id INT)
BEGIN
    DELETE FROM productos WHERE id=p_id;
    SELECT ROW_COUNT() AS affected;
END$$

CREATE PROCEDURE IF NOT EXISTS sp_obtener_producto(IN p_id INT)
BEGIN
    SELECT * FROM productos WHERE id=p_id;
END$$

CREATE PROCEDURE IF NOT EXISTS sp_obtener_todos_productos()
BEGIN
    SELECT * FROM productos ORDER BY id DESC;
END$$
DELIMITER ;

-- Nota: Para crear un admin con password hashed, se recomienda ejecutar el script create_admin.py desde el entorno Python.
-- El script create_admin.py se incluye en la carpeta scripts/ y usará werkzeug.security.generate_password_hash para insertar el admin seguro.



-- UPDATE (v4): asegurar tablas y columnas necesarias para v4
USE sistema_ventas;

ALTER TABLE productos
  ADD COLUMN IF NOT EXISTS imagen VARCHAR(255) DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS categoria VARCHAR(100) DEFAULT NULL;

ALTER TABLE usuarios
  MODIFY COLUMN rol ENUM('admin','cliente') NOT NULL DEFAULT 'cliente';

CREATE TABLE IF NOT EXISTS ventas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  usuario_id INT NOT NULL,
  producto_id INT NOT NULL,
  cantidad INT NOT NULL DEFAULT 1,
  fecha_compra DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE CASCADE,
  FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
);
