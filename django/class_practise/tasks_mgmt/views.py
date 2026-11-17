from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.viewsets import ViewSet, ModelViewSet
from .filters import TaskFilter
from .models import Task, User
from .serializers import AllTaskUserSerializer, TaskSerializer, UserSerializer, LoginSerializer
from .utils import BcryptPasswordUtil
from .authentication import create_access_token
from .pagination import TaskPagination
from rest_framework.permissions import IsAuthenticated, AllowAny
from .authentication import TaskUserJWTAuthentication
from typing import override
import json

# Create your views here.
TASK_FILE_NAME="tasks_mgmt/files/task.json"
## This decorator converts add_numbers() as view

@api_view()
@permission_classes([AllowAny])  # public demo endpoint
def add_numbers(request):
    try:
        a = int(request.query_params["a"])
        b = int(request.query_params["b"])
        result = a + b
    # return Response({"message":"Hello, World!!"}) ##Creates response object
        return Response({"sum": result})
    except:
        return Response({"error":"Invalid Numbers"},status=400)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def tasks_with_filter(request):
    tasks = Task.objects.filter(user=request.user)  # only the logged-in user's tasks

    title = request.query_params.get("title")
    if title:
        tasks = tasks.filter(title__icontains=title)

    completed = request.query_params.get("completed")
    if completed is not None:
        normalized_completed = completed.lower()
        if normalized_completed not in {"true", "false"}:
            return Response(
                {"error": "completed must be either 'true' or 'false'"},
                status=400,
            )
        tasks = tasks.filter(completed=normalized_completed == "true")

    serializer = TaskSerializer(tasks, many=True)
    return Response(serializer.data)


class TaskView(APIView):
    def _get_all_tasks(self):
        with open(TASK_FILE_NAME,"r") as task_file:
            return json.loads(task_file.read())

    def _save_all_tasks(self, tasks):
        with open(TASK_FILE_NAME, "w") as task_file:
            json.dump(tasks, task_file, indent=4)

    @override # This is just convention to override the method
    def post(self, request): ## cannot change the method name
        data = request.data
        serializer = TaskSerializer(data=data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        serializer.save()
        return Response(serializer.data, status=201)

    # @override
    # def post(self, request, url="hello-world"):
    #     return Response({"message":"Hello world"},status=201)
    

    def get(self,request, id=None):
        try:
            if id is None:
                task = Task.objects.all()
                serializer = TaskSerializer(task, many=True)
                serialized_data = serializer.data
                return Response(serialized_data)
                
            else:
                task = Task.objects.get(id=id)
                serializer = TaskSerializer(task)
                serialized_data = serializer.data
                return Response(serialized_data)
        except Task.DoesNotExist:
            return Response({"error": f"Task {id} Not Found"}, status=404)

    @override
    def put(self, request, id):
        try:
            data = request.data
            task = Task.objects.get(id=id)
            serializer = TaskSerializer(task, data=data)
            if not serializer.is_valid():
                return Response(serializer.errors, status=400)
            serializer.save()
            return Response(serializer.data, status=200)
        except Task.DoesNotExist:
            return Response({"error": f"Task {id} Not Found"}, status=404)
    
    @override
    def patch(self, request, id):
        try:
            data = request.data
            task = Task.objects.get(id=id)
            serializer = TaskSerializer(task, data=data, partial=True)
            if not serializer.is_valid():
                return Response(serializer.errors, status=400)
            serializer.save()
            return Response(serializer.data, status=200)
        except Task.DoesNotExist:
            return Response({"error": f"Task {id} Not Found"}, status=404)
        
    @override
    def delete(self, request, id):
        try:
            task = Task.objects.get(id=id)
            task.delete()
            return Response({"message": f"Task {id} Deleted"}, status=200)
        except Task.DoesNotExist:
            return Response({"error": f"Task {id} Not Found"}, status=404)

# class TaskViewSet(ViewSet):
    

#     def list(self, request):
#         tasks = Task.objects.all()
#         serializer = TaskSerializer(tasks, many=True)
#         return Response(serializer.data)
    
#     def retrieve(self, request, pk=None):
#         try:
#             task = Task.objects.get(id=pk)
#             serializer = TaskSerializer(task)
#             return Response(serializer.data)
#         except Task.DoesNotExist:
#             return Response(
#                 {"error":"Task not found"},status=404
#             )
    
#     def create(self, request):
#         serializer = TaskSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=201)
#         return Response(serializer.errors, status=400)

#     def update(self, request, pk=None):
#         try:
#             task = Task.objects.get(id=pk)
#         except Task.DoesNotExist:
#             return Response({"error": "Task not found"}, status=404)

#         serializer = TaskSerializer(task, data=request.data)
#         if not serializer.is_valid():
#             return Response(serializer.errors, status=400)
#         serializer.save()
#         return Response(serializer.data, status=200)

#     def partial_update(self, request, pk=None):
#         try:
#             task = Task.objects.get(id=pk)
#         except Task.DoesNotExist:
#             return Response({"error": "Task not found"}, status=404)

#         serializer = TaskSerializer(task, data=request.data, partial=True)
#         if not serializer.is_valid():
#             return Response(serializer.errors, status=400)
#         serializer.save()
#         return Response(serializer.data, status=200)

#     def destroy(self, request, pk=None):
#         try:
#             task = Task.objects.get(id=pk)
#         except Task.DoesNotExist:
#             return Response({"error": "Task not found"}, status=404)

#         task.delete()
#         return Response(status=204)
class UserViewSet(ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filterset_fields = ["is_active"]
    filter_backends = [DjangoFilterBackend, SearchFilter]
    search_fields = ["first_name", "last_name", "email"]
    authentication_classes = [TaskUserJWTAuthentication]

    
    def get_permissions(self):
        if self.action == "create":
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        # Staff can see/manage everyone; regular users only their own account.
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(pk=self.request.user.pk)

    @action(detail=False, methods=["GET"], url_path="tasks")
    def get_tasks_of_a_user(self, request):
        tasks = Task.objects.filter(user=request.user)
        # tasks is a list
        # tasks[0] or tasks.first() is the first task in the list
        if tasks.count() > 0:
            user = tasks.first().user
            serializer = AllTaskUserSerializer({"user": user, "task_list": tasks})
            return Response(serializer.data)
        else:
            return Response(
                {"error": "No tasks found"}, status=404
            )
        


class TaskViewSet(ModelViewSet):
    # No class-level queryset: get_queryset() scopes every action to request.user,
    # so other users' tasks 404 on retrieve/update/delete.
    serializer_class = TaskSerializer
    pagination_class = TaskPagination
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    permission_classes = [IsAuthenticated]
    filterset_class = TaskFilter
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):  # only the logged-in user's tasks
        return Task.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=["GET"], url_path="completed")
    # detail=False means that the action is not associated with a specific task.
    # detail=True means that the action is associated with a specific task.
    def get_only_completed_tasks(self, request):
        tasks = self.get_queryset().filter(completed=True)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["GET"], url_path="specific")
    def get_a_specific_task(self, request, pk=None):
        task = self.get_object()  # 404 if not yours
        return Response(self.get_serializer(task).data)


class LoginViewSet(APIView):
    permission_classes = [AllowAny]  # must stay public: this is how you get a token

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        email = serializer.validated_data['email']
        password = serializer.validated_data['password']
        user = authenticate(request, email=email, password=password)
        if not user:
            return Response(
                {"error": "Invalid credentials"}, status=400
            )
        access_token = create_access_token(user)
        return Response({'refresh':str(access_token),
                         'token': str(access_token.access_token)
                        },status=200
        )

class ProtectedView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [TaskUserJWTAuthentication]
    def get(self,request):
        return Response(
            {"message": "Authenticated", "user_id": request.user.pk},
            status=200,
        )