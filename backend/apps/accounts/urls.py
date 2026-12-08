from django.urls import path

from .views import (
    ChangePasswordView,
    CsrfView,
    LoginView,
    LogoutView,
    ProfileView,
    RefreshView,
    RegisterView,
)

urlpatterns = [
    path("auth/register", RegisterView.as_view(), name="auth-register"),
    path("auth/login", LoginView.as_view(), name="auth-login"),
    path("auth/refresh", RefreshView.as_view(), name="auth-refresh"),
    path("auth/logout", LogoutView.as_view(), name="auth-logout"),
    path("auth/csrf", CsrfView.as_view(), name="auth-csrf"),
    path("auth/profile", ProfileView.as_view(), name="auth-profile"),
    path("auth/password/change", ChangePasswordView.as_view(), name="auth-password-change"),
]
