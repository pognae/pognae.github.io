#!/usr/bin/env python3
"""monopoint-site 정적 사이트 사전 점검.

빌드 도구 없이 아래를 확인한다.
  1) 배포에 필요한 파일이 모두 있는지
  2) ads.txt / CNAME / robots.txt / sitemap.xml 내용이 맞는지
  3) 모든 HTML의 title·description·canonical·h1이 있는지
  4) 내부 링크(/... 및 상대 경로)가 실제 파일로 이어지는지
  5) 외부 스크립트·스타일시트·이미지가 AdSense 외에 없는지

사용: python3 scripts/verify.py
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "https://monopoint.app"
ALLOWED_EXTERNAL_HOSTS = {"pagead2.googlesyndication.com", "www.googletagmanager.com"}
REQUIRED = [
    "index.html",
    "404.html",
    "ads.txt",
    "CNAME",
    "robots.txt",
    "sitemap.xml",
    "blog/index.html",
    "about/index.html",
    "privacy/index.html",
    "terms/index.html",
    "contact/index.html",
    "assets/style.css",
    "assets/favicon.svg",
    "assets/og-image.png",
    "_config.yml",
    "Gemfile",
    "scripts/sync-preview.mjs",
    "scripts/generate-sitemap.mjs",
    ".nojekyll",
]

problems: list[str] = []
notes: list[str] = []


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.description = ""
        self.canonical = ""
        self.og_image = ""
        self.h1 = 0
        self.lang = ""
        self._in_title = False
        self.links: list[str] = []
        self.assets: list[tuple[str, str]] = []  # (kind, url)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            name = a.get("name", "").lower()
            prop = a.get("property", "").lower()
            if name == "description":
                self.description = a.get("content", "")
            elif prop == "og:image":
                self.og_image = a.get("content", "")
        elif tag == "link":
            rel = a.get("rel", "").lower()
            href = a.get("href", "")
            if rel == "canonical":
                self.canonical = href
            elif rel == "stylesheet":
                self.assets.append(("stylesheet", href))
        elif tag == "script":
            src = a.get("src", "")
            if src:
                self.assets.append(("script", src))
        elif tag == "img":
            src = a.get("src", "")
            if src:
                self.assets.append(("image", src))
        elif tag == "h1":
            self.h1 += 1
        elif tag == "a":
            href = a.get("href", "")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data


def resolve(href: str, page_dir: Path) -> Path | None:
    """사이트 내부 주소를 파일 경로로 바꾼다. 외부·앵커·메일은 None."""
    if href.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
        return None
    parsed = urlparse(href)
    if parsed.scheme in ("http", "https"):
        if parsed.netloc != "monopoint.app":
            return None
        path = parsed.path or "/"
    else:
        path = parsed.path
    path = unquote(path)
    if not path:
        return None
    if path.startswith("/"):
        target = ROOT / path.lstrip("/")
    else:
        target = page_dir / path
    if target.is_dir() or path.endswith("/") or target.suffix == "":
        target = target / "index.html"
    return target


def check_html(path: Path) -> None:
    rel = path.relative_to(ROOT).as_posix()
    parser = PageParser()
    parser.feed(path.read_text(encoding="utf-8"))

    if parser.lang != "ko":
        problems.append(f"{rel}: html lang이 ko가 아님 ({parser.lang!r})")
    if not parser.title.strip():
        problems.append(f"{rel}: <title> 없음")
    elif len(parser.title) > 70:
        notes.append(f"{rel}: title 길이 {len(parser.title)}자 (검색 결과에서 잘릴 수 있음)")
    if not parser.description.strip():
        problems.append(f"{rel}: meta description 없음")
    elif not (60 <= len(parser.description) <= 160):
        notes.append(f"{rel}: description {len(parser.description)}자")
    if rel != "404.html" and not parser.canonical:
        problems.append(f"{rel}: canonical 없음")
    elif parser.canonical and not parser.canonical.startswith(ORIGIN):
        problems.append(f"{rel}: canonical이 {ORIGIN}이 아님 ({parser.canonical})")
    if parser.h1 != 1:
        problems.append(f"{rel}: h1이 {parser.h1}개")
    if rel != "404.html" and not parser.og_image:
        problems.append(f"{rel}: og:image 없음")

    for kind, url in parser.assets:
        parsed = urlparse(url)
        if parsed.scheme in ("http", "https") and parsed.netloc not in ALLOWED_EXTERNAL_HOSTS:
            problems.append(f"{rel}: 외부 {kind} 사용 ({url})")

    for href in parser.links:
        target = resolve(href, path.parent)
        if target is not None and not target.exists():
            problems.append(f"{rel}: 깨진 내부 링크 {href} -> {target.relative_to(ROOT)}")


def main() -> int:
    for rel in REQUIRED:
        if not (ROOT / rel).exists():
            problems.append(f"필수 파일 없음: {rel}")

    if (ROOT / "ads.txt").exists():
        ads = (ROOT / "ads.txt").read_text(encoding="utf-8").strip()
        expected = "google.com, pub-5461344534519122, DIRECT, f08c47fec0942fa0"
        if ads != expected:
            problems.append(f"ads.txt 내용이 다름: {ads!r}")

    if (ROOT / "CNAME").exists():
        cname = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
        if cname != "monopoint.app":
            problems.append(f"CNAME 내용이 다름: {cname!r}")

    sitemap = ROOT / "sitemap.xml"
    if sitemap.exists():
        xml = sitemap.read_text(encoding="utf-8")
        if 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"' not in xml:
            problems.append("sitemap.xml: urlset 네임스페이스 없음")
        locs = re.findall(r"<loc>([^<]+)</loc>", xml)
        if not locs:
            problems.append("sitemap.xml: <loc> 없음")
        for loc in locs:
            path = urlparse(loc).path or "/"
            if path == "/":
                continue
            if not (ROOT / path.lstrip("/") / "index.html").exists() and not (ROOT / path.lstrip("/")).exists():
                problems.append(f"sitemap.xml: 실제 파일이 없는 주소 {loc}")
        for html in ROOT.rglob("*.html"):
            rel = html.relative_to(ROOT).as_posix()
            if rel == "404.html" or rel.startswith("scripts/"):
                continue
            if re.match(r"^(google|naver)[0-9a-f]+\.html$", html.name):
                continue
            # meta refresh 리다이렉트 스텁(about.html·articles/*·faq·guide 등)은 사이트맵에 넣지 않는다.
            if re.search(r'http-equiv=["\']refresh["\']', html.read_text(encoding="utf-8"), re.I):
                continue
            page_url = ORIGIN + "/" + ("" if rel == "index.html" else rel.replace("index.html", ""))
            if page_url not in locs:
                notes.append(f"sitemap.xml에 없음: {page_url}")

    for html in sorted(ROOT.rglob("*.html")):
        if ".git" in html.parts:
            continue
        if re.match(r"^(google|naver)[0-9a-f]+\.html$", html.name):
            continue  # 사이트 소유 확인 파일은 검사에서 뺀다
        check_html(html)

    print(f"검사한 HTML: {len(list(ROOT.rglob('*.html')))}개")
    if not (ROOT / "google628442cbb8e980a7.html").exists():
        notes.append("구글 소유 확인 파일(google628442cbb8e980a7.html)이 없다")
    for note in notes:
        print(f"  참고: {note}")
    if problems:
        print("\n문제:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("문제 없음")
    return 0


if __name__ == "__main__":
    sys.exit(main())
