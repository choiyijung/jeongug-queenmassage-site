from pathlib import Path
import re

p = Path("index.html")
s = p.read_text(encoding="utf-8")

# 기본 문구
s = s.replace(
    "<title>퀸즈 테라피 | 서울 프리미엄 케어 안내</title>",
    "<title>퀸즈 테라피 | 서울·경기·인천 프리미엄 케어 안내</title>"
)
s = s.replace(
    '서울 지역에서 편안하게 이용할 수 있는 퀸즈 테라피 안내 페이지입니다.',
    '서울·경기·인천 수도권에서 편안하게 이용할 수 있는 퀸즈 테라피 안내 페이지입니다.'
)
s = s.replace("서울 서비스 지역을 한눈에 확인", "서울·경기·인천 서비스 지역을 한눈에 확인")
s = s.replace("<strong>서울 전지역</strong>", "<strong>서울·경기·인천</strong>")
s = s.replace("<strong>서울 권역별 확인</strong>", "<strong>수도권 권역별 확인</strong>")
s = s.replace("강남권부터 서북권까지 주요 지역을 구분해 찾기 쉽게 안내합니다.",
              "서울·경기·인천 주요 지역을 권역별로 구분해 찾기 쉽게 안내합니다.")

# 지역 안내 섹션 전체 교체
pattern = r'<section id="area" class="section-soft">.*?</section>\s*<section id="review"'
replacement = '''<section id="area" class="section-soft">
  <div class="wrap">
    <div class="section-head">
      <div class="section-label">METRO AREA</div>
      <h2>서울·경기·인천 지역 안내</h2>
      <p>수도권 주요 지역을 선택해 안내 내용을 확인하세요.</p>
    </div>

    <div class="area-box">
      <div class="area-title">
        <h3>서비스 가능 지역</h3>
        <span>서울 · 경기 · 인천</span>
      </div>

      <div class="benefit-grid">
        <div class="benefit">
          <b>SEOUL</b>
          <strong>서울</strong>
          <p>강남 · 서초 · 송파 · 강동 · 마포 · 용산 · 영등포 · 강서 등 서울 25개 구를 안내합니다.</p>
        </div>

        <div class="benefit">
          <b>GYEONGGI</b>
          <strong>경기</strong>
          <p>수원 · 성남 · 용인 · 고양 · 화성 · 안산 · 안양 · 부천 · 김포 · 하남 등 경기 주요 지역을 안내합니다.</p>
        </div>

        <div class="benefit">
          <b>INCHEON</b>
          <strong>인천</strong>
          <p>남동 · 부평 · 연수 · 계양 · 미추홀 · 서구 · 영종 · 강화 등 인천 주요 지역을 안내합니다.</p>
        </div>
      </div>
    </div>
  </div>
</section>

<section id="review"'''
s, n1 = re.subn(pattern, replacement, s, flags=re.S)

# 지도 섹션 전체 교체
pattern2 = r'<section id="service-map" class="section-soft">.*?</section>\s*<section class="last-cta">'
replacement2 = '''<section id="service-map" class="section-soft">
  <div class="wrap">
    <div class="section-head">
      <div class="section-label">SERVICE AREA MAP</div>
      <h2>서울·경기·인천 서비스 지역</h2>
      <p>수도권 주요 서비스 권역을 지도에서 한눈에 확인하세요.</p>
    </div>

    <div class="map-wrap">
      <iframe
        src="https://www.google.com/maps?q=Seoul%20Metropolitan%20Area%2C%20South%20Korea&z=8&output=embed"
        loading="lazy"
        referrerpolicy="no-referrer-when-downgrade"
        title="퀸즈 서울 경기 인천 서비스 지역 지도">
      </iframe>
    </div>

    <div class="zone-grid">
      <div class="benefit">
        <b>01 · SEOUL</b>
        <strong>서울권</strong>
        <p>서울 25개 구와 주요 생활권을 중심으로 지역 정보를 안내합니다.</p>
      </div>

      <div class="benefit">
        <b>02 · GYEONGGI</b>
        <strong>경기권</strong>
        <p>수원·성남·용인·고양·화성 등 경기 주요 도시를 폭넓게 안내합니다.</p>
      </div>

      <div class="benefit">
        <b>03 · INCHEON</b>
        <strong>인천권</strong>
        <p>인천 주요 구·군과 영종·검단을 포함한 권역 정보를 안내합니다.</p>
      </div>
    </div>
  </div>
</section>

<section class="last-cta">'''
s, n2 = re.subn(pattern2, replacement2, s, flags=re.S)

# FAQ / 하단 버튼 문구
s = s.replace("Q. 서울 모든 지역에서 확인할 수 있나요?", "Q. 서울·경기·인천 지역에서 확인할 수 있나요?")
s = s.replace("서울 주요 지역을 기준으로 안내하고 있으며", "서울·경기·인천 주요 지역을 기준으로 안내하고 있으며")
s = s.replace("현재 이용을 원하는 서울 지역을 확인합니다.", "현재 이용을 원하는 서울·경기·인천 지역을 확인합니다.")
s = s.replace(">서울 지역 보기<", ">수도권 지역 보기<")

p.write_text(s, encoding="utf-8")

print("=== 수도권 범위 수정 완료 ===")
print("지역 안내 섹션 교체:", n1)
print("지도 섹션 교체:", n2)
print("서울·경기·인천 문구:", s.count("서울·경기·인천"))
