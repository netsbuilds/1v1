from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from accounts.views import RegisterView, ProfileView
from questions.views import QuestionViewSet
from battles.views import BattleViewSet, LeaderboardView, PusherAuthView

router = DefaultRouter()
router.register("questions", QuestionViewSet, basename="question")
router.register("battles", BattleViewSet, basename="battle")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/register/", RegisterView.as_view(), name="register"),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token-refresh"),
    path("api/auth/me/", ProfileView.as_view(), name="profile"),
    path("api/leaderboard/", LeaderboardView.as_view(), name="leaderboard"),
    path("api/pusher/auth/", PusherAuthView.as_view(), name="pusher-auth"),
    path("api/", include(router.urls)),
]
