#!/usr/bin/env python3
"""Checks the site: HTML is well formed, every local link / asset / #fragment resolves, no absolute local paths, no external resources."""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parent.parent
SITE_PATH = "/Spark.SkeletonComposer.Pages/"
VOID = {"meta", "link", "img", "br", "hr", "input", "base", "col", "source", "area", "wbr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs, self.ids, self.stack, self.errors, self.base = [], set(), [], [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "base":
            self.base = a.get("href")
        for k in ("href", "src"):
            if k in a and tag != "base":
                self.refs.append((tag, a[k]))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unexpected </{tag}> (open: {self.stack[-3:]}) line {self.getpos()[0]}")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


def main():
    files = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    pages, problems = {}, []
    for f in files:
        p = Page()
        text = f.read_text(encoding="utf-8")
        p.feed(text)
        p.close()
        if p.stack:
            p.errors.append(f"unclosed tags: {p.stack}")
        for e in p.errors:
            problems.append(f"{f.relative_to(ROOT)}: {e}")
        if re.search(r"[A-Za-z]:\\Users|/home/|/root/|file:///", text):
            problems.append(f"{f.relative_to(ROOT)}: absolute local path")
        pages[f] = p
    checked = 0
    for f, p in pages.items():
        rel = f.relative_to(ROOT)
        for tag, ref in p.refs:
            u = urlparse(ref)
            if u.scheme == "mailto":
                continue
            if u.scheme in ("http", "https"):
                if tag in ("link", "script", "img"):
                    problems.append(f"{rel}: external resource {ref}")
                continue
            checked += 1
            path = unquote(u.path)
            if path == "" and ref.startswith("#"):
                target = f
            else:
                if path.startswith("/"):
                    if not path.startswith(SITE_PATH):
                        problems.append(f"{rel}: root-absolute link outside the site: {ref}")
                        continue
                    t = ROOT / path[len(SITE_PATH):]
                else:
                    t = f.parent / path
                target = t / "index.html" if t.is_dir() else t
                if not target.exists():
                    problems.append(f"{rel}: broken link {ref}")
                    continue
            if u.fragment and target.suffix == ".html":
                tp = pages.get(target)
                if tp is not None and u.fragment not in tp.ids:
                    problems.append(f"{rel}: missing anchor {ref}")
    for extra in ("assets/site.css",):
        if re.search(r"https?://|@import", (ROOT / extra).read_text(encoding="utf-8")):
            problems.append(f"{extra}: external reference")
    print(f"{len(files)} html files, {checked} local references checked")
    for p in problems:
        print("PROBLEM:", p)
    sys.exit(1 if problems else 0)


main()
