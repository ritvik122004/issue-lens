import os
import re
from typing import Any

import requests


from urllib.parse import urlparse


def parse_issue_url(url: str) -> tuple[str, str, int]:
    """Extract (owner, repo, issue_number) from a GitHub issue URL."""
    cleaned = url.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https") or parsed.netloc.lower() not in ("github.com", "www.github.com"):
        raise ValueError(
            "Invalid GitHub issue URL. Expected format: https://github.com/<owner>/<repo>/issues/<number>"
        )

    parts = [p for p in parsed.path.split("/") if p]
    if len(parts) < 4 or parts[2] != "issues" or not parts[3].isdigit():
        raise ValueError(
            "Invalid GitHub issue URL. Expected format: https://github.com/<owner>/<repo>/issues/<number>"
        )

    owner, repo, _, issue_num = parts[:4]
    return owner, repo, int(issue_num)


def _github_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def fetch_repo_context(owner: str, repo: str, issue_number: int) -> dict[str, Any]:
    """Fetch issue details and repository file paths from GitHub REST API."""
    headers = _github_headers()

    issue_url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_number}"
    issue_resp = requests.get(issue_url, headers=headers, timeout=15)
    issue_resp.raise_for_status()
    issue_data = issue_resp.json()

    repo_url = f"https://api.github.com/repos/{owner}/{repo}"
    repo_resp = requests.get(repo_url, headers=headers, timeout=15)
    repo_resp.raise_for_status()
    default_branch = repo_resp.json().get("default_branch", "main")

    tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1"
    tree_resp = requests.get(tree_url, headers=headers, timeout=15)
    tree_resp.raise_for_status()
    tree_items = tree_resp.json().get("tree", [])

    file_paths = [
        item["path"]
        for item in tree_items
        if item.get("type") == "blob"
    ][:400]

    labels = [
        lbl["name"]
        for lbl in issue_data.get("labels", [])
        if isinstance(lbl, dict) and "name" in lbl
    ]

    return {
        "owner": owner,
        "repo": repo,
        "issue_number": issue_number,
        "title": issue_data.get("title", ""),
        "body": issue_data.get("body") or "",
        "labels": labels,
        "default_branch": default_branch,
        "file_paths": file_paths,
    }