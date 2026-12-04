from datetime import timedelta

from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from questions.models import Question
from .models import Battle, JoinRequest
from .realtime import publish
from .serializers import BattleSerializer

class BattleViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = BattleSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Battle.objects.select_related("owner", "opponent", "winner").prefetch_related("join_requests__user", "questions")

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action == "list":
            return qs.filter(Q(status=Battle.Status.WAITING) | Q(owner=self.request.user) | Q(opponent=self.request.user)).distinct().order_by("-created_at")
        return qs.filter(Q(status=Battle.Status.WAITING) | Q(owner=self.request.user) | Q(opponent=self.request.user)).distinct()

    def retrieve(self, request, *args, **kwargs):
        battle = self.get_object()
        if battle.finish_if_due():
            publish(f"private-battle-{battle.id}", "battle-finished", {"battle_id": battle.id, "status": battle.status, "winner": battle.winner_id, "is_draw": battle.is_draw})
        return Response(self.get_serializer(battle).data)

    def create(self, request):
        if Battle.objects.filter(owner=request.user, status=Battle.Status.WAITING).exists():
            raise ValidationError("You already have an open battle in the lobby.")
        battle = Battle.objects.create(owner=request.user)
        publish("lobby", "battle-created", {"battle_id": battle.id, "owner": request.user.username})
        return Response(self.get_serializer(battle).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def request_join(self, request, pk=None):
        battle = self.get_object()
        if battle.status != Battle.Status.WAITING:
            raise ValidationError("This battle is no longer open.")
        if battle.owner_id == request.user.id:
            raise ValidationError("You cannot join your own battle.")
        join_request, created = JoinRequest.objects.get_or_create(battle=battle, user=request.user)
        if created:
            publish(f"private-user-{battle.owner_id}", "join-request", {"battle_id": battle.id, "request_id": join_request.id, "username": request.user.username})
        return Response({"detail": "Request sent to the battle owner.", "request_id": join_request.id}, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path=r"accept/(?P<request_id>[^/.]+)")
    @transaction.atomic
    def accept(self, request, pk=None, request_id=None):
        battle = Battle.objects.select_for_update().get(pk=pk)
        if battle.owner_id != request.user.id:
            raise PermissionDenied("Only the battle owner can accept requests.")
        if battle.status != Battle.Status.WAITING:
            raise ValidationError("This battle has already started.")
        try:
            join_request = JoinRequest.objects.select_related("user").get(pk=request_id, battle=battle)
        except JoinRequest.DoesNotExist:
            raise ValidationError("Join request not found.")
        questions = list(Question.objects.order_by("?")[:20])
        if len(questions) < 5:
            raise ValidationError("At least five MCQs must exist before a battle can start.")
        battle.opponent = join_request.user
        battle.status = Battle.Status.ACTIVE
        battle.started_at = timezone.now()
        battle.ends_at = battle.started_at + timedelta(minutes=10)
        battle.save()
        battle.questions.set(questions)
        battle.join_requests.exclude(pk=join_request.pk).delete()
        battle.join_requests.filter(pk=join_request.pk).delete()
        payload = {"battle_id": battle.id, "status": "active", "opponent": join_request.user.username}
        publish(f"private-battle-{battle.id}", "battle-started", payload)
        publish(f"private-user-{join_request.user_id}", "battle-started", payload)
        return Response(self.get_serializer(battle).data)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def answer(self, request, pk=None):
        battle = Battle.objects.select_for_update().get(pk=pk)
        if request.user.id not in (battle.owner_id, battle.opponent_id):
            raise PermissionDenied("You are not a player in this battle.")
        if battle.status != Battle.Status.ACTIVE:
            if battle.status == Battle.Status.COMPLETED:
                return Response(self.get_serializer(battle).data)
            raise ValidationError("This battle has not started.")
        battle.finish_if_due()
        if battle.status == Battle.Status.COMPLETED:
            return Response(self.get_serializer(battle).data)
        index_field, score_field, wrong_field = ("owner_index", "owner_score", "owner_wrong") if request.user.id == battle.owner_id else ("opponent_index", "opponent_score", "opponent_wrong")
        index = getattr(battle, index_field)
        questions = list(battle.questions.all())
        if index >= len(questions):
            raise ValidationError("You have answered all questions.")
        try:
            selected = int(request.data.get("option_index"))
        except (TypeError, ValueError):
            raise ValidationError({"option_index": "Provide the selected option index."})
        question = questions[index]
        if not 0 <= selected < len(question.options):
            raise ValidationError({"option_index": "That option does not exist."})
        correct = selected == question.correct_index
        setattr(battle, index_field, index + 1)
        if correct:
            setattr(battle, score_field, getattr(battle, score_field) + 1)
        else:
            setattr(battle, wrong_field, getattr(battle, wrong_field) + 1)
        disqualified = request.user.id if getattr(battle, wrong_field) >= 3 else None
        battle.save()
        if disqualified:
            battle.finish(disqualified=disqualified)
        else:
            battle.finish_if_due()
        publish(f"private-battle-{battle.id}", "score-update", {"battle_id": battle.id, "owner_score": battle.owner_score, "opponent_score": battle.opponent_score, "owner_wrong": battle.owner_wrong, "opponent_wrong": battle.opponent_wrong, "status": battle.status})
        return Response({"correct": correct, "correct_index": question.correct_index, "battle": self.get_serializer(battle).data})

class LeaderboardView(APIView):
    permission_classes = [permissions.AllowAny]
    def get(self, request):
        users = User.objects.annotate(wins=Count("won_battles", distinct=True), played=Count("owned_battles", filter=Q(owned_battles__status=Battle.Status.COMPLETED), distinct=True) + Count("joined_battles", filter=Q(joined_battles__status=Battle.Status.COMPLETED), distinct=True)).order_by("-wins", "username")[:20]
        return Response([{"username": user.username, "wins": user.wins, "played": user.played} for user in users])

class PusherAuthView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        channel_name = request.data.get("channel_name", "")
        socket_id = request.data.get("socket_id", "")
        allowed = channel_name == f"private-user-{request.user.id}"
        if channel_name.startswith("private-battle-"):
            try:
                battle_id = int(channel_name.removeprefix("private-battle-"))
                allowed = Battle.objects.filter(pk=battle_id).filter(Q(owner=request.user) | Q(opponent=request.user)).exists()
            except ValueError:
                allowed = False
        if not allowed or not socket_id:
            raise PermissionDenied("You cannot subscribe to this channel.")
        from django.conf import settings
        credentials = settings.PUSHER
        if not all(credentials.get(key) for key in ("app_id", "key", "secret")):
            raise ValidationError("Pusher is not configured.")
        import pusher
        client = pusher.Pusher(**credentials)
        return Response(client.authenticate(channel_name, socket_id))
