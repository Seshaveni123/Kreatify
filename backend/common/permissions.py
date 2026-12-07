from rest_framework import permissions
from apps.workspaces.models import WorkspaceMembership


def get_active_workspace(request):
    """Resolve and verify the user's active workspace from X-Workspace-ID header or default membership."""
    user = getattr(request, "user", None)
    if not user or not user.is_authenticated:
        return None, None

    workspace_id = request.headers.get("X-Workspace-ID") or request.query_params.get("workspace_id")
    qs = WorkspaceMembership.objects.select_related("workspace").filter(user=user, is_active=True)

    if workspace_id:
        membership = qs.filter(workspace_id=workspace_id).first()
        if membership:
            return membership.workspace, membership
        return None, None

    membership = qs.order_by("created_at").first()
    if membership:
        return membership.workspace, membership
    return None, None


class IsWorkspaceMember(permissions.BasePermission):
    """Enforces strict tenant isolation: user must belong to the requested workspace."""

    message = "You do not have access to this workspace."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.role == "platform_admin":
            return True
        workspace, membership = get_active_workspace(request)
        if not workspace:
            return False
        request.active_workspace = workspace
        request.active_membership = membership
        return True

    def has_object_permission(self, request, view, obj):
        if request.user.role == "platform_admin":
            return True
        workspace, _ = get_active_workspace(request)
        if not workspace:
            return False
        obj_workspace_id = getattr(obj, "workspace_id", None)
        if obj_workspace_id is None and hasattr(obj, "workspace"):
            obj_workspace_id = obj.workspace.id
        return obj_workspace_id == workspace.id


class IsFinanceAuthorized(IsWorkspaceMember):
    """Restricts financial endpoints from read-only analysts on write operations and enforces creator isolation."""

    WRITE_ALLOWED_ROLES = {"creator", "agency_owner", "agency_manager", "finance_manager", "platform_admin"}

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        membership = getattr(request, "active_membership", None)
        role = membership.role if membership else request.user.role
        return role in self.WRITE_ALLOWED_ROLES or request.user.role in self.WRITE_ALLOWED_ROLES


class IsWorkspaceWriteAllowed(IsWorkspaceMember):
    """Allows read for all workspace members, but blocks write for read_only_analyst."""

    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        membership = getattr(request, "active_membership", None)
        role = membership.role if membership else request.user.role
        return role != "read_only_analyst"
