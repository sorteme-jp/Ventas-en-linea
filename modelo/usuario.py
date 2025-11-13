# modelo/usuario.py
from modelo.conexion import get_connection
from werkzeug.security import generate_password_hash, check_password_hash

class UsuarioModel:
    @staticmethod
    def crear_usuario(nombre, correo, password, rol='admin'):
        hashed = generate_password_hash(password)
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor()
        sql = 'INSERT INTO usuarios (nombre, correo, password, rol) VALUES (%s,%s,%s,%s)'
        cursor.execute(sql, (nombre, correo, hashed, rol))
        conn.commit()
        cursor.close()
        conn.close()
        return True

    @staticmethod
    def obtener_por_correo(correo):
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM usuarios WHERE correo = %s', (correo,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        return user

    @staticmethod
    def autenticar(correo, password):
        user = UsuarioModel.obtener_por_correo(correo)
        if not user:
            return None
        if check_password_hash(user['password'], password):
            return user
        return None
