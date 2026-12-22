"""Macros available to pages that set `render_macros: true`."""

from pathlib import Path

import yaml


def define_env(env):
    docs_dir = Path(env.project_dir) / "docs"

    @env.macro
    def latest_posts(count):
        """List the newest published blog posts, in the same order as the blog."""
        posts = [_read_post(path) for path in sorted(docs_dir.glob("blog/posts/**/*.md"))]
        posts = [post for post in posts if not post["draft"]]
        # The sort is stable, so posts from the same day stay in filename order.
        posts.sort(key=lambda post: post["date"], reverse=True)
        return "\n".join(
            f"- [{post['title']}]({post['path'].relative_to(docs_dir).as_posix()})\n"
            f"  <span>{', '.join(post['categories'])}</span>"
            for post in posts[:count]
        )


def _read_post(path):
    _, front_matter, body = path.read_text(encoding="utf-8").split("---\n", 2)
    meta = yaml.safe_load(front_matter)
    title = meta.get("title") or next(
        line[2:].strip() for line in body.splitlines() if line.startswith("# ")
    )
    return {
        "path": path,
        "title": title,
        # ISO text compares correctly whether the date has a time or not.
        "date": str(meta["date"]),
        "draft": meta.get("draft", False),
        "categories": meta.get("categories") or [],
    }
