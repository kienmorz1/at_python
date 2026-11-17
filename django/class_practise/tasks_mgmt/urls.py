from django.urls import path, include
# from .views import add_numbers, get_all_tasks, get_tasks_by_id, TaskView
from .views import add_numbers, tasks_with_filter, TaskView, TaskViewSet, UserViewSet, LoginViewSet, ProtectedView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenRefreshView,
)

router = DefaultRouter()
router.register(r"tasks", TaskViewSet, basename="task")
router.register(r"users", UserViewSet, basename="user")

urlpatterns = [
    # path("add-numbers/", add_numbers),
    # path("get-all-tasks/",get_all_tasks),
    # path("get-tasks-by-id/<int:id>",get_tasks_by_id),
    # path("create-task/",create_task)
    path("add-numbers/", add_numbers),
    path("tasks-with-filter/", tasks_with_filter, name="tasks-with-filter"),
    path("",include(router.urls)),
    path("login/",LoginViewSet.as_view()),
    path("protected/",ProtectedView.as_view()),
    # path("tasks/",TaskView.as_view()),
    # path("tasks/<int:id>/",TaskView.as_view())
    path("token/refresh/",TokenRefreshView.as_view(),name='token_refresh')
]