from pathlib import Path
import re, html, shutil, os, json
from datetime import datetime

ROOT = Path(r"D:\seoul-queens-guide-site")
SRC  = Path(r"E:\seoul-gyeonggi-incheon-site")

# =========================================================
# 1. 실제 지역 목록
# =========================================================

SEOUL_GU = [
    "강남구","강동구","강북구","강서구","관악구",
    "광진구","구로구","금천구","노원구","도봉구",
    "동대문구","동작구","마포구","서대문구","서초구",
    "성동구","성북구","송파구","양천구","영등포구",
    "용산구","은평구","종로구","중구","중랑구"
]

GYEONGGI_CITIES = [
    "가평군","고양시","과천시","광명시","광주시",
    "구리시","군포시","김포시","남양주시","동두천시",
    "부천시","성남시","수원시","시흥시","안산시",
    "안성시","안양시","양주시","양평군","여주시",
    "연천군","오산시","용인시","의왕시","의정부시",
    "이천시","파주시","평택시","포천시","하남시","화성시"
]

GYEONGGI_DISTRICTS = {
    "고양시": ["고양덕양구","고양일산동구","고양일산서구"],
    "부천시": ["부천소사구","부천오정구","부천원미구"],
    "성남시": ["성남분당구","성남수정구","성남중원구"],
    "수원시": ["수원권선구","수원영통구","수원장안구","수원팔달구"],
    "안산시": ["안산단원구","안산상록구"],
    "안양시": ["안양동안구","안양만안구"],
    "용인시": ["용인기흥구","용인수지구","용인처인구"],
    "화성시": ["화성동탄구","화성만세구","화성병점구","화성효행구"]
}

INCHEON_GU = [
    "강화군","검단구","계양구","남동구","미추홀구",
    "부평구","서구","연수구","영종구","옹진군","제물포구"
]

# =========================================================
# 2. 보조 함수
# =========================================================

def read_text(path):
    for enc in ("utf-8","utf-8-sig","cp949"):
        try:
            return path.read_text(encoding=enc)
        except:
            pass
    return ""

def clean_html(v):
    v = re.sub(r"<[^>]+>", " ", v)
    v = html.unescape(v)
    return re.sub(r"\s+", " ", v).strip()

def get_title_text(folder):
    f = folder / "index.html"
    if not f.exists():
        return ""
    s = read_text(f)

    parts = []
    for pat in (
        r"<title[^>]*>(.*?)</title>",
        r"<h1[^>]*>(.*?)</h1>"
    ):
        m = re.search(pat, s, re.I|re.S)
        if m:
            parts.append(clean_html(m.group(1)))

    return " ".join(parts)

def local_label(folder):
    txt = get_title_text(folder)

    # 동 / 읍 / 면 / 가
    m = re.search(r"([가-힣0-9·]+(?:동|읍|면|가))", txt)
    if m:
        return m.group(1)

    # 폴더명이 한글이면 그대로
    if re.fullmatch(r"[가-힣0-9·\-]+", folder.name):
        return folder.name

    return folder.name

def local_children(folder):
    if not folder.exists():
        return []

    out = []

    for x in folder.iterdir():
        if not x.is_dir():
            continue

        if x.name.lower() in {
            "images","assets","css","js","fonts",
            "swedish","backup","backups"
        }:
            continue

        if not (x / "index.html").exists():
            continue

        label = local_label(x)

        # 실제 읍면동 계열만 우선 허용
        if re.search(r"(동|읍|면|가)$", label):
            out.append((x, label))

    return sorted(out, key=lambda z: z[1])

def city_display(name):
    # 경기에서는 '시'만 화면에서 제거
    return name[:-1] if name.endswith("시") else name

def district_display(city, district):
    # 수원권선구 → 권선구
    prefix = city_display(city)

    if district.startswith(prefix):
        return district[len(prefix):]

    city_full = city[:-1] if city.endswith("시") else city

    if district.startswith(city_full):
        return district[len(city_full):]

    return district

# =========================================================
# 3. 백업
# =========================================================

stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
BACKUP = Path(r"D:\queens-region-backup-" + stamp)
BACKUP.mkdir(parents=True, exist_ok=True)

if (ROOT / "index.html").exists():
    shutil.copy2(ROOT / "index.html", BACKUP / "index.html")

for name in ("seoul","gyeonggi","incheon"):
    old = ROOT / name
    if old.exists():
        shutil.copytree(old, BACKUP / name)

# =========================================================
# 4. 이전 잘못 생성된 지역 폴더 제거
# =========================================================

for name in ("seoul","gyeonggi","incheon"):
    p = ROOT / name
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True)

# =========================================================
# 5. 공통 지역페이지 CSS
# =========================================================

css_dir = ROOT / "assets" / "css"
css_dir.mkdir(parents=True, exist_ok=True)

region_css = r'''
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{
 margin:0;
 font-family:Pretendard,"Noto Sans KR",Arial,sans-serif;
 background:#130b12;
 color:#fff;
 line-height:1.65
}
a{text-decoration:none;color:inherit}
.wrap{width:min(1080px,calc(100% - 30px));margin:auto}
header{
 position:sticky;top:0;z-index:10;
 background:rgba(25,12,22,.94);
 border-bottom:1px solid #4f2940;
 backdrop-filter:blur(10px)
}
.head{
 height:66px;
 display:flex;
 align-items:center;
 justify-content:space-between
}
.logo{
 color:#ff8fc3;
 font-size:18px;
 font-weight:900
}
.back{font-size:12px;color:#caa9ba}
main{padding:56px 0 90px}
.badge{
 display:inline-block;
 padding:6px 11px;
 border-radius:50px;
 background:#48162f;
 color:#ff9dca;
 font-size:10px;
 font-weight:900;
 letter-spacing:1px
}
h1{
 margin:13px 0 7px;
 font-size:clamp(30px,5vw,42px);
 letter-spacing:-1.5px
}
.desc{margin:0 0 28px;color:#bea8b3}
.panel{
 border:1px solid #5a3049;
 border-radius:22px;
 padding:24px;
 background:
 radial-gradient(circle at 90% 0,rgba(255,75,153,.10),transparent 30%),
 #1c1019
}
.region-grid{
 display:flex;
 flex-wrap:wrap;
 gap:9px
}
.region-link{
 display:inline-flex;
 align-items:center;
 justify-content:center;
 min-height:42px;
 padding:9px 15px;
 border-radius:11px;
 border:1px solid #65344f;
 background:#29141f;
 color:#f0d6e2;
 font-size:13px;
 font-weight:800;
 transition:.2s
}
.region-link:hover{
 transform:translateY(-2px);
 background:#b72b70;
 border-color:#f06ba9;
 color:#fff
}
.breadcrumb{
 margin-bottom:18px;
 color:#a98a99;
 font-size:11px
}
.home{
 display:inline-block;
 margin-top:22px;
 color:#ff8fc3;
 font-size:12px;
 font-weight:800
}
.empty{
 color:#987d8a;
 font-size:13px
}
'''
(css_dir / "region.css").write_text(region_css, encoding="utf-8")

# =========================================================
# 6. 페이지 템플릿
# =========================================================

def make_page(title, h1, desc, items, parent_href, parent_name, breadcrumb):
    if items:
        buttons = "\n".join(
            f'<a class="region-link" href="{href}">{html.escape(label)}</a>'
            for label, href in items
        )
    else:
        buttons = '<span class="empty">세부 지역 페이지입니다.</span>'

    return f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | 퀸즈테라피</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="noindex,follow">
<link rel="stylesheet" href="/assets/css/region.css">
</head>
<body>

<header>
 <div class="wrap head">
  <a class="logo" href="/">QUEENS THERAPY</a>
  <a class="back" href="{parent_href}">← {html.escape(parent_name)}</a>
 </div>
</header>

<main>
 <div class="wrap">

  <div class="breadcrumb">{html.escape(breadcrumb)}</div>

  <span class="badge">QUEENS REGION GUIDE</span>

  <h1>{html.escape(h1)}</h1>
  <p class="desc">{html.escape(desc)}</p>

  <div class="panel">
   <div class="region-grid">
    {buttons}
   </div>
  </div>

  <a class="home" href="/">← 퀸즈테라피 메인</a>

 </div>
</main>

</body>
</html>'''

created = 0
dong_pages = 0
warnings = []

# =========================================================
# 7. 서울
# 메인 → 서울/각 구 직접
# 구 → 동
# =========================================================

seoul_root_items = []

for gu in SEOUL_GU:

    source = SRC / gu
    dest = ROOT / "seoul" / gu
    dest.mkdir(parents=True, exist_ok=True)

    if not source.exists():
        warnings.append("서울 원본 없음: " + gu)

    dong_items = []

    for dong_dir, dong_name in local_children(source):

        dd = dest / dong_dir.name
        dd.mkdir(parents=True, exist_ok=True)

        (dd / "index.html").write_text(
            make_page(
                f"{dong_name} 지역 안내",
                dong_name,
                f"서울 {gu} {dong_name} 지역 안내 페이지입니다.",
                [],
                "../",
                gu,
                f"서울 > {gu} > {dong_name}"
            ),
            encoding="utf-8"
        )

        dong_items.append((dong_name, f"./{dong_dir.name}/"))

        created += 1
        dong_pages += 1

    (dest / "index.html").write_text(
        make_page(
            f"{gu} 지역 안내",
            gu,
            f"서울 {gu} 세부 동 지역을 선택하세요.",
            dong_items,
            "../",
            "서울",
            f"서울 > {gu}"
        ),
        encoding="utf-8"
    )

    created += 1

    seoul_root_items.append((gu, f"./{gu}/"))

(ROOT / "seoul" / "index.html").write_text(
    make_page(
        "서울 지역 안내",
        "서울",
        "서울 25개 구에서 원하는 지역을 선택하세요.",
        seoul_root_items,
        "../",
        "메인",
        "서울"
    ),
    encoding="utf-8"
)
created += 1

# =========================================================
# 8. 경기
# 메인 → 경기/수원/성남/이천...
# 구 있는 도시 → 구 → 동
# 구 없는 도시 → 동
# =========================================================

gyeonggi_root_items = []

for city in GYEONGGI_CITIES:

    source_city = SRC / city
    dest_city = ROOT / "gyeonggi" / city
    dest_city.mkdir(parents=True, exist_ok=True)

    display_city = city_display(city)
    city_items = []

    districts = GYEONGGI_DISTRICTS.get(city, [])

    if districts:

        for district in districts:

            source_district = SRC / district
            dest_district = dest_city / district
            dest_district.mkdir(parents=True, exist_ok=True)

            district_name = district_display(city, district)

            if not source_district.exists():
                warnings.append("경기 구 원본 없음: " + district)

            dong_items = []

            for dong_dir, dong_name in local_children(source_district):

                dd = dest_district / dong_dir.name
                dd.mkdir(parents=True, exist_ok=True)

                (dd / "index.html").write_text(
                    make_page(
                        f"{display_city} {district_name} {dong_name} 지역 안내",
                        dong_name,
                        f"경기 {display_city} {district_name} {dong_name} 지역 안내 페이지입니다.",
                        [],
                        "../",
                        district_name,
                        f"경기 > {display_city} > {district_name} > {dong_name}"
                    ),
                    encoding="utf-8"
                )

                dong_items.append((dong_name, f"./{dong_dir.name}/"))

                created += 1
                dong_pages += 1

            (dest_district / "index.html").write_text(
                make_page(
                    f"{display_city} {district_name} 지역 안내",
                    district_name,
                    f"{display_city} {district_name} 세부 동 지역을 선택하세요.",
                    dong_items,
                    "../",
                    display_city,
                    f"경기 > {display_city} > {district_name}"
                ),
                encoding="utf-8"
            )

            created += 1
            city_items.append((district_name, f"./{district}/"))

    else:

        if not source_city.exists():
            warnings.append("경기 원본 없음: " + city)

        for dong_dir, dong_name in local_children(source_city):

            dd = dest_city / dong_dir.name
            dd.mkdir(parents=True, exist_ok=True)

            (dd / "index.html").write_text(
                make_page(
                    f"{display_city} {dong_name} 지역 안내",
                    dong_name,
                    f"경기 {display_city} {dong_name} 지역 안내 페이지입니다.",
                    [],
                    "../",
                    display_city,
                    f"경기 > {display_city} > {dong_name}"
                ),
                encoding="utf-8"
            )

            city_items.append((dong_name, f"./{dong_dir.name}/"))

            created += 1
            dong_pages += 1

    (dest_city / "index.html").write_text(
        make_page(
            f"{display_city} 지역 안내",
            display_city,
            f"경기 {display_city} 세부 지역을 선택하세요.",
            city_items,
            "../",
            "경기",
            f"경기 > {display_city}"
        ),
        encoding="utf-8"
    )

    created += 1
    gyeonggi_root_items.append((display_city, f"./{city}/"))

(ROOT / "gyeonggi" / "index.html").write_text(
    make_page(
        "경기 지역 안내",
        "경기",
        "경기 주요 도시에서 원하는 지역을 선택하세요.",
        gyeonggi_root_items,
        "../",
        "메인",
        "경기"
    ),
    encoding="utf-8"
)
created += 1

# =========================================================
# 9. 인천
# 메인 → 인천
# 인천 → 구·군
# 구·군 → 동·읍·면
# =========================================================

incheon_items = []

for gu in INCHEON_GU:

    source = SRC / gu
    dest = ROOT / "incheon" / gu
    dest.mkdir(parents=True, exist_ok=True)

    if not source.exists():
        warnings.append("인천 원본 없음: " + gu)

    local_items = []

    for dong_dir, dong_name in local_children(source):

        dd = dest / dong_dir.name
        dd.mkdir(parents=True, exist_ok=True)

        (dd / "index.html").write_text(
            make_page(
                f"인천 {gu} {dong_name} 지역 안내",
                dong_name,
                f"인천 {gu} {dong_name} 지역 안내 페이지입니다.",
                [],
                "../",
                gu,
                f"인천 > {gu} > {dong_name}"
            ),
            encoding="utf-8"
        )

        local_items.append((dong_name, f"./{dong_dir.name}/"))

        created += 1
        dong_pages += 1

    (dest / "index.html").write_text(
        make_page(
            f"인천 {gu} 지역 안내",
            gu,
            f"인천 {gu} 세부 지역을 선택하세요.",
            local_items,
            "../",
            "인천",
            f"인천 > {gu}"
        ),
        encoding="utf-8"
    )

    created += 1
    incheon_items.append((gu, f"./{gu}/"))

(ROOT / "incheon" / "index.html").write_text(
    make_page(
        "인천 지역 안내",
        "인천",
        "인천 구·군을 선택한 뒤 세부 지역으로 이동하세요.",
        incheon_items,
        "../",
        "메인",
        "인천"
    ),
    encoding="utf-8"
)
created += 1

# =========================================================
# 10. 메인페이지 지역 링크
# =========================================================

main = ROOT / "index.html"
s = main.read_text(encoding="utf-8")

def links(items):
    return "\n".join(
        f'<a class="region-direct-link" href="{href}">{html.escape(label)}</a>'
        for label, href in items
    )

main_seoul = [
    ("서울","./seoul/")
] + [
    (gu, f"./seoul/{gu}/")
    for gu in SEOUL_GU
]

main_gyeonggi = [
    ("경기","./gyeonggi/")
] + [
    (city_display(city), f"./gyeonggi/{city}/")
    for city in GYEONGGI_CITIES
]

new_area = f'''
<section id="area" class="section-soft">
 <div class="wrap">

  <div class="section-head">
   <div class="section-label">METRO AREA</div>
   <h2>서울·경기·인천 세부지역</h2>
   <p>원하는 지역을 선택하면 세부 지역 안내로 연결됩니다.</p>
  </div>

  <div class="area-box region-main-box">

   <div class="region-main-group">
    <h3>서울 세부지역</h3>
    <div class="region-direct-grid">
     {links(main_seoul)}
    </div>
   </div>

   <div class="region-main-group">
    <h3>경기 세부지역</h3>
    <div class="region-direct-grid">
     {links(main_gyeonggi)}
    </div>
   </div>

   <div class="region-main-group">
    <h3>인천 세부지역</h3>
    <div class="region-direct-grid">
     <a class="region-direct-link region-incheon-main"
        href="./incheon/">인천</a>
    </div>
   </div>

  </div>
 </div>
</section>
'''

pattern = r'<section id="area" class="section-soft">.*?</section>\s*(?=<section id="review")'

s, area_changed = re.subn(
    pattern,
    new_area + "\n",
    s,
    count=1,
    flags=re.S
)

# 이전 지역 CSS 제거
s = re.sub(
    r'/\* QUEENS REGION MAIN START \*/.*?/\* QUEENS REGION MAIN END \*/',
    '',
    s,
    flags=re.S
)

main_css = r'''
/* QUEENS REGION MAIN START */
.region-main-box{
 display:grid;
 gap:28px
}
.region-main-group{
 padding-bottom:25px;
 border-bottom:1px solid #344049
}
.region-main-group:last-child{
 padding-bottom:0;
 border-bottom:0
}
.region-main-group h3{
 margin:0 0 13px;
 font-size:18px
}
.region-direct-grid{
 display:flex;
 flex-wrap:wrap;
 gap:9px
}
.region-direct-link{
 display:inline-flex;
 align-items:center;
 justify-content:center;
 min-height:40px;
 padding:8px 14px;
 border:1px solid #63344f;
 border-radius:11px;
 background:#29141f;
 color:#efd9e4;
 font-size:12px;
 font-weight:850;
 transition:.2s
}
.region-direct-link:hover{
 background:#b72b70;
 border-color:#ef68a8;
 color:white;
 transform:translateY(-2px)
}
.region-incheon-main{
 min-width:110px;
 background:#ae2a69;
 border-color:#e45c9e;
 color:white
}
/* QUEENS REGION MAIN END */
'''

s = s.replace("</style>", main_css + "\n</style>", 1)

main.write_text(s, encoding="utf-8")

# =========================================================
# 11. 구조 검증
# =========================================================

all_indexes = list(ROOT.rglob("index.html"))

broken = []

href_re = re.compile(r'href="([^"]+)"')

for page in all_indexes:

    text = read_text(page)

    for href in href_re.findall(text):

        if href.startswith((
            "http://","https://","tel:","sms:",
            "mailto:","#","javascript:"
        )):
            continue

        href_clean = href.split("#")[0].split("?")[0]

        if not href_clean:
            continue

        if href_clean.startswith("/"):
            target = ROOT / href_clean.lstrip("/")
        else:
            target = page.parent / href_clean

        target = target.resolve()

        if target.is_dir():
            target = target / "index.html"

        if not target.exists():
            broken.append((str(page.relative_to(ROOT)), href))

# =========================================================
# 12. 결과
# =========================================================

print("")
print("=== 퀸즈 지역 구조 생성 및 검증 완료 ===")
print("서울 구:", len(SEOUL_GU))
print("경기 시·군:", len(GYEONGGI_CITIES))
print("경기 구:", sum(len(v) for v in GYEONGGI_DISTRICTS.values()))
print("인천 구·군:", len(INCHEON_GU))
print("생성 지역 페이지:", created)
print("읍면동 페이지:", dong_pages)
print("전체 index.html:", len(all_indexes))
print("메인 지역 섹션 교체:", area_changed)
print("깨진 내부링크:", len(broken))
print("원본 누락 경고:", len(warnings))
print("백업:", BACKUP)

if warnings:
    print("")
    print("=== 원본 누락 ===")
    for x in warnings:
        print(x)

if broken:
    print("")
    print("=== 깨진 링크 처음 20개 ===")
    for x in broken[:20]:
        print(x[0], "->", x[1])

print("")
print("=== 대표 연결 구조 ===")
print("메인 → 구로구 → 구로구 동")
print("메인 → 성남 → 분당구 → 분당구 동")
print("메인 → 이천 → 이천 동")
print("메인 → 인천 → 인천 구·군 → 동·읍·면")
print("")
print("GitHub push: 아직 하지 않음")
