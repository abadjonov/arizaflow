from django.db import models


class Priority(models.TextChoices):
    NORMAL = "normal", "Oddiy"
    IMPORTANT = "important", "Muhim"
    URGENT = "urgent", "Shoshilinch"
