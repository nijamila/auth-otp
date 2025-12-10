from django.contrib.auth import authenticate
from django.db.migrations import serializer
from rest_framework import serializers, request
from configapp.models import User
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

class ToDoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ToDo
        fields = ['id', 'task', 'is_done', 'created_at']
        read_only_fields = ['id', 'created_at']

class PhoneRegisterSerializer(serializers.Serializer):
    phone = serializers.CharField()

class PhoneConfirmSerializer(serializers.Serializer):
    phone = serializers.CharField()
    code = serializers.IntegerField()

class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("username", "phone", "password")
        extra_kwargs = {"password": {"write_only": True}}

    def create(self, validated_data):
        phone = validated_data.get("phone")
        username = validated_data.get("username")
        password = validated_data.get("password")

        user = User.objects.create_user(
            username=username,
            password=password,
            phone=phone
        )
        return user

class SendEmail(serializers.Serializer):
    text = serializers.CharField()
    email = serializers.EmailField()

from rest_framework import serializers
from configapp.models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username','email','password','is_active','is_actor',]
        extra_kwargs = {
            'password': {'write_only': True},
        }

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user

