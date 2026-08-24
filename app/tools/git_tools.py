import asyncio
import json
import logging
import time

from github import Auth, Github, GithubException
from langchain_core.tools import tool

from app.config import settings

logger = logging.getLogger(__name__)


def _get_github_client() -> Github:
    auth = Auth.Token(settings.GITHUB_TOKEN)
    return Github(auth=auth)


def _run_sync(fn, *args, **kwargs):
    """Run a synchronous blocking function in a thread pool so it doesn't block the event loop."""
    loop = asyncio.get_event_loop()
    import functools
    return loop.run_in_executor(None, functools.partial(fn, *args, **kwargs))


def _fetch_repositories(limit: int) -> str:
    t0 = time.monotonic()
    gh = _get_github_client()
    user = gh.get_user()
    logger.debug("[git_tool:list_repositories] GitHub auth OK, user=%s (%.2fs)", user.login, time.monotonic() - t0)
    repos = user.get_repos(sort="updated", direction="desc")
    results = []
    for repo in repos[:limit]:
        results.append({
            "name": repo.full_name,
            "visibility": "private" if repo.private else "public",
            "url": repo.html_url,
            "description": repo.description or "",
            "default_branch": repo.default_branch,
            "open_issues": repo.open_issues_count,
            "updated_at": str(repo.updated_at),
        })
    gh.close()
    logger.debug("[git_tool:list_repositories] Fetched %d repos in %.2fs", len(results), time.monotonic() - t0)
    return json.dumps({"found": True, "count": len(results), "repositories": results})


def _fetch_search_repositories(query: str, limit: int) -> str:
    t0 = time.monotonic()
    gh = _get_github_client()
    results_raw = gh.search_repositories(query=query)
    results = []
    for repo in results_raw[:limit]:
        results.append({
            "name": repo.full_name,
            "visibility": "private" if repo.private else "public",
            "url": repo.html_url,
            "description": repo.description or "",
            "stars": repo.stargazers_count,
            "updated_at": str(repo.updated_at),
        })
    gh.close()
    logger.debug("[git_tool:search_repositories] query=%r found %d in %.2fs", query, len(results), time.monotonic() - t0)
    return json.dumps({"found": True, "count": len(results), "repositories": results})


def _fetch_repository_info(repo_name: str) -> str:
    t0 = time.monotonic()
    gh = _get_github_client()
    repo = gh.get_repo(repo_name)
    branches = [b.name for b in repo.get_branches()]
    commits_raw = repo.get_commits()
    recent_commits = []
    for commit in commits_raw[:10]:
        recent_commits.append({
            "sha": commit.sha[:8],
            "message": commit.commit.message.splitlines()[0],
            "author": commit.commit.author.name,
            "date": str(commit.commit.author.date),
        })
    info = {
        "found": True,
        "name": repo.full_name,
        "description": repo.description or "",
        "visibility": "private" if repo.private else "public",
        "url": repo.html_url,
        "default_branch": repo.default_branch,
        "branches": branches,
        "open_issues_count": repo.open_issues_count,
        "stars": repo.stargazers_count,
        "forks": repo.forks_count,
        "recent_commits": recent_commits,
        "updated_at": str(repo.updated_at),
    }
    gh.close()
    logger.debug("[git_tool:get_repository_info] repo=%s fetched in %.2fs", repo_name, time.monotonic() - t0)
    return json.dumps(info)


def _fetch_assigned_issues(state: str, limit: int) -> str:
    t0 = time.monotonic()
    gh = _get_github_client()
    user = gh.get_user()
    issues_raw = gh.search_issues(query=f"assignee:{user.login} is:issue state:{state}")
    results = []
    for issue in issues_raw[:limit]:
        results.append({
            "title": issue.title,
            "number": issue.number,
            "state": issue.state,
            "repository": issue.repository.full_name,
            "url": issue.html_url,
            "created_at": str(issue.created_at),
            "updated_at": str(issue.updated_at),
            "labels": [label.name for label in issue.labels],
        })
    gh.close()
    logger.debug("[git_tool:list_assigned_issues] Found %d issues in %.2fs", len(results), time.monotonic() - t0)
    return json.dumps({"found": True, "count": len(results), "issues": results})


def _fetch_pull_requests(repo_name: str, state: str, limit: int) -> str:
    t0 = time.monotonic()
    gh = _get_github_client()
    user = gh.get_user()
    results = []
    if repo_name:
        repo = gh.get_repo(repo_name)
        prs_raw = repo.get_pulls(state=state, sort="updated", direction="desc")
        for pr in prs_raw[:limit]:
            results.append({
                "title": pr.title,
                "number": pr.number,
                "state": pr.state,
                "repository": repo.full_name,
                "url": pr.html_url,
                "author": pr.user.login,
                "created_at": str(pr.created_at),
                "updated_at": str(pr.updated_at),
                "draft": pr.draft,
            })
    else:
        issues_raw = gh.search_issues(query=f"author:{user.login} is:pr state:{state}")
        for pr in issues_raw[:limit]:
            results.append({
                "title": pr.title,
                "number": pr.number,
                "state": pr.state,
                "repository": pr.repository.full_name,
                "url": pr.html_url,
                "created_at": str(pr.created_at),
                "updated_at": str(pr.updated_at),
            })
    gh.close()
    logger.debug("[git_tool:list_pull_requests] Found %d PRs in %.2fs", len(results), time.monotonic() - t0)
    return json.dumps({"found": True, "count": len(results), "pull_requests": results})


@tool
async def list_repositories(limit: int = 30) -> str:
    """List the authenticated GitHub user's repositories. Returns name, visibility, URL, description, and last updated timestamp."""
    if not settings.GITHUB_TOKEN:
        return json.dumps({"error": "GitHub token not configured."})
    logger.info("[git_tool:list_repositories] Starting fetch (limit=%d)", limit)
    t0 = time.monotonic()
    try:
        result = await _run_sync(_fetch_repositories, limit)
        logger.info("[git_tool:list_repositories] Done in %.2fs", time.monotonic() - t0)
        return result
    except GithubException as exc:
        logger.error("[git_tool:list_repositories] GitHub error after %.2fs: %s", time.monotonic() - t0, exc)
        return json.dumps({"found": False, "error": str(exc)})


@tool
async def search_repositories(query: str, limit: int = 20) -> str:
    """Search GitHub repositories by keyword. Returns matching repos with name, visibility, URL, and description."""
    if not settings.GITHUB_TOKEN:
        return json.dumps({"error": "GitHub token not configured."})
    logger.info("[git_tool:search_repositories] query=%r", query)
    t0 = time.monotonic()
    try:
        result = await _run_sync(_fetch_search_repositories, query, limit)
        logger.info("[git_tool:search_repositories] Done in %.2fs", time.monotonic() - t0)
        return result
    except GithubException as exc:
        logger.error("[git_tool:search_repositories] GitHub error after %.2fs: %s", time.monotonic() - t0, exc)
        return json.dumps({"found": False, "error": str(exc)})


@tool
async def get_repository_info(repo_name: str) -> str:
    """Get detailed information about a specific GitHub repository including branches, recent commits, and open issues count. repo_name should be in 'owner/repo' format."""
    if not settings.GITHUB_TOKEN:
        return json.dumps({"error": "GitHub token not configured."})
    logger.info("[git_tool:get_repository_info] repo=%s", repo_name)
    t0 = time.monotonic()
    try:
        result = await _run_sync(_fetch_repository_info, repo_name)
        logger.info("[git_tool:get_repository_info] Done in %.2fs", time.monotonic() - t0)
        return result
    except GithubException as exc:
        logger.error("[git_tool:get_repository_info] GitHub error after %.2fs: %s", time.monotonic() - t0, exc)
        return json.dumps({"found": False, "error": str(exc)})


@tool
async def list_assigned_issues(state: str = "open", limit: int = 25) -> str:
    """Find GitHub issues and pull requests assigned to the authenticated user. state can be 'open', 'closed', or 'all'."""
    if not settings.GITHUB_TOKEN:
        return json.dumps({"error": "GitHub token not configured."})
    logger.info("[git_tool:list_assigned_issues] state=%s", state)
    t0 = time.monotonic()
    try:
        result = await _run_sync(_fetch_assigned_issues, state, limit)
        logger.info("[git_tool:list_assigned_issues] Done in %.2fs", time.monotonic() - t0)
        return result
    except GithubException as exc:
        logger.error("[git_tool:list_assigned_issues] GitHub error after %.2fs: %s", time.monotonic() - t0, exc)
        return json.dumps({"found": False, "error": str(exc)})


@tool
async def list_pull_requests(repo_name: str = "", state: str = "open", limit: int = 20) -> str:
    """List pull requests for a specific repository or across all repositories for the authenticated user. repo_name is optional; if omitted, searches all repos. state can be 'open', 'closed', or 'all'."""
    if not settings.GITHUB_TOKEN:
        return json.dumps({"error": "GitHub token not configured."})
    logger.info("[git_tool:list_pull_requests] repo=%r state=%s", repo_name, state)
    t0 = time.monotonic()
    try:
        result = await _run_sync(_fetch_pull_requests, repo_name, state, limit)
        logger.info("[git_tool:list_pull_requests] Done in %.2fs", time.monotonic() - t0)
        return result
    except GithubException as exc:
        logger.error("[git_tool:list_pull_requests] GitHub error after %.2fs: %s", time.monotonic() - t0, exc)
        return json.dumps({"found": False, "error": str(exc)})
