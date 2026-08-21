from pathlib import Path
import re
from urllib.parse import quote
import shutil
from datetime import datetime

ROOT = Path(r"D:\seoul-queens-guide-site")
MAIN = ROOT / "index.html"

stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
BACKUP = Path(r"D:\queens-map-backup-" + stamp)

updated = 0
missing = []
samples = []

for page in ROOT.rglob("index.html"):

    # 메인 지도는 수도권 전체 지도로 유지
    if page == MAIN:
        continue

    s = page.read_text(encoding="utf-8")

    # 각 지역페이지에 이미 들어있는 계층 정보
    # 예: 서울 > 구로구 > 구로동
    m = re.search(
        r'<div class="region-breadcrumb">(.*?)</div>',
        s,
        re.I | re.S
    )

    if not m:
        missing.append(str(page.relative_to(ROOT)))
        continue

    breadcrumb = re.sub(r"<[^>]+>", "", m.group(1)).strip()
    parts = [x.strip() for x in breadcrumb.split(">") if x.strip()]

    if not parts:
        missing.append(str(page.relative_to(ROOT)))
        continue

    # 지도 검색어
    query = " ".join(parts) + " 대한민국"

    # 지역 단계에 따라 지도 확대 정도 조정
    top = parts[0]

    if top == "경기":
        zooms = {1:8, 2:10, 3:12, 4:14}
    elif top == "인천":
        zooms = {1:10, 2:12, 3:14}
    else:  # 서울
        zooms = {1:10, 2:12, 3:14}

    zoom = zooms.get(len(parts), 14)

    new_src = (
        "https://www.google.com/maps?q="
        + quote(query)
        + f"&z={zoom}&output=embed"
    )

    # 백업
    backup_file = BACKUP / page.relative_to(ROOT)
    backup_file.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(page, backup_file)

    # 지도 iframe URL 변경
    s, n = re.subn(
        r'src="https://www\.google\.com/maps\?q=[^"]+&output=embed"',
        f'src="{new_src}"',
        s,
        count=1
    )

    if n == 1:
        # 지도 제목도 해당 지역으로 변경
        s = re.sub(
            r'title="[^"]*서비스 지역 지도"',
            f'title="{query} 서비스 지역 지도"',
            s,
            count=1
        )

        page.write_text(s, encoding="utf-8")
        updated += 1

        if len(samples) < 8:
            samples.append(
                f"{page.relative_to(ROOT)} -> {query} / zoom {zoom}"
            )
    else:
        missing.append(str(page.relative_to(ROOT)))

print("")
print("=== 지역별 지도 일괄 변경 완료 ===")
print("지역페이지 지도 변경:", updated)
print("지도 확인 필요:", len(missing))
print("메인 지도: 변경 안 함")
print("백업:", BACKUP)

print("")
print("=== 지도 예시 ===")
for x in samples:
    print(x)

if missing:
    print("")
    print("=== 확인 필요 처음 20개 ===")
    for x in missing[:20]:
        print(x)

print("")
print("GitHub push: 아직 하지 않음")
