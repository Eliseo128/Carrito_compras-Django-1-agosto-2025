# URLs de la Aplicación Web


from django.urls import path
from . import views

app_name = 'web'

urlpatterns = [
    # Página principal
    path('', views.index, name='index'),
    # Inicio de sesión
    path('login/', views.login_view, name='login'),
        # Cierre de sesión
    path('logout/', views.logout_view, name='logout'),
    # Registro de usuario
    path('registro/', views.registro, name='registro'),
    # Carrito de compras
    path('carrito/', views.carrito, name='carrito'),
        # Aumentar cantidad de un producto en el carrito
    path('carrito/aumentar/<int:producto_id>/', views.aumentar_producto, name='aumentar_producto'),
        # Disminuir cantidad de un producto en el carrito
    path('carrito/disminuir/<int:producto_id>/', views.disminuir_producto, name='disminuir_producto'),
    # Eliminar producto del carrito
    path('eliminar/<int:producto_id>/', views.eliminarProducto, name='eliminar_producto'),    
    # Vaciar todo el carrito
    path('vaciar/', views.vaciarCarrito, name='vaciar_carrito'),  
    # Registrar pedido
    path('pedido/', views.registrarPedido, name='registrar_pedido'),    


    # nuevo producto detalle
    path('producto/<int:producto_id>/', views.productoDetalle, name='producto_detalle'),  
    # nuevo agregarproducto
    path('agregar/<int:producto_id>/', views.agregarProducto, name='agregar_producto'),

# CRUD de producto
path('producto/listar/', views.producto_listar, name='producto_listar'),
path('producto/crear/', views.producto_crear, name='producto_crear'),
path('producto/editar/<int:producto_id>/', views.producto_editar, name='producto_editar'),
path('producto/eliminar/<int:producto_id>/', views.producto_eliminar, name='producto_eliminar'),


]