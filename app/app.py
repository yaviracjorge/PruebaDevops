import os
from flask import Flask, jsonify
import psycopg2

app = Flask(__name__)

# Configuración mediante variables de entorno
APP_NAME = os.getenv("APP_NAME", "Aplicación DevOps por Defecto")

# Leer versión desde el archivo VERSION local
try:
    with open("VERSION", "r") as f:
        APP_VERSION = f.read().strip()
except FileNotFoundError:
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )

def init_db():
    """Inicializa la tabla e inserta 5 registros de prueba si está vacía."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Crear tabla productos
        cur.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                precio NUMERIC(10, 2) NOT NULL,
                stock INT NOT NULL
            );
        """)
        
        # Verificar si ya existen registros
        cur.execute("SELECT COUNT(*) FROM productos;")
        if cur.fetchone()[0] == 0:
            productos_iniciales = [
                ('Laptop ASUS', 899.99, 15),
                ('Mouse Logi', 25.50, 50),
                ('Teclado Mecánico', 75.00, 30),
                ('Monitor 24 Pulgadas', 150.00, 20),
                ('Audífonos Gamer', 45.90, 40)
            ]
            cur.executemany(
                "INSERT INTO productos (nombre, precio, stock) VALUES (%s, %s, %s);", 
                productos_iniciales
            )
            print("Se insertaron los 5 registros iniciales.")
            
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Aviso: No se pudo inicializar la BD de inmediato (esperando a que PostgreSQL inicie): {e}")

@app.route('/')
def index():
    # Verificar estado de la conexión
    try:
        conn = get_db_connection()
        conn.close()
        db_status = "Conectado exitosamente"
    except Exception as e:
        db_status = f"Desconectado (Error: {e})"

    return jsonify({
        "nombre_aplicacion": APP_NAME,
        "version_actual": APP_VERSION,
        "estado_conexion_postgresql": db_status
    })

@app.route('/productos')
def productos():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, nombre, precio, stock FROM productos;")
        rows = cur.fetchall()
        cur.close()
        conn.close()

        lista_productos = [
            {"id": r[0], "nombre": r[1], "precio": float(r[2]), "stock": r[3]}
            for r in rows
        ]
        return jsonify(lista_productos)
    except Exception as e:
        return jsonify({"error": f"Error al consultar productos: {str(e)}"}), 500

if __name__ == '__main__':
    # Intentar inicializar antes de arrancar el servidor
    init_db()
    app.run(host='0.0.0.0', port=5000)