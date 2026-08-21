from pathlib import Path
import re, html, shutil

ROOT = Path.cwd()

# 기존 지역 구조 원본 자동 탐색
candidates = [
    Path(r"E:\seoul-gyeonggi-incheon-site"),
    Path(r"D:\seoul-gyeonggi-incheon-site"),
    Path(r"F:\seoul-gyeonggi-incheon-site"),
]
SRC = next((p for p in candidates if p.exists()), None)

if not SRC:
    raise SystemExit("기존 지역 원본 폴더를 찾지 못했습니다.")

def read_html(p):
    for enc in ("utf-8", "utf-8-sig", "cp949"):
        try:
            return p.read_text(encoding=enc)
        except:
            pass
    return ""

def text_from_html(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()

def source_text(folder):
    p = folder / "index.html"
    if not p.exists():
        return ""
    s = read_html(p)
    parts = []
    for pat in (r"<title[^>]*>(.*?)</title>", r"<h1[^>]*>(.*?)</h1>"):
        m = re.search(pat, s, re.I | re.S)
        if m:
            parts.append(text_from_html(m.group(1)))
    return " ".join(parts)

def label_gu(folder):
    t = source_text(folder)
    m = re.search(r"([가-힣0-9·]+(?:구|군))", t)
    return m.group(1) if m else folder.name

def label_local(folder):
    t = source_text(folder)
    m = re.search(r"([가-힣0-9·]+(?:동|읍|면|가))", t)
    return m.group(1) if m else folder.name

def label_city(folder):
    t = source_text(folder)

    # '수원시 출장...' / '수원 출장...' 모두 대응
    m = re.search(r"([가-힣]{2,12})(?:시)?\s*(?:출장|마사지|지역|테라피)", t)
    if m:
        name = m.group(1)
    else:
        m = re.search(r"([가-힣]{2,12}(?:시|군))", t)
        name = m.group(1) if m else folder.name

    # 경기 도시명에서는 '시'만 제거
    if name.endswith("시"):
        name = name[:-1]
    return name

def child_dirs(folder):
    if not folder.exists():
        return []
    return sorted(
        [x for x in folder.iterdir()
         if x.is_dir() and (x / "index.html").exists()],
        key=lambda x: x.name
    )

def rel_href(from_dir, target):
    return Path(
        *Path(
            re.sub(r"\\", "/", str(target.relative_to(ROOT)))
        ).parts
    ).as_posix()

def page_template(title, heading, description, items, parent_href, parent_label):
    buttons = "\n".join(
        f'<a class="region-btn" href="{href}">{html.escape(label)}</a>'
        for label, href in items
    )

    if not buttons:
        buttons = '<span class="empty">세부 지역 안내 준비 중</span>'

    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | 퀸즈테라피</title>
<meta name="description" content="{html.escape(description)}">
<meta name="robots" content="noindex,follow">
<style>
*{{box-sizing:border-box}}
body{{
  margin:0;
  font-family:Pretendard,"Noto Sans KR",Arial,sans-serif;
  background:#100a12;
  color:#fff;
}}
a{{text-decoration:none;color:inherit}}
.wrap{{width:min(1080px,calc(100% - 30px));margin:auto}}
header{{
  border-bottom:1px solid #47263d;
  background:#170d16;
}}
.header-inner{{
  height:66px;display:flex;align-items:center;justify-content:space-between;
}}
.logo{{font-size:19px;font-weight:900;color:#ff8fc3}}
.back{{font-size:13px;color:#d6afc2}}
main{{padding:55px 0 90px}}
.badge{{
  display:inline-block;padding:6px 11px;border-radius:99px;
  background:#47172f;color:#ff9bca;font-size:11px;font-weight:800;
}}
h1{{font-size:36px;margin:14px 0 8px}}
.desc{{color:#bca5b1;margin:0 0 30px}}
.region-panel{{
  padding:25px;border:1px solid #553047;border-radius:22px;
  background:linear-gradient(145deg,#1f111c,#150c14);
}}
.region-grid{{display:flex;flex-wrap:wrap;gap:9px}}
.region-btn{{
  padding:11px 15px;border:1px solid #663852;border-radius:12px;
  background:#281421;color:#f2d6e4;font-size:13px;
}}
.region-btn:hover{{background:#b72c70;border-color:#e55b9e;color:white}}
.empty{{color:#927685}}
.home{{
  display:inline-block;margin-top:24px;color:#ff8fc3;font-size:13px;
}}
</style>
</head>
<body>
<header>
  <div class="wrap header-inner">
    <a class="logo" href="{parent_href}">QUEENS THERAPY</a>
    <a class="back" href="{parent_href}">← {html.escape(parent_label)}</a>
  </div>
</header>
<main>
  <div class="wrap">
    <span class="badge">QUEENS REGION GUIDE</span>
    <h1>{html.escape(heading)}</h1>
    <p class="desc">{html.escape(description)}</p>

    <div class="region-panel">
      <div class="region-grid">
        {buttons}
      </div>
    </div>

    <a class="home" href="/">← 메인으로 돌아가기</a>
  </div>
</main>
</body>
</html>'''

created = 0
links_count = 0

# 기존 생성 지역 폴더 제거 후 새로 생성
for name in ("seoul", "gyeonggi", "incheon"):
    dst = ROOT / name
    if dst.exists():
        shutil.rmtree(dst)

# ------------------------------------------------
# 서울
# ------------------------------------------------
src_seoul = SRC / "seoul"
dst_seoul = ROOT / "seoul"
dst_seoul.mkdir(parents=True)

seoul_gu = child_dirs(src_seoul)

seoul_root_items = []
for gu in seoul_gu:
    gu_label = label_gu(gu)
    gu_dst = dst_seoul / gu.name
    gu_dst.mkdir(parents=True)

    dongs = child_dirs(gu)
    dong_items = []

    for dong in dongs:
        dong_label = label_local(dong)
        dong_dst = gu_dst / dong.name
        dong_dst.mkdir(parents=True)

        (dong_dst / "index.html").write_text(
            page_template(
                f"{dong_label} 지역 안내",
                dong_label,
                f"{gu_label} {dong_label} 지역 안내 페이지입니다.",
                [],
                "../",
                gu_label
            ),
            encoding="utf-8"
        )
        created += 1
        links_count += 1
        dong_items.append((dong_label, f"./{dong.name}/"))

    (gu_dst / "index.html").write_text(
        page_template(
            f"{gu_label} 지역 안내",
            gu_label,
            f"{gu_label} 세부 동 지역을 선택하세요.",
            dong_items,
            "../",
            "서울"
        ),
        encoding="utf-8"
    )
    created += 1
    seoul_root_items.append((gu_label, f"./{gu.name}/"))

(dst_seoul / "index.html").write_text(
    page_template(
        "서울 지역 안내",
        "서울",
        "서울 25개 구에서 원하는 지역을 선택하세요.",
        seoul_root_items,
        "../",
        "메인"
    ),
    encoding="utf-8"
)
created += 1

# ------------------------------------------------
# 경기
# ------------------------------------------------
src_gyeonggi = SRC / "gyeonggi"
dst_gyeonggi = ROOT / "gyeonggi"
dst_gyeonggi.mkdir(parents=True)

gyeonggi_cities = child_dirs(src_gyeonggi)
gyeonggi_root_items = []

for city in gyeonggi_cities:
    city_label = label_city(city)
    city_dst = dst_gyeonggi / city.name
    city_dst.mkdir(parents=True)

    level2 = child_dirs(city)

    # 구 폴더와 바로 동 폴더 분류
    gu_dirs = []
    direct_local_dirs = []

    for c in level2:
        txt = source_text(c)
        if re.search(r"[가-힣0-9·]+구", txt):
            gu_dirs.append(c)
        else:
            direct_local_dirs.append(c)

    city_items = []

    # 구가 있는 도시
    for gu in gu_dirs:
        gu_label = label_gu(gu)
        gu_dst = city_dst / gu.name
        gu_dst.mkdir(parents=True)

        dong_items = []
        for dong in child_dirs(gu):
            dong_label = label_local(dong)
            dong_dst = gu_dst / dong.name
            dong_dst.mkdir(parents=True)

            (dong_dst / "index.html").write_text(
                page_template(
                    f"{dong_label} 지역 안내",
                    dong_label,
                    f"{city_label} {gu_label} {dong_label} 지역 안내 페이지입니다.",
                    [],
                    "../",
                    gu_label
                ),
                encoding="utf-8"
            )
            created += 1
            links_count += 1
            dong_items.append((dong_label, f"./{dong.name}/"))

        (gu_dst / "index.html").write_text(
            page_template(
                f"{city_label} {gu_label} 지역 안내",
                gu_label,
                f"{city_label} {gu_label} 세부 동 지역을 선택하세요.",
                dong_items,
                "../",
                city_label
            ),
            encoding="utf-8"
        )
        created += 1
        city_items.append((gu_label, f"./{gu.name}/"))

    # 구가 없는 도시 → 바로 동/읍/면
    for dong in direct_local_dirs:
        dong_label = label_local(dong)
        dong_dst = city_dst / dong.name
        dong_dst.mkdir(parents=True)

        (dong_dst / "index.html").write_text(
            page_template(
                f"{city_label} {dong_label} 지역 안내",
                dong_label,
                f"{city_label} {dong_label} 지역 안내 페이지입니다.",
                [],
                "../",
                city_label
            ),
            encoding="utf-8"
        )
        created += 1
        links_count += 1
        city_items.append((dong_label, f"./{dong.name}/"))

    (city_dst / "index.html").write_text(
        page_template(
            f"{city_label} 지역 안내",
            city_label,
            f"{city_label} 세부 지역을 선택하세요.",
            city_items,
            "../",
            "경기"
        ),
        encoding="utf-8"
    )
    created += 1
    gyeonggi_root_items.append((city_label, f"./{city.name}/"))

(dst_gyeonggi / "index.html").write_text(
    page_template(
        "경기 지역 안내",
        "경기",
        "경기 주요 도시에서 원하는 지역을 선택하세요.",
        gyeonggi_root_items,
        "../",
        "메인"
    ),
    encoding="utf-8"
)
created += 1

# ------------------------------------------------
# 인천
# ------------------------------------------------
src_incheon = SRC / "incheon"
dst_incheon = ROOT / "incheon"
dst_incheon.mkdir(parents=True)

incheon_gu = child_dirs(src_incheon)
incheon_root_items = []

for gu in incheon_gu:
    gu_label = label_gu(gu)
    gu_dst = dst_incheon / gu.name
    gu_dst.mkdir(parents=True)

    local_items = []
    for dong in child_dirs(gu):
        dong_label = label_local(dong)
        dong_dst = gu_dst / dong.name
        dong_dst.mkdir(parents=True)

        (dong_dst / "index.html").write_text(
            page_template(
                f"인천 {gu_label} {dong_label} 지역 안내",
                dong_label,
                f"인천 {gu_label} {dong_label} 지역 안내 페이지입니다.",
                [],
                "../",
                gu_label
            ),
            encoding="utf-8"
        )
        created += 1
        links_count += 1
        local_items.append((dong_label, f"./{dong.name}/"))

    (gu_dst / "index.html").write_text(
        page_template(
            f"인천 {gu_label} 지역 안내",
            gu_label,
            f"인천 {gu_label} 세부 지역을 선택하세요.",
            local_items,
            "../",
            "인천"
        ),
        encoding="utf-8"
    )
    created += 1
    incheon_root_items.append((gu_label, f"./{gu.name}/"))

(dst_incheon / "index.html").write_text(
    page_template(
        "인천 지역 안내",
        "인천",
        "인천 구·군을 선택한 뒤 세부 지역으로 이동하세요.",
        incheon_root_items,
        "../",
        "메인"
    ),
    encoding="utf-8"
)
created += 1

# ------------------------------------------------
# 메인 지역 섹션 교체
# ------------------------------------------------
main = ROOT / "index.html"
s = main.read_text(encoding="utf-8")

seoul_buttons = [
    ('서울', './seoul/')
] + [
    (label_gu(x), f'./seoul/{x.name}/')
    for x in seoul_gu
]

gyeonggi_buttons = [
    ('경기', './gyeonggi/')
] + [
    (label_city(x), f'./gyeonggi/{x.name}/')
    for x in gyeonggi_cities
]

def buttons(items):
    return "\n".join(
        f'<a class="region-direct-link" href="{href}">{html.escape(label)}</a>'
        for label, href in items
    )

new_area = f'''<section id="area" class="section-soft">
  <div class="wrap">
    <div class="section-head">
      <div class="section-label">METRO AREA</div>
      <h2>서울·경기·인천 세부지역</h2>
      <p>원하는 지역을 선택하면 해당 지역의 세부 동 안내로 연결됩니다.</p>
    </div>

    <div class="area-box region-main-box">

      <div class="region-main-group">
        <h3>서울 세부지역</h3>
        <div class="region-direct-grid">
          {buttons(seoul_buttons)}
        </div>
      </div>

      <div class="region-main-group">
        <h3>경기 세부지역</h3>
        <div class="region-direct-grid">
          {buttons(gyeonggi_buttons)}
        </div>
      </div>

      <div class="region-main-group">
        <h3>인천 세부지역</h3>
        <div class="region-direct-grid">
          <a class="region-direct-link region-incheon-main" href="./incheon/">인천</a>
        </div>
      </div>

    </div>
  </div>
</section>'''

pattern = r'<section id="area" class="section-soft">.*?</section>\s*(?=<section id="review")'
s, changed = re.subn(pattern, new_area + "\n", s, count=1, flags=re.S)

# 지역 버튼 CSS
s = re.sub(
    r'/\* QUEENS REGION MAIN START \*/.*?/\* QUEENS REGION MAIN END \*/',
    '',
    s,
    flags=re.S
)

region_css = r'''
    /* QUEENS REGION MAIN START */
    .region-main-box{
      display:grid;
      gap:28px;
    }
    .region-main-group{
      padding-bottom:24px;
      border-bottom:1px solid #29444d;
    }
    .region-main-group:last-child{
      border-bottom:0;
      padding-bottom:0;
    }
    .region-main-group h3{
      margin:0 0 13px;
      font-size:18px;
      color:#fff;
    }
    .region-direct-grid{
      display:flex;
      flex-wrap:wrap;
      gap:9px;
    }
    .region-direct-link{
      display:inline-flex;
      align-items:center;
      justify-content:center;
      min-height:40px;
      padding:8px 14px;
      border:1px solid #4d3a49;
      border-radius:11px;
      background:#20131e;
      color:#ead9e1;
      font-size:12px;
      font-weight:800;
      transition:.2s;
    }
    .region-direct-link:hover{
      transform:translateY(-2px);
      border-color:#e05296;
      background:#9d275f;
      color:#fff;
    }
    .region-incheon-main{
      min-width:110px;
      background:#a92d67;
      border-color:#e0599a;
      color:#fff;
    }
    /* QUEENS REGION MAIN END */
'''

s = s.replace("</style>", region_css + "\n</style>", 1)
main.write_text(s, encoding="utf-8")

print("=== 퀸즈 지역 구조 생성 완료 ===")
print("원본 지역 폴더:", SRC)
print("메인 지역 섹션 교체:", changed)
print("서울 구:", len(seoul_gu))
print("경기 시·군:", len(gyeonggi_cities))
print("인천 구·군:", len(incheon_gu))
print("생성된 지역 index.html:", created)
print("생성된 세부지역 링크:", links_count)
print("GitHub 업로드: 아직 안 함")
