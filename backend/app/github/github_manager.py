import os
import re
import shutil
import hashlib
import git
from typing import Dict, Any, Tuple
from app.config import settings

class GitHubManager:
    """Manages cloning and caching of public GitHub repositories."""

    GITHUB_URL_REGEX = re.compile(
        r'^https?://(?:www\.)?github\.com/([a-zA-Z0-9_.-]+)/([a-zA-Z0-9_.-]+?)(?:\.git)?/?$'
    )

    @classmethod
    def is_github_url(cls, url: str) -> bool:
        """Validate if the string matches a public GitHub HTTPS URL."""
        if not url:
            return False
        return bool(cls.GITHUB_URL_REGEX.match(url.strip()))

    @classmethod
    def parse_github_url(cls, url: str) -> Tuple[str, str]:
        """Extract owner and repository name from a GitHub URL."""
        match = cls.GITHUB_URL_REGEX.match(url.strip())
        if not match:
            raise ValueError(f"Invalid GitHub URL: '{url}'")
        return match.group(1), match.group(2)

    @classmethod
    def clone_or_get_repo(cls, url: str) -> Dict[str, Any]:
        """
        Safely clone a public GitHub repository to a local sandbox directory.
        If already cloned, pull latest changes or return existing local directory.
        """
        if not cls.is_github_url(url):
            raise ValueError(f"Invalid GitHub URL format: '{url}'")

        owner, repo_name = cls.parse_github_url(url)
        url_hash = hashlib.md5(f"{owner}/{repo_name}".encode('utf-8')).hexdigest()[:8]

        sandbox_root = os.path.abspath(settings.SANDBOX_DIR)
        os.makedirs(sandbox_root, exist_ok=True)

        clone_dir = os.path.join(sandbox_root, f"{owner}_{repo_name}_{url_hash}")
        clean_url = f"https://github.com/{owner}/{repo_name}.git"

        if os.path.exists(clone_dir) and os.path.exists(os.path.join(clone_dir, ".git")):
            try:
                repo = git.Repo(clone_dir)
                repo.remotes.origin.pull()
            except Exception:
                # If pull fails (e.g. detached head), reuse local clone
                pass
        else:
            if os.path.exists(clone_dir):
                shutil.rmtree(clone_dir, ignore_errors=True)

            try:
                # Shallow clone depth=50 for performance and safety
                git.Repo.clone_from(clean_url, clone_dir, depth=50)
            except git.exc.GitCommandError as e:
                raise RuntimeError(f"Failed to clone GitHub repository '{url}'. Verify repository is public. Error: {str(e)}")

        return {
            "owner": owner,
            "repo_name": repo_name,
            "clone_path": clone_dir,
            "original_url": url
        }
