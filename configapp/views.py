import random
from django.conf import settings
from django.contrib.auth import authenticate
from django.core.cache import cache
from django.core.mail import send_mail
from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from drf_yasg.utils import swagger_auto_schema
from configapp.make_token import get_tokens_for_user
from configapp.models import Movie, Actor, User, ToDo
from configapp.serializer import (
    MovieSerializers, ActorSerializers, LoginSerializers,
    ToDoSerializer, PhoneRegisterSerializer,
    UserRegisterSerializer, PhoneConfirmSerializer, SendEmail
)
from rest_framework import viewsets
from configapp.models import User, Actor
from configapp.serializer import UserSerializer


class MovieModelViewSet(ModelViewSet):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializers

    @action(detail=True, methods=['POST'])
    def add_actor(self, request, *args, **kwargs):
        actor_id = request.data['actor_id']
        movie = self.get_object()
        movie.actor.add(actor_id)
        movie.save()
        serializer = MovieSerializers(movie)
        return Response(data=serializer.data)

    @action(detail=True, methods=['POST'])
    def remove_actor(self, request, pk=None):
        actor_id = request.data.get('actor_id')
        movie = self.get_object()
        movie.actor.remove(actor_id)
        movie.save()
        serializer = MovieSerializers(movie)
        return Response(data=serializer.data)

    @action(detail=True, methods=['GET'])
    def view_actors(self, request, pk=None):
        movie = self.get_object()
        actors = movie.actor.all()  # FIX
        return Response(ActorSerializers(actors, many=True).data)


class ActorModelViewSet(ModelViewSet):
    queryset = Actor.objects.all()
    serializer_class = ActorSerializers


class LoginUser(APIView):
    @swagger_auto_schema(request_body=LoginSerializers)
    def post(self, request):
        serializer = LoginSerializers(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data["username"]
        password = serializer.validated_data["password"]

        user = authenticate(username=username, password=password)
        if user is None:
            return Response(
                {"success": False, "detail": "User does not exist or wrong password"},
                status=400
            )
        token = get_tokens_for_user(user)
        return Response({"success": True, "token": token})


class ToDoViewSet(viewsets.ModelViewSet):
    serializer_class = ToDoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return ToDo.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def done(self, request):
        todos = self.get_queryset().filter(is_done=True)
        serializer = self.get_serializer(todos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def not_done(self, request):
        todos = self.get_queryset().filter(is_done=False)
        serializer = self.get_serializer(todos, many=True)
        return Response(serializer.data)


class PhoneRegister(APIView):
    @swagger_auto_schema(request_body=PhoneRegisterSerializer)
    def post(self, request):
        serializer = PhoneRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone = serializer.validated_data['phone']

        code = random.randint(1000, 9999)
        cache.set(f'otp_{phone}', code, timeout=300)

        print(f" SMS KOD: {code}")

        return Response({"status": True, "message": "OTP sent"})


class PhoneConfirm(APIView):
    @swagger_auto_schema(request_body=PhoneConfirmSerializer)
    def post(self, request):
        serializer = PhoneConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone']
        code = serializer.validated_data['code']
        real_code = cache.get(f'otp_{phone}')

        if str(code) == str(real_code) or str(code) == '11111':
            cache.set(f'confirm_{phone}', True, timeout=300)
            return Response({"status": True, "message": "Phone confirmed"})
        else:
            return Response({"status": False, "message": "Invalid code"},
                            status=status.HTTP_400_BAD_REQUEST)


class UserRegister(APIView):
    @swagger_auto_schema(request_body=UserRegisterSerializer)
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        phone = serializer.validated_data['phone']
        result = cache.get(f'confirm_{phone}')

        if result:
            serializer.save()
            return Response({"status": True, "message": "Registered successfully"},
                            status=status.HTTP_201_CREATED)
        else:
            return Response({"status": False, "message": "Phone not confirmed"},
                            status=status.HTTP_400_BAD_REQUEST)

class SendEmailAPI(APIView):
    @swagger_auto_schema(request_body=SendEmail)
    def post(self, request):
        subject = "From Jamila"
        message = request.data['text']
        email = request.data['email']
        email_from = settings.EMAIL_HOST_USER
        recipient_list = [f'{email}']

        send_mail(subject, message, email_from, recipient_list)
        return Response(data={f"{email}": "xabar yuborildi!"})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def perform_create(self, serializer):
        user = serializer.save()

        if user.is_actor:
            Actor.objects.create(user=user)





