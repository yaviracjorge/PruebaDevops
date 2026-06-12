CREATE TABLE IF NOT EXISTS productos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100),
    precio NUMERIC(10,2),
    stock INTEGER
);

INSERT INTO productos (nombre, precio, stock)
VALUES
('Laptop', 1200.00, 10),
('Mouse', 20.50, 50),
('Teclado', 45.99, 30),
('Monitor', 300.00, 15),
('Impresora', 250.00, 8);