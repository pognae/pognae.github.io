/**
 * 기존 pages.yml 워크플로의 "Generate sitemap" 단계 자리.
 *
 * monopoint는 빌드 도구가 없고 sitemap.xml을 직접 관리한다. 이 스크립트는
 * 새로 생성하지 않고, sitemap.xml이 실제 페이지와 맞는지만 검사한다.
 *  - <loc> 주소에 해당하는 파일이 없으면 배포를 막는다(exit 1).
 *  - 사이트에 있지만 sitemap.xml에 없는 페이지는 경고만 남긴다.
 */
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';

const root = resolve(process.cwd());
const sitemapPath = join(root, 'sitemap.xml');

if (!existsSync(sitemapPath)) {
  console.error('[sitemap] sitemap.xml이 없습니다.');
  process.exit(1);
}

const xml = readFileSync(sitemapPath, 'utf8');
const locs = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].trim());

if (locs.length === 0) {
  console.error('[sitemap] <loc> 항목이 없습니다.');
  process.exit(1);
}

const toFile = (url) => {
  const path = url.replace(/^https?:\/\/[^/]+/, '') || '/';
  if (path === '/') return join(root, 'index.html');
  return join(root, decodeURIComponent(path).replace(/^\//, ''), 'index.html');
};

const missing = locs.filter((url) => !existsSync(toFile(url)));
if (missing.length) {
  console.error('[sitemap] 실제 파일이 없는 주소:');
  for (const url of missing) console.error(`  - ${url}`);
  process.exit(1);
}

// 사이트의 모든 HTML 중 sitemap에 없는 페이지 확인(404·검증용 제외).
const pages = [];
const walk = (dir) => {
  for (const entry of readdirSync(dir)) {
    if (entry.startsWith('.') || entry === 'scripts' || entry === 'node_modules') continue;
    const full = join(dir, entry);
    if (statSync(full).isDirectory()) walk(full);
    else if (entry.endsWith('.html')) pages.push(relative(root, full).split('\\').join('/'));
  }
};
walk(root);

const covered = new Set(locs.map((url) => toFile(url)));
const skip = (page) => {
  const name = page.split('/').pop() || '';
  return page === '404.html' || /^(google|naver)[0-9a-f]+\.html$/.test(name);
};
const uncovered = pages.filter((p) => !skip(p) && !covered.has(join(root, p)));
for (const page of uncovered) {
  console.warn(`::warning title=sitemap::sitemap.xml에 없는 페이지: ${page}`);
}

console.log(`[sitemap] ${locs.length}개 주소 확인 완료.`);
