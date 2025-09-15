from django.contrib import admin
from django.utils.html import format_html
from .models import Photo, Category, PhotoSession, Tag, Client, Portfolio, PhotoSessionPhoto


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "image_thumb", "upload_date")
    list_display_links = ("id", "title")
    list_filter = ("category", "upload_date")
    search_fields = ("title",)
    readonly_fields = ("image_preview", "file_path", "file_size", "width", "height")
    fields = (
        "title",
        "category",
        "image",
        "image_preview",
        ("file_path", "file_size"),
        ("width", "height"),
    )

    def image_thumb(self, obj):
        if obj.image_url:
            return format_html('<img src="{}" style="height:50px;object-fit:cover;border-radius:4px;" />', obj.image_url)
        return "—"

    image_thumb.short_description = "Превью"

    def image_preview(self, obj):
        if obj.image_url:
            return format_html('<img src="{}" style="max-width:400px;border-radius:8px;" />', obj.image_url)
        return "—"

    image_preview.short_description = "Предпросмотр"


# Optionally register other models for convenience
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)


@admin.register(PhotoSession)
class PhotoSessionAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "session_type", "status", "created_at")
    search_fields = ("title",)
    list_filter = ("session_type", "status", "created_at")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "full_name", "email", "is_vip", "registration_date")
    search_fields = ("full_name", "email")
    list_filter = ("is_vip",)


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ("id", "photographer_name", "years_experience", "specialization", "created_at")


@admin.register(PhotoSessionPhoto)
class PhotoSessionPhotoAdmin(admin.ModelAdmin):
    list_display = ("id", "photo_session", "photo", "is_cover", "order")
