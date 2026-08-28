"""
URL configuration for mazin project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve as media_serve
from django.contrib.staticfiles.views import serve as staticfiles_serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('api.urls')),
]

# Serve uploaded project images (MEDIA) through Django in every mode.
# The default `static()` helper only wires this up when DEBUG=True, which is
# why the portfolio's project/gallery images 404 with the shipped DEBUG=False.
# Serving them here fixes that for local runs and simple deployments. If you
# deploy behind nginx/Apache, the web server will handle these paths first, so
# these routes stay harmless.
urlpatterns += [
    re_path(r'^%s(?P<path>.*)$' % settings.MEDIA_URL.lstrip('/'),
            media_serve, {'document_root': settings.MEDIA_ROOT}),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
else:
    # Serve static files (profile photo, logos, placeholder) via the staticfiles
    # finders even when DEBUG=False, so they don't require a collectstatic step
    # just to preview the site. For high-traffic production prefer WhiteNoise
    # or a CDN, but this is perfectly fine for a personal portfolio.
    urlpatterns += [
        re_path(r'^%s(?P<path>.*)$' % settings.STATIC_URL.lstrip('/'),
                staticfiles_serve, {'insecure': True}),
    ]
