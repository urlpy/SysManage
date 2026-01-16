--creacionde base de datos
CREATE DATABASE La_hacienda;
USE La_hacienda;

--creacion de tabla productos
CREATE TABLE productos (
    id_producto INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    catalogo_numero VARCHAR(20),
    proveedor_id INT
);

--creacion de tabla existnecias
CREATE TABLE existencias (
    id_existencia INT PRIMARY KEY AUTO_INCREMENT,
    id_producto INT,
    fecha DATE,
    cantidad INT,
    costo_unitario DECIMAL(10,2),
    FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
);

--creacion de tabla movimientos
CREATE TABLE movimientos (
    id_movimiento INT PRIMARY KEY AUTO_INCREMENT,
    id_producto INT,
    fecha DATE,
    tipo_movimiento ENUM('entrada','salida') NOT NULL,
    cantidad INT,
    FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
);

--creacion de tabla usuarios
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(100) NOT NULL,
    password_us VARCHAR(255) NOT NULL
);

--añadir usuarios existentes
INSERT INTO usuarios (usuario, password_us)
VALUES 
('Master', '002001'),
('aislinn17', '170109'),
('Jacob301', '123456'),
('liz', '198052'),
('yami301', '961656');


--automatizacion de metodo peps
DELIMITER $$

CREATE TRIGGER trg_peps_salida
AFTER INSERT ON movimientos
FOR EACH ROW
BEGIN
    DECLARE cantidad_restante INT DEFAULT 0;
    DECLARE lote_id INT;
    DECLARE lote_cantidad INT;

    IF NEW.tipo_movimiento = 'salida' THEN
        SET cantidad_restante = NEW.cantidad;

        peps_loop: WHILE cantidad_restante > 0 DO

            SELECT id_existencia, cantidad
            INTO lote_id, lote_cantidad
            FROM existencias
            WHERE id_producto = NEW.id_producto
                AND cantidad > 0
            ORDER BY fecha ASC, id_existencia ASC
            LIMIT 1;

            IF lote_id IS NULL THEN
                LEAVE peps_loop;
            END IF;

            IF lote_cantidad >= cantidad_restante THEN
                UPDATE existencias
                SET cantidad = cantidad - cantidad_restante
                WHERE id_existencia = lote_id;

                SET cantidad_restante = 0;
            ELSE
                UPDATE existencias
                SET cantidad = 0
                WHERE id_existencia = lote_id;

                SET cantidad_restante = cantidad_restante - lote_cantidad;
            END IF;

        END WHILE peps_loop;
    END IF;
END$$

DELIMITER ;