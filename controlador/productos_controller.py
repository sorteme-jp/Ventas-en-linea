
import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash, session

from modelo.producto import ProductoModel

productos_bp = Blueprint('productos', __name__, template_folder='../templates')

UPLOAD_FOLDER = os.path.join('static', 'img', 'productos')
ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif'}

def _check_admin():
    user = session.get('user')
    if not user or user.get('rol') != 'admin':
        flash('Acceso denegado. Se requieren permisos de administrador.')
        return False
    return True

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXT

@productos_bp.route('/')
def index():
    productos = ProductoModel.obtener_todos()
    return render_template('productos.html', productos=productos)

@productos_bp.route('/producto/nuevo', methods=['GET','POST'])
def nuevo_producto():
    if not _check_admin():
        return redirect(url_for('productos.index'))
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')
        precio = float(request.form.get('precio') or 0)
        stock = int(request.form.get('stock') or 0)
        categoria = request.form.get('categoria')
        estado = request.form.get('estado') or 'activo'

        imagen_filename = None
        file = request.files.get('imagen')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_dir = os.path.join(current_app.root_path, UPLOAD_FOLDER)
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, filename)
            file.save(save_path)
            imagen_filename = filename

        ProductoModel.crear(nombre, descripcion, precio, stock, imagen_filename, categoria)
        flash('Producto creado correctamente.')
        return redirect(url_for('productos.index'))
    return render_template('producto_form.html', accion='Crear', producto=None)

@productos_bp.route('/producto/editar/<int:id>', methods=['GET','POST'])
def editar_producto(id):
    if not _check_admin():
        return redirect(url_for('productos.index'))
    producto = ProductoModel.obtener_por_id(id)
    if not producto:
        flash('Producto no encontrado.')
        return redirect(url_for('productos.index'))
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')
        precio = float(request.form.get('precio') or 0)
        stock = int(request.form.get('stock') or 0)
        categoria = request.form.get('categoria')
        estado = request.form.get('estado') or 'activo'

        imagen_filename = producto.get('imagen')  # mantener existente por defecto
        file = request.files.get('imagen')
        if file and file.filename and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_dir = os.path.join(current_app.root_path, UPLOAD_FOLDER)
            os.makedirs(save_dir, exist_ok=True)
            save_path = os.path.join(save_dir, filename)
            file.save(save_path)
            imagen_filename = filename

        ProductoModel.actualizar(id, nombre, descripcion, precio, stock, imagen_filename, categoria, estado)
        flash('Producto actualizado correctamente.')
        return redirect(url_for('productos.index'))
    return render_template('producto_form.html', accion='Editar', producto=producto)

@productos_bp.route('/producto/eliminar/<int:id>', methods=['POST'])
def eliminar_producto(id):
    if not _check_admin():
        return redirect(url_for('productos.index'))
    ProductoModel.eliminar(id)
    flash('Producto eliminado.')
    return redirect(url_for('productos.index'))
