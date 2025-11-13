
# modelo/venta.py
from modelo.conexion import get_connection

class VentaModel:
    @staticmethod
    def crear(usuario_id, producto_id, cantidad=1):
        conn = get_connection()
        if not conn:
            return None
        cursor = conn.cursor()
        try:
            sql = "INSERT INTO ventas (usuario_id, producto_id, cantidad) VALUES (%s,%s,%s)"
            cursor.execute(sql, (usuario_id, producto_id, cantidad))
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def obtener_todos():
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT v.*, u.nombre AS usuario_nombre, p.nombre AS producto_nombre
            FROM ventas v
            LEFT JOIN usuarios u ON v.usuario_id = u.id
            LEFT JOIN productos p ON v.producto_id = p.id
            ORDER BY v.fecha_compra DESC
        """)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows

    @staticmethod
    def obtener_por_usuario(usuario_id):
        conn = get_connection()
        if not conn:
            return []
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT v.*, u.nombre AS usuario_nombre, p.nombre AS producto_nombre
            FROM ventas v
            LEFT JOIN usuarios u ON v.usuario_id = u.id
            LEFT JOIN productos p ON v.producto_id = p.id
            WHERE v.usuario_id = %s
            ORDER BY v.fecha_compra DESC
        """, (usuario_id,))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
