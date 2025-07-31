from django.contrib import admin
from .models import Project, ProjectImage
@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_available',"order")
    search_fields = ('title', 'description')

@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ['project', "image"]
    search_fields = ['project__title']
# Register your models here.
