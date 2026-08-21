from pathlib import Path
import re, html, shutil

ROOT = Path(r"D:\seoul-queens-guide-site")
SRC  = Path(r"E:\seoul-gyeonggi-incheon-site")

SEOUL_GU = [
"강남구","강동구","강북구","강서구","관악구","광진구","구로구","금천구",
"노원구","도봉구","동대문구","동작구","마포구","서대문구","서초구",
"성동구","성북구","송파구","양천구","영등포구","용산구","은평구",
"종로구","중구","중랑구"
]

GYEONGGI_CITIES = [
"가평군","고양시","과천시","광명시","광주시","구리시","군포시","김포시",
"남양주시","동두천시","부천시","성남시","수원시","시흥시","안산시",
"안성시","안양시","양주시","양평군","여주시","연천군","오산시","용인시",
"의왕시","의정부시","이천시","파주시","평택시","포천시","하남시","화성시"
]

GYEONGGI_DISTRICTS = {
"고양시":["고양덕양구","고양일산동구","고양일산서구"],
"부천시":["부천소사구","부천오정구","부천원미구"],
"성남시":["성남분당구","성남수정구","성남중원구"],
"수원시":["수원권선구","수원영통구","수원장안구","수원팔달구"],
"안산시":["안산단원구","안산상록구"],
"안양시":["안양동안구","안양만안구"],
"용인시":["용인기흥구","용인수지구","용인처인구"],
"화성시":["화성동탄구","화성만세구","화성병점구","화성효행구"]
}

INCHEON_GU = [
"강화군","검단구","계양구","남동구","미추홀구","부평구",
"서구","연수구","영종구","옹진군","제물포구"
]

def read_file(p):
    for enc in ("utf-8","utf-8-sig","cp949"):
        try:
            return p.read_text(encoding=enc)
        except:
            pass
    return ""

def strip_tags(x):
    x = re.sub(r"<[^>]+>", " ", x)
    x = html.unescape(x)
    return re.sub(r"\s+", " ", x).strip()

def label_from_folder(folder):
    f = folder / "index.html"
    if f.exists():
        s = read_file(f)
        for pat in (r"<title[^>]*>(.*?)</title>", r"<h1[^>]*>(.*?)</h1>"):
            m = re.search(pat, s, re.I|re.S)
            if m:
                txt = strip_tags(m.group(1))
                x = re.search(r"([가-힣0-9·]+(?:동|읍|면|가))", txt)
                if x:
                    return x.group(1)
    return folder.name

def children(folder):
    if not folder.exists():
        return []
    out=[]
    for p in folder.iterdir():
        if not p.is_dir() or not (p/"index.html").exists():
            continue
        if p.name.lower() in ("images","assets","css","js","swedish"):
            continue
        label=label_from_folder(p)
        if re.search(r"(동|읍|면|가)$",label):
            out.append((p,label))
    return sorted(out,key=lambda x:x[1])

def city_name(x):
    return x[:-1] if x.endswith("시") else x

def district_name(city,d):
    prefix=city_name(city)
    if d.startswith(prefix):
        return d[len(prefix):]
    return d

def page(title,h1,desc,items,parent,parent_label,crumb):
    buttons = "\n".join(
        f'<a class="region-link" href="{href}">{html.escape(name)}</a>'
        for name,href in items
    )
    if not buttons:
        buttons='<span class="empty">세부 지역 안내 페이지입니다.</span>'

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
<a class="back" href="{parent}">← {html.escape(parent_label)}</a>
</div>
</header>
<main>
<div class="wrap">
<div class="breadcrumb">{html.escape(crumb)}</div>
<span class="badge">QUEENS REGION GUIDE</span>
<h1>{html.escape(h1)}</h1>
<p class="desc">{html.escape(desc)}</p>
<div class="panel"><div class="region-grid">{buttons}</div></div>
<a class="home" href="/">← 퀸즈테라피 메인</a>
</div>
</main>
</body>
</html>'''

# 기존 잘못 만든 영문 중첩 구조 제거
for x in ("seoul","gyeonggi","incheon"):
    p=ROOT/x
    if p.exists():
        shutil.rmtree(p)

# 이번에 사용할 최상위 지역폴더 모두 초기화
targets=set(["서울","경기","인천"]+SEOUL_GU+GYEONGGI_CITIES+INCHEON_GU)
for arr in GYEONGGI_DISTRICTS.values():
    targets.update(arr)

for name in targets:
    p=ROOT/name
    if p.exists():
        shutil.rmtree(p)

cssdir=ROOT/"assets"/"css"
cssdir.mkdir(parents=True,exist_ok=True)

(cssdir/"region.css").write_text(r'''
*{box-sizing:border-box}
body{margin:0;font-family:Pretendard,"Noto Sans KR",Arial,sans-serif;background:#130b12;color:#fff;line-height:1.65}
a{text-decoration:none;color:inherit}
.wrap{width:min(1080px,calc(100% - 30px));margin:auto}
header{background:#190c16;border-bottom:1px solid #512940}
.head{height:66px;display:flex;align-items:center;justify-content:space-between}
.logo{font-size:18px;font-weight:900;color:#ff86bd}
.back{font-size:12px;color:#cba9ba}
main{padding:55px 0 90px}
.breadcrumb{font-size:11px;color:#9f8491;margin-bottom:18px}
.badge{display:inline-block;padding:6px 11px;border-radius:30px;background:#4b1631;color:#ff9bc9;font-size:10px;font-weight:900}
h1{font-size:38px;margin:13px 0 7px}
.desc{color:#bea5b2;margin:0 0 28px}
.panel{padding:24px;border:1px solid #593047;border-radius:22px;background:#1d1019}
.region-grid{display:flex;flex-wrap:wrap;gap:9px}
.region-link{padding:10px 15px;border:1px solid #683650;border-radius:11px;background:#29141f;color:#f0d6e2;font-size:13px;font-weight:800}
.region-link:hover{background:#b62c70;border-color:#ec67a7;color:#fff}
.home{display:inline-block;margin-top:23px;color:#ff88be;font-size:12px;font-weight:800}
.empty{color:#967a88}
''',encoding="utf-8")

created=0
locals_count=0

# =====================
# 서울
# =====================
seoul_items=[]

for gu in SEOUL_GU:
    dest=ROOT/gu
    dest.mkdir(parents=True,exist_ok=True)

    dong_items=[]
    for srcdong,label in children(SRC/gu):
        dd=dest/srcdong.name
        dd.mkdir(parents=True,exist_ok=True)
        (dd/"index.html").write_text(
            page(
                f"{label} 지역 안내",
                label,
                f"서울 {gu} {label} 지역 안내 페이지입니다.",
                [],
                "../",gu,
                f"서울 > {gu} > {label}"
            ),encoding="utf-8"
        )
        dong_items.append((label,f"./{srcdong.name}/"))
        created+=1
        locals_count+=1

    (dest/"index.html").write_text(
        page(
            f"{gu} 지역 안내",
            gu,
            f"서울 {gu} 세부 동을 선택하세요.",
            dong_items,
            "/서울/","서울",
            f"서울 > {gu}"
        ),encoding="utf-8"
    )
    created+=1
    seoul_items.append((gu,f"/{gu}/"))

(ROOT/"서울").mkdir(parents=True,exist_ok=True)
(ROOT/"서울"/"index.html").write_text(
    page(
        "서울 지역 안내","서울",
        "서울 25개 구에서 원하는 지역을 선택하세요.",
        seoul_items,
        "/","메인","서울"
    ),encoding="utf-8"
)
created+=1

# =====================
# 경기
# =====================
gyeonggi_items=[]

for city in GYEONGGI_CITIES:
    display=city_name(city)
    citydest=ROOT/city
    citydest.mkdir(parents=True,exist_ok=True)
    cityitems=[]

    districts=GYEONGGI_DISTRICTS.get(city,[])

    if districts:
        for d in districts:
            ddisplay=district_name(city,d)
            ddest=ROOT/d
            ddest.mkdir(parents=True,exist_ok=True)

            dongitems=[]
            for srcdong,label in children(SRC/d):
                target=ddest/srcdong.name
                target.mkdir(parents=True,exist_ok=True)
                (target/"index.html").write_text(
                    page(
                        f"{display} {ddisplay} {label} 지역 안내",
                        label,
                        f"경기 {display} {ddisplay} {label} 지역 안내 페이지입니다.",
                        [],
                        "../",ddisplay,
                        f"경기 > {display} > {ddisplay} > {label}"
                    ),encoding="utf-8"
                )
                dongitems.append((label,f"./{srcdong.name}/"))
                created+=1
                locals_count+=1

            (ddest/"index.html").write_text(
                page(
                    f"{display} {ddisplay} 지역 안내",
                    ddisplay,
                    f"{display} {ddisplay} 세부 동을 선택하세요.",
                    dongitems,
                    f"/{city}/",display,
                    f"경기 > {display} > {ddisplay}"
                ),encoding="utf-8"
            )
            created+=1

            cityitems.append((ddisplay,f"/{d}/"))

    else:
        for srcdong,label in children(SRC/city):
            target=citydest/srcdong.name
            target.mkdir(parents=True,exist_ok=True)
            (target/"index.html").write_text(
                page(
                    f"{display} {label} 지역 안내",
                    label,
                    f"경기 {display} {label} 지역 안내 페이지입니다.",
                    [],
                    "../",display,
                    f"경기 > {display} > {label}"
                ),encoding="utf-8"
            )
            cityitems.append((label,f"./{srcdong.name}/"))
            created+=1
            locals_count+=1

    (citydest/"index.html").write_text(
        page(
            f"{display} 지역 안내",
            display,
            f"경기 {display} 세부 지역을 선택하세요.",
            cityitems,
            "/경기/","경기",
            f"경기 > {display}"
        ),encoding="utf-8"
    )
    created+=1
    gyeonggi_items.append((display,f"/{city}/"))

(ROOT/"경기").mkdir(parents=True,exist_ok=True)
(ROOT/"경기"/"index.html").write_text(
    page(
        "경기 지역 안내","경기",
        "경기 주요 지역을 선택하세요.",
        gyeonggi_items,
        "/","메인","경기"
    ),encoding="utf-8"
)
created+=1

# =====================
# 인천
# =====================
incheon_items=[]

for gu in INCHEON_GU:
    dest=ROOT/gu
    dest.mkdir(parents=True,exist_ok=True)
    localitems=[]

    for srcdong,label in children(SRC/gu):
        target=dest/srcdong.name
        target.mkdir(parents=True,exist_ok=True)
        (target/"index.html").write_text(
            page(
                f"인천 {gu} {label} 지역 안내",
                label,
                f"인천 {gu} {label} 지역 안내 페이지입니다.",
                [],
                "../",gu,
                f"인천 > {gu} > {label}"
            ),encoding="utf-8"
        )
        localitems.append((label,f"./{srcdong.name}/"))
        created+=1
        locals_count+=1

    (dest/"index.html").write_text(
        page(
            f"인천 {gu} 지역 안내",
            gu,
            f"인천 {gu} 세부 지역을 선택하세요.",
            localitems,
            "/인천/","인천",
            f"인천 > {gu}"
        ),encoding="utf-8"
    )
    created+=1
    incheon_items.append((gu,f"/{gu}/"))

(ROOT/"인천").mkdir(parents=True,exist_ok=True)
(ROOT/"인천"/"index.html").write_text(
    page(
        "인천 지역 안내","인천",
        "인천 구·군을 선택하세요.",
        incheon_items,
        "/","메인","인천"
    ),encoding="utf-8"
)
created+=1

# =====================
# 메인 화면은 3개 카드로 복구
# =====================
main=ROOT/"index.html"
s=main.read_text(encoding="utf-8")

newarea=r'''
<section id="area" class="section-soft">
 <div class="wrap">
  <div class="section-head">
   <div class="section-label">METRO AREA</div>
   <h2>서울·경기·인천 지역 안내</h2>
   <p>원하는 수도권 지역을 선택해 세부지역을 확인하세요.</p>
  </div>

  <div class="benefit-grid">

   <a class="benefit region-card" href="/서울/">
    <b>SEOUL</b>
    <strong>서울</strong>
    <p>서울 25개 구에서 원하는 지역을 선택한 뒤 세부 동으로 이동합니다.</p>
   </a>

   <a class="benefit region-card" href="/경기/">
    <b>GYEONGGI</b>
    <strong>경기</strong>
    <p>수원·성남·용인·이천 등 경기 주요 지역에서 세부지역을 확인합니다.</p>
   </a>

   <a class="benefit region-card" href="/인천/">
    <b>INCHEON</b>
    <strong>인천</strong>
    <p>인천 구·군을 선택한 뒤 해당 지역의 동·읍·면으로 이동합니다.</p>
   </a>

  </div>
 </div>
</section>
'''

s,n=re.subn(
    r'<section id="area" class="section-soft">.*?</section>\s*(?=<section id="review")',
    newarea+"\n",
    s,
    count=1,
    flags=re.S
)

# 이전 메인 지역 CSS 제거
s=re.sub(
    r'/\* QUEENS REGION MAIN START \*/.*?/\* QUEENS REGION MAIN END \*/',
    '',
    s,
    flags=re.S
)

css=r'''
/* QUEENS REGION MAIN START */
.region-card{
 display:block;
 transition:.2s;
 cursor:pointer;
}
.region-card:hover{
 transform:translateY(-4px);
 border-color:#d74c91;
 box-shadow:0 15px 35px rgba(0,0,0,.20);
}
.region-card strong{
 display:block;
}
/* QUEENS REGION MAIN END */
'''

s=s.replace("</style>",css+"\n</style>",1)
main.write_text(s,encoding="utf-8")

# =====================
# 전체 내부 링크 검사
# =====================
allpages=list(ROOT.rglob("index.html"))
broken=[]

for f in allpages:
    txt=read_file(f)
    for href in re.findall(r'href="([^"]+)"',txt):
        if href.startswith(("http://","https://","tel:","sms:","mailto:","#","javascript:")):
            continue

        h=href.split("#")[0].split("?")[0]
        if not h:
            continue

        if h.startswith("/"):
            target=ROOT/h.lstrip("/")
        else:
            target=f.parent/h

        if target.is_dir():
            target=target/"index.html"

        if not target.exists():
            broken.append((str(f.relative_to(ROOT)),href))

print("")
print("=== URL 구조 최종 변경 완료 ===")
print("메인 지역 카드:", n)
print("서울 구:",len(SEOUL_GU))
print("경기 시·군:",len(GYEONGGI_CITIES))
print("경기 구:",sum(len(x) for x in GYEONGGI_DISTRICTS.values()))
print("인천 구·군:",len(INCHEON_GU))
print("읍면동:",locals_count)
print("생성 지역 페이지:",created)
print("전체 index.html:",len(allpages))
print("깨진 내부링크:",len(broken))
print("")
print("URL 확인:")
print("/서울/")
print("/구로구/")
print("/구로구/구로동/")
print("/경기/")
print("/성남시/")
print("/성남분당구/")
print("/이천시/")
print("/인천/")
print("/남동구/")
print("")
print("GitHub push: 아직 하지 않음")

if broken:
    print("깨진 링크 처음 20개:")
    for a,b in broken[:20]:
        print(a,"->",b)
