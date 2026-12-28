from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from .models import User, Attendance, Leave

class SmartHRTests(TestCase):
    def setUp(self):
        self.employee = User.objects.create_user("emp", role="EMPLOYEE")
        self.manager = User.objects.create_user("mgr", role="MANAGER")
        self.hr = User.objects.create_user("hr", role="HR")
        self.day = timezone.localdate() + timedelta(days=5)

    def make_leave(self, user):
        return Leave.objects.create(user=user, start=self.day, end=self.day, reason="Test")

    def test_login_is_required(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)

    def test_employee_cannot_open_members(self):
        self.client.force_login(self.employee)
        response = self.client.get(reverse("members"))
        self.assertEqual(response.status_code, 403)

    def test_only_one_check_in_per_day(self):
        self.client.force_login(self.employee)
        self.client.post(reverse("check_in"))
        self.client.post(reverse("check_in"))
        self.assertEqual(Attendance.objects.count(), 1)

    def test_overlapping_leave_is_blocked(self):
        self.make_leave(self.employee)
        self.client.force_login(self.employee)
        self.client.post(reverse("leaves"), {"start": self.day, "end": self.day, "reason": "Again"})
        self.assertEqual(Leave.objects.count(), 1)

    def test_manager_cannot_approve_own_leave(self):
        leave = self.make_leave(self.manager)
        self.client.force_login(self.manager)
        response = self.client.post(reverse("decide", args=[leave.pk, "Approved"]))
        self.assertEqual(response.status_code, 404)

    def test_old_leave_moves_to_hr(self):
        leave = self.make_leave(self.employee)
        Leave.objects.update(created=timezone.now() - timedelta(days=3))
        self.client.force_login(self.hr)
        self.client.get(reverse("approvals"))
        leave.refresh_from_db()
        self.assertEqual(leave.status, "Escalated")