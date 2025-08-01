from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from .models import Producto, Categoria, Pedido, PedidoDetalle, Cliente
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
import uuid
from django.core.files.storage import FileSystemStorage

# Carrito en sesión
def carrito(request):
    carrito = request.session.get('carrito', {})
    productos = []
    total = 0
    for producto_id, cantidad in carrito.items():
        producto = Producto.objects.get(id=producto_id)
        subtotal = producto.precio * cantidad
        total += subtotal
        productos.append({
            'producto': producto,
            'cantidad': cantidad,
            'subtotal': subtotal
        })
    return render(request, 'web/carrito.html', {'carrito': productos, 'total': total})

# def agregarProducto(request, producto_id):
#     carrito = request.session.get('carrito', {})
#     carrito[str(producto_id)] = carrito.get(str(producto_id), 0) + 1
#     request.session['carrito'] = carrito
#     return redirect('web:carrito')
# def agregarProducto(request, producto_id):
#     carrito = request.session.get('carrito', {})
#     producto_id_str = str(producto_id)
#     if producto_id_str in carrito:
#         carrito[producto_id_str] += 1
#     else:
#         carrito[producto_id_str] = 1
#     request.session['carrito'] = carrito
#     return redirect('web:carrito')
def agregarProducto(request, producto_id):
    carrito = request.session.get('carrito', {})
    producto_id_str = str(producto_id)
    carrito[producto_id_str] = carrito.get(producto_id_str, 0) + 1
    request.session['carrito'] = carrito
    return redirect('web:index')


# Eliminar producto del carrito
def eliminarProducto(request, producto_id):
    carrito = request.session.get('carrito', {})
    carrito.pop(str(producto_id), None)
    request.session['carrito'] = carrito
    return redirect('web:carrito')

def vaciarCarrito(request):
    request.session['carrito'] = {}
    return redirect('web:carrito')

# def aumentar_producto(request, producto_id):
#     carrito = request.session.get('carrito', {})
#     if str(producto_id) in carrito:
#         carrito[str(producto_id)] += 1
#     request.session['carrito'] = carrito
#     return redirect('web:carrito')
def aumentar_producto(request, producto_id):
    carrito = request.session.get('carrito', {})
    carrito[str(producto_id)] = carrito.get(str(producto_id), 0) + 1
    request.session['carrito'] = carrito
    return redirect('web:carrito')

# def disminuir_producto(request, producto_id):
#     carrito = request.session.get('carrito', {})
#     if str(producto_id) in carrito and carrito[str(producto_id)] > 1:
#         carrito[str(producto_id)] -= 1
#     request.session['carrito'] = carrito
#     return redirect('web:carrito')
def disminuir_producto(request, producto_id):
    carrito = request.session.get('carrito', {})
    if carrito.get(str(producto_id), 0) > 1:
        carrito[str(producto_id)] -= 1
    else:
        carrito.pop(str(producto_id), None)
    request.session['carrito'] = carrito
    return redirect('web:carrito')

# Vistas básicas
# def index(request):
#     productos = Producto.objects.all()
#     return render(request, 'web/index.html', {'productos': productos})
def index(request):
    productos = Producto.objects.all().order_by('-fecha_registro')
    return render(request, 'web/index.html', {'productos': productos})

def producto_categoria(request, categoria_id):
    productos = Producto.objects.filter(categoria_id=categoria_id)
    return render(request, 'web/index.html', {'productos': productos})

def productosPorNombre(request):
    nombre = request.GET.get('nombre', '')
    productos = Producto.objects.filter(nombre__icontains=nombre)
    return render(request, 'web/index.html', {'productos': productos})

# def productoDetalle(request, producto_id):
#     producto = get_object_or_404(Producto, pk=producto_id)
#     return render(request, 'web/detalle.html', {'producto': producto})
def productoDetalle(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    return render(request, 'web/producto/detalle.html', {'producto': producto})
# Registro y login
def registro(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = User.objects.create_user(username=username, password=password)
        Cliente.objects.create(usuario=user, provincia='', localidad='', codigo_postal='', direccion='')
        return redirect('web:login')
    return render(request, 'web/registro.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return redirect('web:index')
    return render(request, 'web/login.html')

def logout_view(request):
    logout(request)
    return redirect('web:index')

@login_required
def actualizarUsuario(request):
    cliente = Cliente.objects.get(usuario=request.user)
    if request.method == 'POST':
        cliente.telefono = request.POST['telefono']
        cliente.provincia = request.POST['provincia']
        cliente.localidad = request.POST['localidad']
        cliente.codigo_postal = request.POST['codigo_postal']
        cliente.direccion = request.POST['direccion']
        cliente.save()
        return redirect('web:index')
    return render(request, 'web/actualizar_cliente.html', {'cliente': cliente})

@login_required
def registrarPedido(request):
    cliente = Cliente.objects.get(usuario=request.user)
    carrito = request.session.get('carrito', {})
    if not carrito:
        return redirect('web:carrito')

    with transaction.atomic():
        pedido = Pedido.objects.create(
            cliente=cliente,
            nro_pedido=str(uuid.uuid4())[:10],
            estado='0',
        )
        total = 0
        for producto_id, cantidad in carrito.items():
            producto = Producto.objects.get(id=producto_id)
            subtotal = producto.precio * cantidad
            PedidoDetalle.objects.create(
                pedido=pedido,
                producto=producto,
                cantidad=cantidad,
                subtotal=subtotal
            )
            total += subtotal
        pedido.monto_total = total
        pedido.save()
        request.session['carrito'] = {}
    return redirect('web:index')

# productoDetalle
def productoDetalle(request, producto_id):
    producto = get_object_or_404(Producto, pk=producto_id)
    return render(request, 'web/producto/detalle.html', {'producto': producto})

# crud de productos
def producto_listar(request):
    productos = Producto.objects.all().order_by('-fecha_registro')
    return render(request, 'web/producto/listar.html', {'productos': productos})

def producto_crear(request):
    categorias = Categoria.objects.all()
    if request.method == 'POST':
        nombre = request.POST['nombre']
        descripcion = request.POST['descripcion']
        precio = request.POST['precio']
        categoria_id = request.POST['categoria']
        imagen = request.FILES.get('imagen', None)

        producto = Producto(
            nombre=nombre,
            descripcion=descripcion,
            precio=precio,
            categoria_id=categoria_id
        )
        if imagen:
            producto.imagen = imagen
        producto.save()
        return redirect('web:producto_listar')

    return render(request, 'web/producto/crear.html', {'categorias': categorias})

def producto_editar(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    categorias = Categoria.objects.all()

    if request.method == 'POST':
        producto.nombre = request.POST['nombre']
        producto.descripcion = request.POST['descripcion']
        producto.precio = request.POST['precio']
        producto.categoria_id = request.POST['categoria']
        if request.FILES.get('imagen'):
            producto.imagen = request.FILES['imagen']
        producto.save()
        return redirect('web:producto_listar')

    return render(request, 'web/producto/editar.html', {
        'producto': producto,
        'categorias': categorias
    })

def producto_eliminar(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    if request.method == 'POST':
        producto.delete()
        return redirect('web:producto_listar')
    return render(request, 'web/producto/eliminar.html', {'producto': producto})
