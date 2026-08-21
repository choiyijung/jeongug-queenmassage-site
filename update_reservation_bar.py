from pathlib import Path
import re

p = Path("index.html")
s = p.read_text(encoding="utf-8")

new_notice = r'''<div class="notice">
  <div>
    <strong style="font-size:17px;">
      👑 퀸즈홈테라피 <span style="color:#ff784d;">100% 후불제 안심 케어</span>
    </strong><br>
    <span>선입금·예약금 일체 없음! 도착 후 결제로 편안하게 이용하세요.</span>
  </div>

  <div style="display:flex;gap:9px;flex-wrap:wrap;">
    <a href="#" class="btn btn-primary">☎ 전화예약</a>
    <a href="#" class="btn btn-outline">✉ 문자예약</a>
  </div>
</div>'''

pattern = r'<div class="notice">.*?</div>\s*</div>\s*</section>'
m = re.search(pattern, s, flags=re.S)

if m:
    old = m.group(0)
    replacement = new_notice + "\n    </div>\n  </section>"
    s = s[:m.start()] + replacement + s[m.end():]
    changed = 1
else:
    changed = 0

p.write_text(s, encoding="utf-8")

print("=== 후불제 예약 안내바 작업 완료 ===")
print("안내바 교체:", changed)
print("전화예약 버튼:", s.count("☎ 전화예약"))
print("문자예약 버튼:", s.count("✉ 문자예약"))
