from django.db import models

from .utils import image_to_webp

class Project(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='projects/', blank=True, null=True)
    long_description = models.TextField(blank=True, null=True)
    url = models.URLField(blank=True, null=True)
    is_available = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    def save(self, *args, **kwargs):
        if self.image:
            webp_file = image_to_webp(self.image)
            if webp_file:
                self.image = webp_file
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class ProjectImage(models.Model):
    project = models.ForeignKey(Project, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='projects/', null=True)

    def save(self, *args, **kwargs):
        if self.image:
            webp_file = image_to_webp(self.image)
            if webp_file:
                self.image = webp_file
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Image for {self.project.title}"