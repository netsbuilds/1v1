from django.conf import settings
from django.db import models
from django.utils import timezone

class Battle(models.Model):
    class Status(models.TextChoices):
        WAITING = "waiting", "Waiting"
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_battles")
    opponent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="joined_battles")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.WAITING)
    questions = models.ManyToManyField("questions.Question", related_name="battles")
    owner_index = models.PositiveSmallIntegerField(default=0)
    opponent_index = models.PositiveSmallIntegerField(default=0)
    owner_score = models.PositiveSmallIntegerField(default=0)
    opponent_score = models.PositiveSmallIntegerField(default=0)
    owner_wrong = models.PositiveSmallIntegerField(default=0)
    opponent_wrong = models.PositiveSmallIntegerField(default=0)
    winner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="won_battles")
    is_draw = models.BooleanField(default=False)
    started_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def finish_if_due(self):
        if self.status != self.Status.ACTIVE:
            return False
        expired = self.ends_at and timezone.now() >= self.ends_at
        exhausted = self.owner_index >= self.questions.count() and self.opponent_index >= self.questions.count()
        if expired or exhausted:
            self.finish()
            return True
        return False

    def finish(self, disqualified=None):
        self.status = self.Status.COMPLETED
        if disqualified == self.owner_id:
            self.winner_id = self.opponent_id
        elif disqualified == self.opponent_id:
            self.winner_id = self.owner_id
        elif self.owner_score > self.opponent_score:
            self.winner_id = self.owner_id
        elif self.opponent_score > self.owner_score:
            self.winner_id = self.opponent_id
        else:
            self.winner = None
            self.is_draw = True
        self.save()

class JoinRequest(models.Model):
    battle = models.ForeignKey(Battle, on_delete=models.CASCADE, related_name="join_requests")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="battle_requests")
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=("battle", "user"), name="unique_battle_join_request")]
