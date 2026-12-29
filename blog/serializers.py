from django.contrib.auth.models import User 
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Post 

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True , max_length=128 , validators=[validate_password]
    )

    class Meta:
        model = User 
        fields = ["id","username","password"]
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class PostSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username",read_only=True)
    class Meta:
        model = Post
        fields = ["id","author","title","body","created_at","updated_at"]