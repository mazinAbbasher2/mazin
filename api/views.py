from django.shortcuts import render
from .models import Project, ProjectImage

def index(request):
    projects = Project.objects.filter(is_available=True).order_by('order')
    return render(request, 'index.html', {'projects': projects})

def project_detail(request, project_id):
    project = Project.objects.get(id=project_id)
    images = project.images.all()
    return render(request, 'project_detail.html', {'project': project, 'images': images})