from django.contrib import admin

from .models import Tarea


@admin.register(Tarea)
class TareaAdmin(admin.ModelAdmin):
    list_display = ('id', 'nombre', 'completada', 'fecha_creacion')
    list_filter = ('completada', 'fecha_creacion')
    search_fields = ('nombre',)

