from django.urls import path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    RegisterView,
    UserProfileView,
    UserListView,
    LogoutView,
    ChangePasswordView,
)


app_name = "users"


urlpatterns = [

    # Authentication

    path(
        "auth/register/",
        RegisterView.as_view(),
        name="register",
    ),
    path(
        "auth/login/",
        TokenObtainPairView.as_view(),
        name="login",
    ),
    path(
        "auth/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),
    path(
        "auth/logout/",
        LogoutView.as_view(),
        name="logout",
    ),
    path(
        "auth/change-password/",
        ChangePasswordView.as_view(),
        name="change-password",
    ),

    # Users

    path(
        "users/me/",
        UserProfileView.as_view(),
        name="profile",
    ),
    path(
        "users/",
        UserListView.as_view(),
        name="user-list",
    ),
]