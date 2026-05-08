import uuid
import os
from django.db import models


def contributor_photo_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join("contributors", filename)


def plant_photo_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join("plants", filename)


class Contributor(models.Model):
    name = models.CharField(max_length=100)
    bio = models.TextField(blank=True)
    address = models.TextField()
    mobile = models.CharField(max_length=15, unique=True)
    photo = models.ImageField(upload_to=contributor_photo_path)
    password = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.mobile})"


class Plant(models.Model):
    SEASON_CHOICES = (
        ("MONSOON", "Monsoon"),
        ("WINTER", "Winter"),
        ("SUMMER", "Summer"),
        ("ALL", "All Seasons"),
    )

    contributor = models.ForeignKey(
        Contributor,
        on_delete=models.CASCADE,
        related_name="plants"
    )

    plant_name = models.CharField(max_length=150)
    local_name = models.CharField(max_length=150, blank=True)
    season = models.CharField(
        max_length=20,
        choices=SEASON_CHOICES,
        default="MONSOON"
    )
    description = models.TextField()
    nutritional_info = models.TextField(blank=True)
    plant_image = models.ImageField(upload_to=plant_photo_path)
    location = models.CharField(max_length=200)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.plant_name
