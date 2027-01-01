# monopoint.app — 실전 IT·업무 자동화 · 디지털 행정 노트

`monopoint.app` 30일 애드센스 성장 계획의 **Day 1(사이트 골격)** 산출물입니다.
기존 3년 다이어리 앱(`/workspace/3year-diary`, 저장소 커밋 `099eac3`)은 건드리지 않았고,
새 콘셉트의 정적 사이트를 이 폴더에 따로 만들었습니다.

- 콘셉트: 사무실에서 실제로 막히는 지점(스프레드시트·PC·파일)과 공공서비스 절차를
  직접 확인해 순서대로 적는 실무 노트
- 구성: HTML 7장(홈·가이드 목록·소개·개인정보처리방침·이용약관·문의·404) + CSS 1장
  + 이미지 2장(favicon, OG) + `ads.txt`·`CNAME`·`robots.txt`·`sitemap.xml`
- 외부 의존: Google AdSense 스크립트 1개뿐. 폰트·프레임워크·분석 도구 없음
  (직접 넣은 스크립트는 코드 복사 버튼 `assets/copy.js` 하나)
- 라이트/다크 모드 대응, 360px 폭까지 확인 가능한 반응형. 메뉴는 CSS로 처리하고
  스크립트는 코드 복사 버튼 하나만 쓴다

## 파일 구성

| 경로 | 역할 |
| --- | --- |
| `index.html` | 홈. 짧은 소개 + 최근 글 3편 |
| `blog/index.html` | 발행한 글 목록 |
| `about/index.html` | 운영자 소개(경력 범위·검증 방식·공개 범위) |
| `privacy/index.html` | 개인정보처리방침(광고 쿠키·호스팅·권리) |
| `terms/index.html` | 이용약관 |
| `contact/index.html` | 문의(이메일만, 양식 없음) |
| `404.html` | GitHub Pages 404 |
| `assets/style.css` | 전체 스타일(라이트/다크, 반응형) |
| `assets/copy.js` | 글 페이지의 `<pre>` 코드 블록에 '복사' 버튼을 붙인다(없어도 본문은 그대로) |
| `assets/og-image.png` | OG 이미지 1200×630 |
| `assets/favicon.svg` | 사이트 아이콘 |
| `ads.txt` | `pub-5461344534519122` |
| `CNAME` | `monopoint.app` |
| `robots.txt`, `sitemap.xml` | 색인용 |
| `google628442cbb8e980a7.html` 등 | 기존 사이트 소유 확인 파일(삭제 금지) |
| `scripts/verify.py` | 로컬 사전 점검(파일·링크·메타) |
| `scripts/sync-preview.mjs`, `scripts/generate-sitemap.mjs` | 기존 배포 워크플로가 호출하는 자리(아래 설명) |
| `Gemfile`, `_config.yml` | 기존 워크플로의 Jekyll 통과 복사용 |
| `docs/pages-static.example.yml` | (선택) Jekyll 없는 정적 배포 워크플로 예시 |

## 기존 배포 워크플로(`pages.yml`)와의 호환

저장소의 `.github/workflows/pages.yml`은 아래 순서로 동작하며, 이 폴더는 그 요구를
그대로 충족합니다. **워크플로 파일을 고치지 않아도 배포됩니다.**

| 워크플로 단계 | 요구 | 이 폴더의 대응 |
| --- | --- | --- |
| `Sync preview collection` | `scripts/sync-preview.mjs` 존재 | 무동작 스크립트(로그만 출력) |
| `Generate sitemap` | `scripts/generate-sitemap.mjs` 존재 | `sitemap.xml`을 새로 만들지 않고 실제 페이지와 대조 검증 |
| `Build with Jekyll` | `Gemfile`, `_config.yml` | front matter 없는 HTML을 그대로 `_site`로 복사 |
| `Verify build output` | `_site/index.html`, `_site/blog/index.html`, `_site/sitemap.xml` | 모두 존재 |
| `Commit published posts` | `_posts/`, `_posts-pending/` 경로 | 빈 디렉터리(`.gitkeep`)로 존재, 변경 없으면 건너뜀 |

이 방식이면 GitHub 연결에 `workflows` 쓰기 권한이 없어도 되고(2026-11-21에 권한 문제로
기존 워크플로를 재사용했던 이력), 이미 한 번 성공한 배포 경로를 그대로 씁니다.
나중에 권한이 생기면 `docs/pages-static.example.yml`로 교체해 Jekyll·Ruby 단계를 없앨 수
있습니다. 단, **둘을 동시에 `.github/workflows/`에 두면 Pages 배포가 충돌합니다.**

## Day 2 배포 절차 (2026-12-04 실행 완료)

```bash
cd /workspace/pognae.github.io
git checkout main && git pull

# 1) 기존 3년 다이어리 파일 제거 (git 이력과 태그에 남는다)
git rm -rq .env.example Gemfile README.md _config.yml _posts _posts-pending \
  about articles contact faq guide index.html package-lock.json package.json \
  postcss.config.js privacy public scripts sitemap.xml src tailwind.config.js \
  terms tsconfig.json vite.config.ts vitest.config.ts

# 2) 새 사이트 복사 (숨김 파일 포함)
cp -a /workspace/monopoint-site/. .

# 3) 확인 후 배포
python3 scripts/verify.py
git add -A
git commit -m "feat: 실전 IT·업무 자동화·디지털 행정 노트로 사이트 전환"
git push origin main
```

2026-12-04 실행 결과: 커밋 `abef454`, Actions 런 `47297178870` build·deploy 성공, 위 주소 전부 200과
없는 주소 404를 실제 도메인에서 확인했다.

## 3년 다이어리 `/diary/` 보존

기존 3년 다이어리 웹앱은 루트에서 `https://monopoint.app/diary/`로 옮겼다.

- 사이트: `/workspace/3year-diary` (저장소 커밋 `099eac3` 기준 빌드 산출물은 `dist/`)
- 배포본: 이 저장소의 `diary/` — `dist/`의 `index.html`·`about`·`articles`·`contact`·`faq`·`guide`·
  `privacy`·`terms`·`assets`·`favicon.svg`·`og-image.png`를 복사하고, `href`/`src`의 `/...`를
  `/diary/...`로, `https://monopoint.app...`을 `https://monopoint.app/diary...`로 바꿔 넣었다.
- 같은 도메인·같은 경로 체계라 브라우저 `localStorage`(`3year-diary:v1:*`)의 일기 데이터는 그대로 이어진다.
- **다시 빌드할 때**는 `VITE_BASE_PATH=/diary/ npm run build`가 필요하다(이 환경에는 `node`가 없어
  2026-12-04에는 기존 `dist/` 산출물을 썼다). 빌드 후에는 같은 경로 치환을 다시 적용하고,
  `diary/404.html`·`CNAME`·`ads.txt`·`robots.txt`·`sitemap.xml`·소유 확인 파일은 `diary/`로 복사하지 않는다.
- `sitemap.xml`에는 `/diary/`와 그 하위 페이지(가이드·FAQ·칼럼 12편 등)도 함께 넣어 두었다.

배포 후 확인할 주소(모두 200이어야 함):
`/`, `/blog/`, `/about/`, `/privacy/`, `/terms/`, `/contact/`, `/ads.txt`,
`/sitemap.xml`, `/robots.txt`, `/assets/style.css`, `/assets/og-image.png`,
없는 주소 하나(404 페이지).

확인 항목: 모바일 폭에서 메뉴·표가 넘치지 않는지, 다크 모드 가독성, `ads.txt` 내용,
HTTPS 유지(Settings → Pages), Actions 워크플로 성공.

## 구URL 리다이렉트 스텁 (2027-01-01 P0)

GitHub Pages에는 서버 리다이렉트가 없으므로 `meta http-equiv="refresh"` + `rel="canonical"` + 안내 링크로 구주소를 보낸다. 리다이렉트 스텁은 `sitemap.xml`에 넣지 않는다.

| 구주소 | 보내는 곳 |
| --- | --- |
| `about.html`·`contact.html`·`privacy.html`·`terms.html` | `/about/`·`/contact/`·`/privacy/`·`/terms/` |
| `articles/<칼럼 슬러그>/` (12편) | `/diary/articles/<슬러그>/` |
| `faq/`·`guide/` | `/diary/faq/`·`/diary/guide/` |

`/articles/*`·`/faq/`·`/guide/`는 3년 다이어리가 루트에 있던 시절(2026-11-21~12-04) sitemap에 올라 있던 주소다. 오래된 `/blog/YYYY/MM/DD/<slug>/` 글과 `/tools/*`·`/categories/`·`/feed/`는 지금 콘텐츠가 없어 404로 두고 서치콘솔 임시 삭제 목록으로 관리한다.

## 글 추가 절차 (Day 4 개편 이후)

1. `/blog/<영문-슬러그>/index.html`을 만든다. 기존 글의 `<head>`(title·description·canonical·OG·TechArticle JSON-LD·BreadcrumbList)를 복사해 값만 바꾼다.
2. 본문은 **"제목 = 검색 키워드, 본문 = 핵심 코드 1개 + 실행 예시(입력→결과) + 주의점 2~3줄"** 구조로 쓴다.
   인사말·서론·"~합니다" 설명서 톤은 넣지 않는다. 실행 결과는 실제로 돌려 본 값만 적는다.
3. 목록(`blog/index.html`)과 홈(`index.html`)의 최근 글에 **실제 발행한 글만** 추가한다. `예정`·`준비 중` 항목은 만들지 않는다.
4. `sitemap.xml`에 새 주소를 넣고 `/`·`/blog/`의 `lastmod`를 발행일로 바꾼다.
5. `python3 scripts/verify.py` → `/workspace/pognae.github.io`로 복사 → 커밋·푸시 → Actions 성공·라이브 200 확인 →
   서치콘솔 URL 검사에서 색인 생성 요청.
6. 쓰는 CSS 클래스: `.shell`·`.page`·`.page-header`·`.post-header`·`.post-body`·`.post-list`·`.post-item`·
   `.label.sql`/`.label.js`·`.well`·`.table-wrap`. 새 클래스를 늘리지 말고 이 안에서 해결한다.
7. 글 페이지 맨 아래 `<script src="/assets/copy.js" defer></script>`를 넣으면 모든 `<pre>`에
   '복사' 버튼이 자동으로 붙는다(체류시간·복붙 편의용, 2026-12-06 추가).

## 로컬 점검

```bash
cd /workspace/monopoint-site
python3 scripts/verify.py          # 필수 파일·메타·내부 링크·외부 리소스 검사
python3 -m http.server 8765        # http://127.0.0.1:8765/ 미리보기
```

`verify.py`는 `ads.txt` 값, `CNAME`, canonical이 `https://monopoint.app`인지, h1 개수,
외부 스크립트(AdSense 외) 사용 여부까지 확인합니다.

## 손대지 말 것

- `ads.txt`의 게시자 ID, `CNAME`, 구글·네이버 소유 확인 파일
- AdSense 계정 메타 태그(`ca-pub-5461344534519122`)
