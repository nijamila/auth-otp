from django.contrib.auth import authenticate
from django.core.serializers import serialize
from django.shortcuts import render
from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from drf_yasg.utils import swagger_auto_schema
from configapp.make_token import get_tokens_for_user
from configapp.models import Movie, Actor, User, ToDo
from configapp.serializer import MovieSerializers, ActorSerializers, LoginSerializers, ToDoSerializer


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
        return Response(data = serializer.data)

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
        movie.actor.all()
        serializer = MovieSerializers(movie)
        return Response(data=serializer.data)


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

