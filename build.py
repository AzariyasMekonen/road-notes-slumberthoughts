#!/usr/bin/env python3
"""Static site generator for Road Notes — slumberthoughts."""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "posts.json"
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"
DIST_DIR = ROOT / "dist"
POSTCARD_FILE = ROOT / ".build_postcard.html"

DEFAULT_FLAG = "AdwaCTF{placeholder_flag}"


def load_template(name: str) -> str:
    return (TEMPLATES_DIR / name).read_text(encoding="utf-8")


def render_template(template: str, context: dict[str, str]) -> str:
    rendered = template
    for key, value in context.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered


def first_sentence(text: str) -> str:
    match = re.match(r"^\s*(.+?[.!?])(?:\s|$)", text.strip())
    return match.group(1) if match else text.strip()


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def write_page(rel_path: str, page_html: str) -> None:
    target = DIST_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page_html, encoding="utf-8")


def transform_text(text: str, key: str) -> str:
    shifts = [ord(ch.upper()) - ord("A") for ch in key if ch.isalpha()]
    if not shifts:
        return text
    out: list[str] = []
    idx = 0
    for ch in text:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - ord("A") + shifts[idx % len(shifts)]) % 26 + ord("A")))
            idx += 1
        elif "a" <= ch <= "z":
            out.append(chr((ord(ch) - ord("a") + shifts[idx % len(shifts)]) % 26 + ord("a")))
            idx += 1
        else:
            out.append(ch)
    return "".join(out)


def format_flag(flag: str) -> str:
    key = bytes.fromhex("4c414b45").decode("ascii")
    match = re.match(r"^([^{}]*\{)(.*)(\}[^{}]*)$", flag.strip())
    if match:
        prefix, inner, suffix = match.groups()
        return f"{prefix}{transform_text(inner, key)}{suffix}"
    return transform_text(flag.strip(), key)


def resolve_flag(cli_flag: str | None = None) -> str:
    return (
        cli_flag
        or os.environ.get("CHALLENGE_FLAG")
        or os.environ.get("FLAG")
        or os.environ.get("ADWA_FLAG")
        or DEFAULT_FLAG
    )


def build_card_html(post: dict[str, str]) -> str:
    slug = esc(post["slug"])
    image = esc(post["image"])
    alt = esc(post["alt"])
    title = esc(post["card_title"])
    excerpt = esc(first_sentence(post["body"]))

    return (
        f'  <article class="postcard postcard-card">\n'
        f'    <a class="card-link" href="/posts/{slug}/">\n'
        f'      <div class="card-photo-wrap">\n'
        f'        <img class="card-photo" src="/assets/images/{image}" alt="{alt}" loading="lazy">\n'
        f'      </div>\n'
        f'      <h2 class="card-title">{title}</h2>\n'
        f'      <p class="card-excerpt">{excerpt}</p>\n'
        f'    </a>\n'
        f'  </article>'
    )


def build_post_content(post: dict[str, str], post_tpl: str) -> str:
    day_spot = post.get("day_spot", "")
    day_label = post.get("day_label", "")
    caption_text = post.get("caption", "")

    caption_block = ""
    if caption_text:
        caption_block = f'<figcaption class="photo-caption">{esc(caption_text)}</figcaption>'

    sidebar_block = ""
    layout_class = ""
    if day_spot == "sidebar" and day_label:
        layout_class = "post-layout--with-sidebar"
        sidebar_block = (
            '<aside class="post-sidebar" aria-label="Note label">\n'
            f'      <span class="sidebar-tag">{esc(day_label)}</span>\n'
            '    </aside>'
        )

    stamp_block = ""
    if day_spot == "stamp" and day_label:
        stamp_block = (
            '<div class="post-bottom-stamp">\n'
            f'    <span class="ink-stamp">{esc(day_label)}</span>\n'
            '  </div>'
        )

    return render_template(
        post_tpl,
        {
            "page_title": esc(post["page_title"]),
            "layout_class": layout_class,
            "image": esc(post["image"]),
            "alt": esc(post["alt"]),
            "caption": esc(caption_text),
            "caption_block": caption_block,
            "body": esc(post["body"]),
            "sidebar_block": sidebar_block,
            "stamp_block": stamp_block,
        },
    )


def build(flag_override: str | None = None) -> None:
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    site = data["site"]
    posts_by_slug = {post["slug"]: post for post in data["posts"]}

    base_tpl = load_template("base.html")
    index_tpl = load_template("index.html")
    post_tpl = load_template("post.html")
    about_tpl = load_template("about.html")
    not_found_tpl = load_template("404.html")
    archive_tpl = load_template("archive_postcard.html")

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    shutil.copytree(STATIC_DIR, DIST_DIR / "assets")

    def wrap_base(
        html_title: str,
        content: str,
        *,
        body_class: str = "",
        nav_home: bool = False,
        nav_about: bool = False,
    ) -> str:
        return render_template(
            base_tpl,
            {
                "html_title": esc(html_title),
                "body_class": esc(body_class),
                "site_name": esc(site["name"]),
                "site_tagline": esc(site["tagline"]),
                "author_name": esc(site["author_name"]),
                "author_avatar": esc(site["author_avatar"]),
                "nav_home_attr": 'aria-current="page"' if nav_home else "",
                "nav_about_attr": 'aria-current="page"' if nav_about else "",
                "content": content,
            },
        )

    ordered_posts = [posts_by_slug[slug] for slug in data["home_order"]]
    cards_html = "\n".join(build_card_html(post) for post in ordered_posts)
    home_content = render_template(index_tpl, {"cards": cards_html})
    write_page(
        "index.html",
        wrap_base(site["name"], home_content, body_class="page-home", nav_home=True),
    )

    for post in data["posts"]:
        post_content = build_post_content(post, post_tpl)
        page_html = wrap_base(
            f'{post["page_title"]} — {site["name"]}',
            post_content,
            body_class="page-post",
        )
        write_page(f'posts/{post["slug"]}/index.html', page_html)

    about_content = render_template(
        about_tpl,
        {
            "author_name": esc(site["author_name"]),
            "author_handle": esc(site["author_handle"]),
            "author_avatar": esc(site["author_avatar"]),
        },
    )
    write_page(
        "about/index.html",
        wrap_base(
            f'About — {site["name"]}',
            about_content,
            body_class="page-about",
            nav_about=True,
        ),
    )

    not_found_content = render_template(not_found_tpl, {})
    write_page(
        "404.html",
        wrap_base(
            f'404 — {site["name"]}',
            not_found_content,
            body_class="page-404",
        ),
    )

    ciphertext = format_flag(resolve_flag(flag_override))
    archive_content = render_template(
        archive_tpl,
        {"ciphertext": esc(ciphertext)},
    )
    archive_page_html = wrap_base(
        f'Postcard — {site["name"]}',
        archive_content,
        body_class="page-archive",
    )
    POSTCARD_FILE.write_text(archive_page_html, encoding="utf-8")

    write_page("robots.txt", "User-agent: *\nDisallow: /\n")

    print(f"Built site into {DIST_DIR}: {len(data['posts'])} posts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build static site into ./dist.")
    parser.add_argument("--flag", help="Runtime flag override.")
    args = parser.parse_args()
    build(args.flag)
