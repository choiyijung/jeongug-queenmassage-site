from pathlib import Path
import re, shutil
from datetime import datetime

ROOT = Path(r"D:\seoul-queens-guide-site")

stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
BACKUP = Path(r"D:\queens-pink-design-backup-" + stamp)

pages = list(ROOT.rglob("index.html"))
updated = 0

pink_css = r'''
/* QUEENS PINK DESIGN START */

:root{
  --bg:#07141c;
  --bg2:#091923;
  --card:#10242e;
  --card2:#132a34;
  --line:#573046;
  --pink:#f04482;
  --pink2:#ff79ab;
  --pink3:#ffb4cf;
  --text:#eef7f7;
  --muted:#9bb5bd;
}

/* 전체 배경 */
body{
  background:#07141c !important;
  color:#eef7f7 !important;
}

/* 상단 */
.topbar{
  background:rgba(7,20,28,.94) !important;
  border-bottom:1px solid rgba(240,68,130,.20) !important;
}

.brand-mark{
  background:linear-gradient(145deg,#ff79ab,#d92f72) !important;
  color:white !important;
}

.brand small{
  color:#cba6b5 !important;
}

nav{
  color:#d9c5cd !important;
}

/* HERO */
.hero{
  background:
    radial-gradient(circle at 78% 22%,rgba(240,68,130,.13),transparent 30%),
    radial-gradient(circle at 10% 50%,rgba(255,121,171,.08),transparent 32%),
    #07141c !important;
}

.eyebrow,
.section-label{
  color:#ff79ab !important;
}

h1 span{
  color:#f04482 !important;
}

/* 버튼 */
.btn-primary{
  background:linear-gradient(135deg,#f04482,#ff79ab) !important;
  color:#fff !important;
  border-color:transparent !important;
  box-shadow:0 8px 24px rgba(240,68,130,.18);
}

.btn-primary:hover{
  filter:brightness(1.08);
}

.btn-outline{
  border-color:#704058 !important;
  background:#10242e !important;
  color:#f7e8ee !important;
}

.btn-outline:hover{
  border-color:#f04482 !important;
  color:#fff !important;
}

/* 오른쪽 대표이미지 */
.queens-main-visual{
  min-height:390px !important;
  padding:0 !important;
  overflow:hidden !important;
  border-radius:25px !important;
  border:1px solid rgba(240,68,130,.55) !important;
  background:#101a23 !important;
  box-shadow:
    0 24px 60px rgba(0,0,0,.30),
    0 0 0 1px rgba(255,121,171,.05) !important;
}

.queens-main-visual:before,
.queens-main-visual:after{
  display:none !important;
}

.queens-main-visual img{
  width:100% !important;
  height:100% !important;
  min-height:390px !important;
  display:block !important;
  object-fit:cover !important;
  object-position:center center !important;
}

/* 후불제 안내바 */
.notice{
  border:1px solid #593149 !important;
  border-left:4px solid #f04482 !important;
  background:
    linear-gradient(110deg,rgba(240,68,130,.08),rgba(7,20,28,.20)),
    #0c222c !important;
  border-radius:16px !important;
}

.notice strong{
  color:#fff !important;
}

.notice strong span{
  color:#ff79ab !important;
}

.notice > div:last-child{
  display:flex !important;
  gap:10px !important;
}

/* 카드 */
.benefit,
.review,
.course,
.area-box{
  border-color:#354954 !important;
}

.course.featured{
  border-color:#d84682 !important;
  box-shadow:0 0 0 1px rgba(240,68,130,.08);
}

.course-num,
.price-row strong,
.stars{
  color:#ff79ab !important;
}

.course-tag{
  background:#4e1935 !important;
  color:#ffb4cf !important;
}

/* 지역 */
.region-card:hover,
.region-detail-link:hover,
.region-link:hover{
  border-color:#f04482 !important;
  background:#9e285f !important;
}

.region-detail-link,
.region-link{
  border-color:#65344f !important;
  background:#29141f !important;
}

/* FAQ */
details{
  border-color:#374d57 !important;
}

details[open]{
  border-color:#72405a !important;
}

/* 지도 */
.map-wrap{
  border-color:#5c334a !important;
  box-shadow:0 20px 55px rgba(0,0,0,.25) !important;
}

/* 하단 고정 버튼 */
.bottom-actions{
  border-color:#5e354c !important;
}

.bottom-actions .call,
.bottom-actions a.call{
  background:linear-gradient(135deg,#f04482,#ff79ab) !important;
  color:#fff !important;
}

.bottom-actions .sms,
.bottom-actions a.sms{
  background:#152a34 !important;
  border:1px solid #704058 !important;
  color:#f8e9ef !important;
}

/* 링크 포인트 */
.home,
.back,
.logo{
  color:#ff79ab !important;
}

@media(max-width:850px){
  .queens-main-visual,
  .queens-main-visual img{
    min-height:auto !important;
  }
  .queens-main-visual img{
    aspect-ratio:3/2;
  }
}

/* QUEENS PINK DESIGN END */
'''

for page in pages:
    s = page.read_text(encoding="utf-8")

    # 백업
    backup = BACKUP / page.relative_to(ROOT)
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(page, backup)

    # 기존 분홍 디자인 덮어쓰기 방지
    s = re.sub(
        r'/\* QUEENS PINK DESIGN START \*/.*?/\* QUEENS PINK DESIGN END \*/',
        '',
        s,
        flags=re.S
    )

    if "</style>" in s:
        s = s.replace("</style>", pink_css + "\n</style>", 1)
    else:
        s = s.replace("</head>", "<style>\n" + pink_css + "\n</style>\n</head>", 1)

    # 기존 주황 포인트 문구 색상도 분홍으로
    s = s.replace(
        'style="color:#ff784d;"',
        'style="color:#ff79ab;"'
    )

    page.write_text(s, encoding="utf-8")
    updated += 1

print("")
print("=== 퀸즈 분홍 디자인 일괄 적용 완료 ===")
print("전체 대상 페이지:", len(pages))
print("수정 완료:", updated)
print("대표이미지 파일:", (ROOT / "queens-main.png").exists())
print("지역/지도 구조: 변경 안 함")
print("백업:", BACKUP)
print("GitHub push: 아직 하지 않음")
