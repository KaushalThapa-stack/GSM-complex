from django.contrib import admin
from .models import Cart, CartItem


class HiddenCartAdmin(admin.ModelAdmin):
    def has_module_permission(self, request):
        return False

    def has_view_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class HiddenCartItemAdmin(HiddenCartAdmin):
    pass


admin.site.register(Cart, HiddenCartAdmin)
admin.site.register(CartItem, HiddenCartItemAdmin)
