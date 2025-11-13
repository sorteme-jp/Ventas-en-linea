# app.py - archivo principal
from flask import Flask, render_template, request, redirect, url_for, session, send_file, abort
from controlador.productos_controller import productos_bp
from modelo.usuario import UsuarioModel
from modelo.producto import ProductoModel
import modelo.conexion as conexion_mod
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
import os

app = Flask(__name__)
app.secret_key = 'cambia_esta_clave_por_una_mas_segura'

app.register_blueprint(productos_bp, url_prefix='')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        correo = request.form.get('correo')
        password = request.form.get('password')
        user = UsuarioModel.autenticar(correo, password)
        if user:
            session['user'] = {'id': user['id'], 'nombre': user['nombre'], 'rol': user['rol']}
            return redirect(url_for('productos.index'))
        return render_template('login.html', error='Credenciales inválidas')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

@app.route('/registro', methods=['GET','POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        correo = request.form.get('correo')
        password = request.form.get('password')
        # Verificar si el correo ya existe para evitar error de MySQL
        existing = UsuarioModel.obtener_por_correo(correo)
        if existing:
            # Mostrar mensaje amable en la misma página
            return render_template('registro.html', error='Este correo ya está registrado')
        UsuarioModel.crear_usuario(nombre, correo, password, rol='cliente')
        return redirect(url_for('login'))
    return render_template('registro.html')


@app.route('/carrito')
def carrito():
    cart = session.get('cart', {})
    items = []
    total = 0.0
    for pid, qty in cart.items():
        producto = ProductoModel.obtener_por_id(int(pid))
        if producto:
            subtotal = float(producto['precio']) * int(qty)
            items.append({'producto': producto, 'cantidad': qty, 'subtotal': subtotal})
            total += subtotal
    return render_template('carrito.html', items=items, total=total)

@app.route('/carrito/agregar/<int:prod_id>', methods=['GET','POST'])
def carrito_agregar(prod_id):
    qty = 1
    if request.method == 'POST':
        try:
            qty = int(request.form.get('cantidad', 1))
            if qty < 1:
                qty = 1
        except Exception:
            qty = 1
    cart = session.get('cart', {})
    cart[str(prod_id)] = cart.get(str(prod_id), 0) + qty
    session['cart'] = cart
    return redirect(url_for('carrito'))

@app.route('/carrito/quitar/<int:prod_id>')
def carrito_quitar(prod_id):
    cart = session.get('cart', {})
    if str(prod_id) in cart:
        if cart[str(prod_id)] > 1:
            cart[str(prod_id)] -= 1
        else:
            cart.pop(str(prod_id))
        session['cart'] = cart
    return redirect(url_for('carrito'))

@app.route('/carrito/checkout', methods=['POST'])
def carrito_checkout():
    user = session.get('user')
    if not user:
        return redirect(url_for('login'))
    cart = session.get('cart', {})
    if not cart:
        return redirect(url_for('carrito'))
    conn = conexion_mod.get_connection()
    cursor = conn.cursor()
    total = 0.0
    for pid, qty in cart.items():
        producto = ProductoModel.obtener_por_id(int(pid))
        if producto:
            total += float(producto['precio']) * int(qty)
    metodo = request.form.get('metodo') or 'Efectivo'
    cursor.execute('INSERT INTO ventas (id_usuario, total, metodo_pago) VALUES (%s,%s,%s)', (user['id'], total, metodo))
    conn.commit()
    venta_id = cursor.lastrowid
    for pid, qty in cart.items():
        producto = ProductoModel.obtener_por_id(int(pid))
        if producto:
            cursor.execute('INSERT INTO venta_items (id_venta, id_producto, cantidad, precio_unitario) VALUES (%s,%s,%s,%s)',
                           (venta_id, int(pid), int(qty), float(producto['precio'])))
            cursor.execute('UPDATE productos SET stock = stock - %s WHERE id = %s', (int(qty), int(pid)))
    conn.commit()
    cursor.close()
    conn.close()
    session['cart'] = {}
    return redirect(url_for('factura', venta_id=venta_id))

@app.route('/factura/<int:venta_id>')
def factura(venta_id):
    conn = conexion_mod.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT v.*, u.nombre AS cliente_nombre, u.correo AS cliente_correo FROM ventas v LEFT JOIN usuarios u ON v.id_usuario = u.id WHERE v.id = %s', (venta_id,))
    venta = cursor.fetchone()
    cursor.execute('SELECT vi.*, p.nombre AS producto_nombre FROM venta_items vi LEFT JOIN productos p ON vi.id_producto = p.id WHERE vi.id_venta = %s', (venta_id,))
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    if not venta:
        abort(404)
    return render_template('factura.html', venta=venta, items=items)

@app.route('/factura/<int:venta_id>/pdf')
def factura_pdf(venta_id):
    conn = conexion_mod.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT v.*, u.nombre AS cliente_nombre, u.correo AS cliente_correo FROM ventas v LEFT JOIN usuarios u ON v.id_usuario = u.id WHERE v.id = %s', (venta_id,))
    venta = cursor.fetchone()
    cursor.execute('SELECT vi.*, p.nombre AS producto_nombre FROM venta_items vi LEFT JOIN productos p ON vi.id_producto = p.id WHERE vi.id_venta = %s', (venta_id,))
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    if not venta:
        abort(404)

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm)
    elements = []
    styles = getSampleStyleSheet()
    logo_path = os.path.join(app.root_path, 'static', 'logo.png')
    if os.path.exists(logo_path):
        im = Image(logo_path, width=40*mm, height=20*mm)
        elements.append(im)
    elements.append(Paragraph('Sistema de Ventas en Línea', styles['Title']))
    elements.append(Paragraph('Dirección: Calle Falsa 123 - Ciudad', styles['Normal']))
    elements.append(Spacer(1,6))
    elements.append(Paragraph(f'Factura N°: {venta["id"]}', styles['Heading3']))
    elements.append(Paragraph(f'Fecha: {venta["fecha"]}', styles['Normal']))
    elements.append(Paragraph(f'Cliente: {venta.get("cliente_nombre","-")} - {venta.get("cliente_correo","-")}', styles['Normal']))
    elements.append(Paragraph(f'Método de pago: {venta.get("metodo_pago","-")}', styles['Normal']))
    elements.append(Spacer(1,6))
    data = [['Producto','Cantidad','Precio unitario','Subtotal']]
    total = 0.0
    for it in items:
        nombre = it.get('producto_nombre') or 'Producto'
        cantidad = it.get('cantidad') or 0
        precio = float(it.get('precio_unitario') or 0)
        subtotal = cantidad * precio
        total += subtotal
        data.append([nombre, str(cantidad), f'${precio:,.2f}', f'${subtotal:,.2f}'])
    iva = total * 0.19
    grand_total = total + iva
    data.append(['', '', 'Subtotal', f'${total:,.2f}'])
    data.append(['', '', 'IVA (19%)', f'${iva:,.2f}'])
    data.append(['', '', 'Total', f'${grand_total:,.2f}'])
    table = Table(data, colWidths=[80*mm, 25*mm, 35*mm, 35*mm])
    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.grey),
        ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
        ('ALIGN',(1,1),(-1,-1),'CENTER'),
        ('GRID',(0,0),(-1,-1),0.5,colors.black),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
    ]))
    elements.append(table)
    elements.append(Spacer(1,12))
    elements.append(Paragraph('Gracias por su compra.', styles['Normal']))
    doc.build(elements)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f'factura_{venta_id}.pdf', mimetype='application/pdf')

@app.route('/reporte')
def reporte():
    user = session.get('user')
    if not user or user.get('rol') != 'admin':
        return redirect(url_for('login'))
    conn = conexion_mod.get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT v.id, v.fecha, v.total, v.metodo_pago, u.nombre AS cliente FROM ventas v LEFT JOIN usuarios u ON v.id_usuario = u.id ORDER BY v.id DESC')
    ventas = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('reporte.html', ventas=ventas)

@app.before_first_request
def crear_admin_si_no_existe():
    admin = UsuarioModel.obtener_por_correo('admin@gmail.com')
    if not admin:
        UsuarioModel.crear_usuario('Administrador', 'admin@gmail.com', '1234', rol='admin')
        print('Usuario admin creado: admin@gmail.com / 1234')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
