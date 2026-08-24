from app.tools.git_tools import (
    get_repository_info,
    list_assigned_issues,
    list_pull_requests,
    list_repositories,
    search_repositories,
)
from app.tools.order_tools import get_order_details
from app.tools.user_tools import get_user_info

backend_tools = [get_user_info, get_order_details]

git_tools = [
    list_repositories,
    search_repositories,
    get_repository_info,
    list_assigned_issues,
    list_pull_requests,
]

all_tools = backend_tools + git_tools
