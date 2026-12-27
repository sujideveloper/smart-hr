from datetime import timedelta
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import MemberForm, LeaveForm
from .models import User, Attendance, Leave, Announcement, Task
from .greeting import get_greeting

ESCALATE_AFTER = timedelta(days=2)

def check_hr(user):
    if user.role not in ("HR", "ADMIN"):
        raise PermissionDenied

def check_manager(user):
    if user.role not in ("MANAGER", "ADMIN"):
        raise PermissionDenied

def escalate_old_leaves():
    Leave.objects.filter(
        status="Waiting", created__lte=timezone.now() - ESCALATE_AFTER
    ).update(status="Escalated")

def statuses_for(user):
    if user.role == "MANAGER":
        return ["Waiting"]
    if user.role == "HR":
        return ["Escalated"]
    if user.role == "ADMIN":
        return ["Waiting", "Escalated"]
    raise PermissionDenied

@login_required
def home(request):
    today = Attendance.objects.filter(user=request.user, date=timezone.localdate()).first()
    title, message = get_greeting()
    news = Announcement.objects.order_by("-created")[:5]
    my_tasks = Task.objects.filter(user=request.user, done=False)
    return render(request, "home.html", {"today": today, "title": title, "message": message, "news": news, "my_tasks": my_tasks})

@login_required
@require_POST
def check_in(request):
    Attendance.objects.get_or_create(
        user=request.user, date=timezone.localdate(),
        defaults={"check_in": timezone.now()})
    return redirect("home")

@login_required
@require_POST
def check_out(request):
    Attendance.objects.filter(
        user=request.user, date=timezone.localdate(), check_out=None
    ).update(check_out=timezone.now())
    return redirect("home")

@login_required
def leaves(request):
    escalate_old_leaves()
    form = LeaveForm(request.POST or None, user=request.user)
    if form.is_valid():
        form.instance.user = request.user
        form.save()
        return redirect("leaves")
    history = Leave.objects.filter(user=request.user).order_by("-start")
    return render(request, "leaves.html", {"form": form, "history": history})

@login_required
def approvals(request):
    escalate_old_leaves()
    pending = Leave.objects.filter(
        status__in=statuses_for(request.user)
    ).exclude(user=request.user).order_by("start")
    for leave in pending:
        others = Leave.objects.filter(
            status="Approved", start__lte=leave.end, end__gte=leave.start
        ).exclude(user=leave.user)
        leave.away = others.values("user").distinct().count()
    return render(request, "approvals.html", {"pending": pending})

@login_required
@require_POST
def decide(request, pk, action):
    escalate_old_leaves()
    leave = get_object_or_404(
        Leave.objects.exclude(user=request.user),
        pk=pk, status__in=statuses_for(request.user))
    if action in ("Approved", "Rejected"):
        leave.status = action
        leave.save()
    return redirect("approvals")

@login_required
def members(request):
    check_hr(request.user)
    form = MemberForm(request.POST or None)
    if form.is_valid():
        form.save()
        return redirect("members")
    users = User.objects.order_by("username")
    return render(request, "members.html", {"form": form, "users": users})

@login_required
@require_POST
def deactivate(request, pk):
    check_hr(request.user)
    member = get_object_or_404(User, pk=pk, is_superuser=False)
    if member != request.user:
        member.is_active = False
        member.save()
    return redirect("members")

@login_required
def announcements(request):
    check_hr(request.user)
    if request.method == "POST":
        text = request.POST.get("text", "").strip()
        if text:
            Announcement.objects.create(text=text[:200])
        return redirect("announcements")
    news = Announcement.objects.order_by("-created")
    return render(request, "announcements.html", {"news": news})

@login_required
def tasks(request):
    check_manager(request.user)
    employees = User.objects.filter(role="EMPLOYEE", is_active=True).order_by("username")
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        employee = get_object_or_404(employees, pk=request.POST.get("employee"))
        if title:
            Task.objects.create(user=employee, title=title[:200])
        return redirect("tasks")
    all_tasks = Task.objects.order_by("done", "-id")
    return render(request, "tasks.html", {"employees": employees, "all_tasks": all_tasks})

@login_required
@require_POST
def task_done(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)
    task.done = True
    task.save()
    return redirect("home")

@login_required
def attendance(request):
    check_hr(request.user)
    today = timezone.localdate()
    records = {a.user_id: a for a in Attendance.objects.filter(date=today)}
    on_leave = set(Leave.objects.filter(
        status="Approved", start__lte=today, end__gte=today
    ).values_list("user_id", flat=True))
    rows = []
    for u in User.objects.filter(is_active=True, is_superuser=False).order_by("username"):
        a = records.get(u.pk)
        if a:
            status = "Present"
        elif u.pk in on_leave:
            status = "On leave"
        else:
            status = "Not checked in"
        rows.append({"user": u, "record": a, "status": status})
    return render(request, "attendance.html", {"rows": rows, "today": today})

from .models import Activity

@login_required
def activity(request):
    check_hr(request.user)
    logs = Activity.objects.select_related("user").order_by("-created")[:50]
    return render(request, "activity.html", {"logs": logs})