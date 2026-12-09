from django.conf import settings
from django.contrib.auth import get_user_model
from django.middleware.csrf import get_token
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import RefreshToken

from common.permissions import CSRFCookieRequired

from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    ProfileSerializer,
    RegisterSerializer,
)

REFRESH_COOKIE = "stockpilot_refresh"
CSRF_COOKIE = "csrftoken"


def _set_cookies(response, refresh_token, csrf_token):
    response.set_cookie(
        REFRESH_COOKIE,
        str(refresh_token),
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
    )
    response.set_cookie(
        CSRF_COOKIE,
        csrf_token,
        httponly=False,
        secure=not settings.DEBUG,
        samesite="Lax",
    )
    return response


class RegisterView(APIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(ProfileSerializer(user).data, status=status.HTTP_201_CREATED)


@extend_schema(request=None, responses={200: None})
class CsrfView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        token = get_token(request)
        response = Response({"csrfToken": token})
        response.set_cookie(
            CSRF_COOKIE,
            token,
            httponly=False,
            secure=not settings.DEBUG,
            samesite="Lax",
        )
        return response


class LoginView(APIView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        csrf_token = get_token(request)
        response = Response(
            {
                "access": str(refresh.access_token),
                "user": ProfileSerializer(user).data,
                "csrfToken": csrf_token,
            }
        )
        return _set_cookies(response, refresh, csrf_token)


@extend_schema(request=None, responses={200: None})
class RefreshView(APIView):
    permission_classes = [AllowAny, CSRFCookieRequired]

    def post(self, request):
        token = request.COOKIES.get(REFRESH_COOKIE)
        if not token:
            return Response(
                {"detail": "Refresh cookie missing."}, status=status.HTTP_401_UNAUTHORIZED
            )
        try:
            old_refresh = RefreshToken(token)
            user_id = old_refresh.payload[api_settings.USER_ID_CLAIM]
            user = get_user_model().objects.get(
                **{api_settings.USER_ID_FIELD: user_id}, is_active=True
            )
        except Exception:
            return Response(
                {"detail": "Invalid refresh token."},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        new_refresh = RefreshToken.for_user(user)
        csrf_token = request.COOKIES.get(CSRF_COOKIE, "")
        response = Response({"access": str(new_refresh.access_token)})
        return _set_cookies(response, new_refresh, csrf_token)


@extend_schema(request=None, responses={204: None})
class LogoutView(APIView):
    permission_classes = [IsAuthenticated, CSRFCookieRequired]

    def post(self, request):
        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(REFRESH_COOKIE)
        return response


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer

    def get(self, request):
        return Response(ProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ChangePasswordSerializer

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Password changed."})
