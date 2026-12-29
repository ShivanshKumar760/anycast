import os 
import jwt
from django.contrib.auth import authenticate
from django.contrib.auth.models import User 
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import (
    api_view,
    authentication_classes,
    permission_classes,
    throttle_classes,
)

from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny , IsAuthenticatedOrReadOnly
from rest_framework.response import Response

from .models import Post , RefreshToken
from .serializers import RegisterSerializer , PostSerializer
from .throttles import AuthThrottle
from .tokens import decode_token , issue_pair

def error(message,code):
    return Response({"detail":message},status=code)

@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def health(request):
    region = os.environ.get("APP_REGION") or os.environ.get("FLY_REGION","local")
    return Response({"status":"ok","region":region})

@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([AuthThrottle])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data,status=status.HTTP_201_CREATED)

@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([AuthThrottle])
def login(request):
    user = authenticate(
        username=request.data.get("username"),password=request.data.get("password")
    )
    if user is None:
        return error("Invalid credentials",status.HTTP_401_UNAUTHORIZED)
    return Response(issue_pair(user))

def _consume_refresh(request):
    try:
        payload = decode_token(str(request.data.get("refresh","")),"refresh")
    except jwt.InvalidTokenError:
        return None
    deleted,_=RefreshToken.objects.filter(jti=payload["jti"]).delete()
    return payload if deleted else None

@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
@throttle_classes([AuthThrottle])
def refresh(request):
    with transaction.atomic():
        payload = _consume_refresh(request)
        user = payload and User.objects.filter(pk=payload["sub"],is_active=True).first()
        if not user:
            return error("Invalid refresh token",status.HTTP_401_UNAUTHORIZED)
        return Response(issue_pair(user))

@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def logout(request):
    _consume_refresh(request)
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(["GET"])
def me(request):
    return Response({"id":request.user.id,"username":request.user.username})

@api_view(["GET","POST"])
@permission_classes([IsAuthenticatedOrReadOnly])
def post_list(request):
    if request.method == "POST":
        serializer = PostSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(author=request.user)
        return Response(serializer.data,status=status.HTTP_201_CREATED)
    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(Post.objects.select_related("author"),request)
    return paginator.get_paginated_response(PostSerializer(page,many=True).data)

@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticatedOrReadOnly])
def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related("author"), pk=pk)
    if request.method == "GET":
        return Response(PostSerializer(post).data)

    if post.author_id != request.user.id:
        return error("Not your post", status.HTTP_403_FORBIDDEN)

    if request.method == "DELETE":
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = PostSerializer(post, data=request.data, partial=request.method == "PATCH")
    serializer.is_valid(raise_exception=True)
    serializer.save()
    return Response(serializer.data)