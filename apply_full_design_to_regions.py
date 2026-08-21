from pathlib import Path
import re, html, shutil
from datetime import datetime

ROOT = Path(r"D:\seoul-queens-guide-site")
MAIN = ROOT / "index.html"

base = MAIN.read_text(encoding="utf-8")

# 대표이미지는 모든 하위 페이지에서 보이도록 절대경로 사용
base = base.replace('src="queens-main.png"', 'src="/queens-main.png"')

# 지역 상세페이지용 스타일
extra_css = r'''
/* QUEENS REGION DETAIL START */
.region-detail-head{
  margin-bottom:22px;
}
.region-breadcrumb{
  margin-bottom:10px;
  color:#9db1b7;
  font-size:11px;
}
.region-detail-title{
  margin:5px 0 7px;
  font-size:28px;
}
.region-detail-desc{
  margin:0 0 20px;
  color:#91aab2;
  font-size:13px;
}
.region-detail-grid{
  display:flex;
  flex-wrap:wrap;
  gap:9px;
}
.region-detail-link{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  min-height:42px;
  padding:9px 15px;
  border:1px solid #65344f;
  border-radius:11px;
  background:#29141f;
  color:#f0d6e2;
  font-size:13px;
  font-weight:800;
  transition:.2s;
}
.region-detail-link:hover{
  transform:translateY(-2px);
  background:#b72b70;
  border-color:#f06ba9;
  color:#fff;
}
.region-parent-links{
  display:flex;
  flex-wrap:wrap;
  gap:9px;
  margin-top:20px;
}
.region-parent-links a{
  font-size:12px;
  color:#ff8fc3;
}
/* QUEENS REGION DETAIL END */
'''

if "QUEENS REGION DETAIL START" not in base:
    base = base.replace("</style>", extra_css + "\n</style>", 1)

def clean(x):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(x))).strip()

def extract(pattern, text, default=""):
    m = re.search(pattern, text, re.I | re.S)
    return clean(m.group(1)) if m else default

# 현재 만들어진 지역 전용 페이지에서 지역정보를 먼저 수집
pages = []

for p in ROOT.rglob("index.html"):
    if p == MAIN:
        continue

    old = p.read_text(encoding="utf-8")

    title = extract(r"<title[^>]*>(.*?)</title>", old, "지역 안내 | 퀸즈테라피")
    title = re.sub(r"\s*\|\s*퀸즈테라피\s*$", "", title)

    desc = extract(
        r'<meta\s+name="description"\s+content="([^"]*)"',
        old,
        "퀸즈테라피 지역 안내 페이지입니다."
    )

    h1 = extract(r"<h1[^>]*>(.*?)</h1>", old, "지역 안내")
    crumb = extract(r'<div class="breadcrumb">(.*?)</div>', old, h1)

    links = []
    for href, label in re.findall(
        r'<a\s+class="region-link"\s+href="([^"]+)">(.*?)</a>',
        old,
        re.I | re.S
    ):
        links.append((href, clean(label)))

    pages.append((p, title, desc, h1, crumb, links))

# 백업
stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
BACKUP = Path(r"D:\queens-before-full-region-pages-" + stamp)

for p, *_ in pages:
    rel = p.relative_to(ROOT)
    dest = BACKUP / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(p, dest)

updated = 0
with_children = 0
leaf_pages = 0

for p, title, desc, h1, crumb, links in pages:

    s = base

    # SEO 기본값 지역별 적용
    s = re.sub(
        r"<title>.*?</title>",
        f"<title>{html.escape(title)} | 퀸즈테라피</title>",
        s,
        count=1,
        flags=re.S
    )

    s = re.sub(
        r'<meta\s+name="description"\s+content="[^"]*">',
        f'<meta name="description" content="{html.escape(desc)}">',
        s,
        count=1
    )

    if links:
        buttons = "\n".join(
            f'<a class="region-detail-link" href="{href}">{html.escape(label)}</a>'
            for href, label in links
        )
        guide = "아래에서 원하는 세부 지역을 선택하세요."
        with_children += 1
    else:
        buttons = '''
        <a class="region-detail-link" href="/">퀸즈테라피 메인</a>
        '''
        guide = "현재 지역의 프로그램과 이용 안내를 확인하세요."
        leaf_pages += 1

    region_section = f'''
<section id="area" class="section-soft">
  <div class="wrap">

    <div class="section-head">
      <div class="section-label">REGION GUIDE</div>
      <h2>{html.escape(h1)} 지역 안내</h2>
      <p>{html.escape(guide)}</p>
    </div>

    <div class="area-box">

      <div class="region-detail-head">
        <div class="region-breadcrumb">{html.escape(crumb)}</div>
        <h3 class="region-detail-title">{html.escape(h1)}</h3>
        <p class="region-detail-desc">{html.escape(desc)}</p>
      </div>

      <div class="region-detail-grid">
        {buttons}
      </div>

      <div class="region-parent-links">
        <a href="/">← 퀸즈테라피 메인</a>
      </div>

    </div>

  </div>
</section>
'''

    s, n = re.subn(
        r'<section id="area" class="section-soft">.*?</section>\s*(?=<section id="review")',
        region_section + "\n",
        s,
        count=1,
        flags=re.S
    )

    if n != 1:
        print("지역영역 교체 실패:", p)
        continue

    p.write_text(s, encoding="utf-8")
    updated += 1

print("")
print("=== 전체 지역페이지 메인형 디자인 적용 완료 ===")
print("대상 지역페이지:", len(pages))
print("수정 완료:", updated)
print("하위지역 버튼 있는 페이지:", with_children)
print("최하위 지역페이지:", leaf_pages)
print("대표이미지 절대경로:", base.count('src="/queens-main.png"'))
print("백업:", BACKUP)
print("GitHub push: 아직 하지 않음")
