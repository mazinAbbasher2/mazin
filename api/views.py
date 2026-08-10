from django.shortcuts import render
from django.templatetags.static import static
from .models import Project, ProjectImage

def index(request):
    projects = Project.objects.filter(is_available=True).order_by('order')
    return render(request, 'index.html', {'projects': projects})

def project_detail(request, project_id):
    project = Project.objects.get(id=project_id)
    images = project.images.all()
    # Precompute derived values here so the template only needs short, single
    # `{{ var }}` tags. Long inline `{% if %}…{% endif %}` lines were being
    # wrapped by the editor's auto-formatter, which splits Django tags across
    # newlines and breaks rendering.
    image_path = project.image.url if project.image else static('aa.jpg')
    page_image = request.build_absolute_uri(image_path)
    project_desc = project.long_description or project.description
    return render(request, 'project_detail.html', {
        'project': project,
        'images': images,
        'page_image': page_image,
        'project_desc': project_desc,
    })