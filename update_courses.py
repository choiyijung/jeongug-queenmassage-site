from pathlib import Path
import re

p = Path("index.html")
s = p.read_text(encoding="utf-8")

new_course = r'''<section id="course" class="section-dark">
  <div class="wrap">

    <div class="section-head">
      <div class="section-label">COURSE & PRICE</div>
      <h2>코스 및 이용 요금</h2>
      <p>원하는 관리 방식과 이용 시간을 비교해 선택하세요.</p>
    </div>

    <div class="course-grid">

      <article class="course">
        <span class="course-num">01</span>
        <span class="course-tag">DRY</span>
        <h3>건식 힐링 코스</h3>
        <p>오일 사용 없이 압 관리와 스트레칭을 중심으로 구성한 기본 케어입니다.</p>
        <div class="price-row"><span>60분</span><strong>60,000원</strong></div>
        <div class="price-row"><span>90분</span><strong>80,000원</strong></div>
        <div class="price-row"><span>120분</span><strong>100,000원</strong></div>
      </article>

      <article class="course">
        <span class="course-num">02</span>
        <span class="course-tag">AROMA</span>
        <h3>아로마 힐링 코스</h3>
        <p>아로마 오일을 활용해 부드러운 흐름으로 편안함을 높인 관리 구성입니다.</p>
        <div class="price-row"><span>60분</span><strong>70,000원</strong></div>
        <div class="price-row"><span>90분</span><strong>80,000원</strong></div>
        <div class="price-row"><span>120분</span><strong>100,000원</strong></div>
      </article>

      <article class="course">
        <span class="course-num">03</span>
        <span class="course-tag">SWEDISH</span>
        <h3>힐링스웨디시 코스</h3>
        <p>오일을 이용한 부드러운 관리 흐름을 중심으로 여유 있게 구성한 코스입니다.</p>
        <div class="price-row"><span>60분</span><strong>80,000원</strong></div>
        <div class="price-row"><span>90분</span><strong>100,000원</strong></div>
        <div class="price-row"><span>120분</span><strong>120,000원</strong></div>
      </article>

      <article class="course featured">
        <span class="course-num">04</span>
        <span class="course-tag">VIP</span>
        <h3>VIP 스페셜 코스</h3>
        <p>건식과 오일 관리의 장점을 함께 구성해 보다 충분한 케어를 원하는 분께 적합합니다.</p>
        <div class="price-row"><span>60분</span><strong>100,000원</strong></div>
        <div class="price-row"><span>90분</span><strong>120,000원</strong></div>
        <div class="price-row"><span>120분</span><strong>150,000원</strong></div>
      </article>

      <article class="course">
        <span class="course-num">05</span>
        <span class="course-tag">KOREAN CARE</span>
        <h3>한국 관리사 코스</h3>
        <p>한국인 관리사 안내를 원하는 경우 선택할 수 있는 별도 프리미엄 구성입니다.</p>
        <div class="price-row"><span>60분</span><strong>150,000원</strong></div>
        <div class="price-row"><span>90분</span><strong>180,000원</strong></div>
      </article>

    </div>
  </div>
</section>'''

pattern = r'<section id="course" class="section-dark">.*?</section>\s*(?=<section id="area")'
s, n = re.subn(pattern, new_course + "\n", s, count=1, flags=re.S)

p.write_text(s, encoding="utf-8")

print("=== 코스 및 요금 교체 완료 ===")
print("코스 섹션 교체:", n)
print("가격 표시 개수:", s.count("000원"))
