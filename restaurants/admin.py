from django.contrib import admin
from .models import RestaurantCategory, Restaurant, MenuCategory


@admin.register(RestaurantCategory)
class RestaurantCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'icon', 'order', 'is_active']
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ['order', 'is_active']


class MenuCategoryInline(admin.TabularInline):
    model = MenuCategory
    extra = 1


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'rating', 'is_active', 'is_open']
    list_filter = ['category', 'is_active', 'is_open']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [MenuCategoryInline]
    search_fields = ['name', 'description']


@admin.register(MenuCategory)
class MenuCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'restaurant', 'order', 'is_active']
    list_filter = ['restaurant']
    list_editable = ['order', 'is_active']
