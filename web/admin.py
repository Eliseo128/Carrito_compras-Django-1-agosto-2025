from django.contrib import admin
from .models import Producto, Categoria, Pedido, PedidoDetalle, Cliente


# Register your models here.
admin.site.site_header = "Administración de Tienda Carrito"
admin.site.site_title = "Panel de Administración"
admin.site.index_title = "Bienvenido al Panel de Administración"
admin.site.register(Producto)
admin.site.register(Categoria)
admin.site.register(Pedido)
admin.site.register(PedidoDetalle)
admin.site.register(Cliente)
