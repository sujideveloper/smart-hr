from .models import Activity, Leave

ACTIONS = {
    "check_in": "Checked in",
    "check_out": "Checked out",
    "leaves": "Applied for leave",
    "members": "Added a member",
    "deactivate": "Deactivated a member",
    "announcements": "Posted an announcement",
    "tasks": "Assigned a task",
    "task_done": "Completed a task",
}

class ActivityMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        match = request.resolver_match
        if (request.method == "POST" and response.status_code == 302
                and request.user.is_authenticated and match):
            action = ACTIONS.get(match.url_name)
            if match.url_name == "decide":
                leave = Leave.objects.filter(pk=match.kwargs["pk"]).first()
                if leave and leave.status == match.kwargs["action"]:
                    action = f"{leave.status} leave of {leave.user.username}"
            if action:
                Activity.objects.create(user=request.user, action=action)
        return response