
# scripts/create_admin.py
from modelo.conexion import get_connection
from werkzeug.security import generate_password_hash

def create_admin(nombre='admin', correo='admin@algomerkar.com', pwd='1234'):
    conn = get_connection()
    if not conn:
        print('No hay conexión a la BD')
        return
    cursor = conn.cursor()
    hashed = generate_password_hash(pwd)
    try:
        cursor.execute("SELECT id FROM usuarios WHERE correo=%s", (correo,))
        if cursor.fetchone():
            print('El admin ya existe.')
        else:
            cursor.execute("INSERT INTO usuarios (nombre, correo, password, rol) VALUES (%s,%s,%s,'admin')", (nombre, correo, hashed))
            conn.commit()
            print('Admin creado con correo', correo)
    except Exception as e:
        print('Error:', e)
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    create_admin()
