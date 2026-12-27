from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from accounts import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", auth_views.LoginView.as_view(), name="login"),
    path("home/", views.home, name="home"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("members/", views.members, name="members"),
    path("members/<int:pk>/deactivate/", views.deactivate, name="deactivate"),
    path("check-in/", views.check_in, name="check_in"),
    path("check-out/", views.check_out, name="check_out"),
    path("leaves/", views.leaves, name="leaves"),
    path("approvals/", views.approvals, name="approvals"),
    path("approvals/<int:pk>/<str:action>/", views.decide, name="decide"),
    path("announcements/", views.announcements, name="announcements"),
    path("tasks/", views.tasks, name="tasks"),
    path("tasks/<int:pk>/done/", views.task_done, name="task_done"),
    path("attendance/", views.attendance, name="attendance"),
    path("activity/", views.activity, name="activity"),
]