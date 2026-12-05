from rest_framework import serializers
from .models import Question

class QuestionSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source="author.username", read_only=True)
    class Meta:
        model = Question
        fields = ("id", "topic", "prompt", "options", "correct_index", "difficulty", "author", "author_name", "created_at")
        read_only_fields = ("id", "author", "author_name", "created_at")
    def validate_options(self, value):
        if not isinstance(value, list) or len(value) < 2 or len(value) > 6:
            raise serializers.ValidationError("Provide between 2 and 6 answer options.")
        if any(not isinstance(item, str) or not item.strip() or len(item) > 250 for item in value):
            raise serializers.ValidationError("Each option must be non-empty and at most 250 characters.")
        return [item.strip() for item in value]
    def validate(self, attrs):
        options = attrs.get("options", getattr(self.instance, "options", []))
        correct_index = attrs.get("correct_index", getattr(self.instance, "correct_index", 0))
        if correct_index >= len(options):
            raise serializers.ValidationError({"correct_index": "Choose one of the provided options."})
        return attrs
