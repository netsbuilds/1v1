from rest_framework import serializers
from .models import Battle, JoinRequest

class JoinRequestSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    class Meta:
        model = JoinRequest
        fields = ("id", "user", "username", "created_at")

class BattleSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="owner.username", read_only=True)
    opponent_name = serializers.CharField(source="opponent.username", read_only=True)
    winner_name = serializers.CharField(source="winner.username", read_only=True)
    requests = serializers.SerializerMethodField()
    my_request = serializers.SerializerMethodField()
    my_question = serializers.SerializerMethodField()
    remaining_seconds = serializers.SerializerMethodField()
    class Meta:
        model = Battle
        fields = ("id", "owner", "owner_name", "opponent", "opponent_name", "status", "owner_score", "opponent_score", "owner_wrong", "opponent_wrong", "winner", "winner_name", "is_draw", "started_at", "ends_at", "remaining_seconds", "created_at", "requests", "my_request", "my_question")
        read_only_fields = fields
    def get_remaining_seconds(self, obj):
        if not obj.ends_at or obj.status != Battle.Status.ACTIVE:
            return 0
        from django.utils import timezone
        return max(0, int((obj.ends_at - timezone.now()).total_seconds()))
    def get_requests(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated and request.user.id == obj.owner_id:
            return JoinRequestSerializer(obj.join_requests.select_related("user").all(), many=True).data
        return []
    def get_my_request(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated or request.user.id == obj.owner_id:
            return False
        return obj.join_requests.filter(user=request.user).exists()
    def get_my_question(self, obj):
        user = self.context["request"].user
        if obj.status != Battle.Status.ACTIVE or user.id not in (obj.owner_id, obj.opponent_id):
            return None
        index = obj.owner_index if user.id == obj.owner_id else obj.opponent_index
        question = obj.questions.all()[index:index + 1]
        if not question:
            return None
        item = question[0]
        return {"id": item.id, "prompt": item.prompt, "options": item.options, "difficulty": item.difficulty}
