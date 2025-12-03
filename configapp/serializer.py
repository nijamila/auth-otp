from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework.authtoken.admin import User
from configapp.models import Actor, Movie, ToDo


class ActorSerializers(serializers.ModelSerializer):
    class Meta:
        model = Actor
        fields = '__all__'

class MovieSerializers(serializers.ModelSerializer):
    actor = ActorSerializers(many=True)
    class Meta:
        model = Movie
        fields = '__all__'


class LoginSerializers(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only = True)

    def validate(self, attrs):
        username = attrs.get("username")
        password = attrs.get("password")

        try:
            user = User.objects.get(username = username)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                {
                    "success": False,
                    "detail": "User does not exist"
                }
            )

        auth_user = authenticate(username = user.username, password = password)
        if auth_user is None:
            raise serializers.ValidationError(
                {
                    "success": False,
                    "detail": "Username or password is invalid"
                }
            )

        attrs["user"] = auth_user
        return attrs

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["username", "email", "password"]
        read_only_fields = ["is_admin", "is_staff", "is_active"]

class ToDoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToDo
        fields = ['id', 'task', 'is_done', 'created_at']
        read_only_fields = ['id', 'created_at']