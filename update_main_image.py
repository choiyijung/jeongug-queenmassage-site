from pathlib import Path
import re

p = Path("index.html")
s = p.read_text(encoding="utf-8")

# 기존 상단 비주얼 박스 내용을 대표이미지로 교체
pattern = r'<div class="visual-card">.*?</div>\s*</div>\s*</div>\s*<div class="notice">'
replacement = '''<div class="visual-card queens-main-visual">
          <img src="queens-main.png" alt="퀸즈테라피 100% 후불제 안심 케어 대표이미지">
        </div>
      </div>

      <div class="notice">'''

s, n = re.subn(pattern, replacement, s, count=1, flags=re.S)

# 대표이미지 전용 스타일 추가
style = '''
    .queens-main-visual{
      padding:0;
      background:#0b1d27;
      min-height:390px;
    }
    .queens-main-visual:before,
    .queens-main-visual:after{
      display:none;
    }
    .queens-main-visual img{
      display:block;
      width:100%;
      height:100%;
      min-height:390px;
      object-fit:cover;
      object-position:center;
    }
'''

s = s.replace("</style>", style + "\n  </style>", 1)

p.write_text(s, encoding="utf-8")

print("=== 대표이미지 연결 완료 ===")
print("상단 이미지 영역 교체:", n)
print("queens-main.png 연결:", s.count('src="queens-main.png"'))
