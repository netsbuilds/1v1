from django.conf import settings
from django.db import models

class Question(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="questions")
    topic = models.CharField(max_length=80, default="General")
    prompt = models.TextField(max_length=1000)
    options = models.JSONField()
    correct_index = models.PositiveSmallIntegerField()
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.prompt[:70]
