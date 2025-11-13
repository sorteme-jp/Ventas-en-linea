# modelo/producto.py
from modelo.conexion import get_connection

class ProductoModel:
    @staticmethod
    def obtener_todos():
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM productos ORDER BY id DESC')
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows

    @staticmethod
    def obtener_por_id(producto_id):
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM productos WHERE id = %s', (producto_id,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return row

    @staticmethod
    def crear(nombre, descripcion, precio, stock, imagen=None, categoria=None):
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor()
        sql = 'INSERT INTO productos (nombre, descripcion, precio, stock, imagen, categoria) VALUES (%s,%s,%s,%s,%s,%s)'
        cursor.execute(sql, (nombre, descripcion, precio, stock, imagen, categoria))
        conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return last_id

    @staticmethod
    def actualizar(prod_id, nombre, descripcion, precio, stock, imagen=None, categoria=None, estado='activo'):
        conn = get_connection()
        if not conn:
            return 0
        cursor = conn.cursor()
        sql = 'UPDATE productos SET nombre=%s, descripcion=%s, precio=%s, stock=%s, imagen=%s, categoria=%s, estado=%s WHERE id=%s'
        cursor.execute(sql, (nombre, descripcion, precio, stock, imagen, categoria, estado, prod_id))
        conn.commit()
        affected = cursor.rowcount
        cursor.close()
        conn.close()
        return affected

    @staticmethod
    def eliminar(prod_id):
        conn = get_connection()
        if not conn:
            return 0
        cursor = conn.cursor()
        cursor.execute('DELETE FROM productos WHERE id = %s', (prod_id,))
        conn.commit()
        affected = cursor.rowcount
        cursor.close()
        conn.close()
        return affected
