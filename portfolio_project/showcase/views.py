from django.shortcuts import render, get_object_or_404
from projects.models import Project

def home(request):
    # 取得所有作品，最新的在前面
    projects = Project.objects.all().order_by('-created_at')
    return render(request, 'home.html', {'projects': projects})

def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    return render(request, 'project_detail.html', {'project': project})