# 안전보건 뉴스 RSS 수집 → 뉴스레터 스타일 HTML 생성

import feedparser
import webbrowser
import os
import sys
from datetime import datetime

RSS_FEEDS = [
    {"name": "공지사항",      "url": "https://www.moel.go.kr/rss/notice.do",   "icon": "📢", "color": "#fdecea", "tag_class": "urgent"},
    {"name": "정책자료",      "url": "https://www.moel.go.kr/rss/policy.do",   "icon": "📋", "color": "#eef4fb", "tag_class": "law"},
    {"name": "입법·행정예고", "url": "https://www.moel.go.kr/rss/lawinfo.do",  "icon": "⚖️", "color": "#e8f5ec", "tag_class": "pcb"},
]

MAX_ITEMS = 10      # 섹션별 최대 표시 건수
FETCH_ITEMS = 30    # 필터링 전에 피드에서 읽어올 건수

# 안전보건과 관련된 제목만 남기기 위한 키워드 (하나라도 포함되면 통과)
SAFETY_KEYWORDS = [
    "안전", "보건", "재해", "산재", "중대", "사고", "위험", "유해", "화학", "폭염", "한파",
    "온열", "질식", "추락", "끼임", "화재", "폭발", "누출", "감전", "전기", "밀폐", "보호구",
    "작업환경", "건강", "근골격", "직업병", "PSM", "공정안전", "산업안전", "도급", "협력",
    "위험성평가", "물질", "MSDS", "감독", "점검", "예방", "길잡이", "가이드", "매뉴얼",
]
# 안전보건과 무관한 행정 공고 제외 키워드
EXCLUDE_KEYWORDS = [
    "공개 모집", "공개모집", "채용", "합격자", "입찰", "공시송달", "임원", "우선협상",
    "구직", "구인", "고용보험", "장려금", "직제", "인센티브",
]


def format_date(entry):
    t = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
    if t:
        return datetime(*t[:6]).strftime("%Y.%m.%d %H:%M")
    return ""


def is_relevant(title):
    """안전보건 관련 제목인지 판단 (제외 키워드가 우선)"""
    if any(k in title for k in EXCLUDE_KEYWORDS):
        return False
    return any(k in title for k in SAFETY_KEYWORDS)


def collect_all():
    result = []
    seen = set()  # 같은 제목이 여러 번 나오는 것 방지
    for feed_info in RSS_FEEDS:
        feed = feedparser.parse(feed_info["url"])
        items = []
        for entry in feed.entries[:FETCH_ITEMS]:
            title = entry.get("title", "제목 없음").strip()
            if not is_relevant(title) or title in seen:
                continue
            seen.add(title)
            items.append({
                "title": title,
                "link":  entry.get("link", "#").strip(),
                "date":  format_date(entry),
            })
            if len(items) >= MAX_ITEMS:
                break
        result.append({**feed_info, "items": items})
    return result


def build_html(sections):
    now = datetime.now()
    weekdays = ["월", "화", "수", "목", "금", "토", "일"]
    date_str = f"{now.year}년 {now.month}월 {now.day}일 ({weekdays[now.weekday()]})"
    total = sum(len(s["items"]) for s in sections)

    # 섹션 HTML 생성
    sections_html = ""
    for s in sections:
        cards_html = ""
        for item in s["items"]:
            cards_html += f"""
    <div class="card">
      <div class="tags">
        <span class="tag {s['tag_class']}">{s['icon']} {s['name']}</span>
      </div>
      <h3>{item['title']}</h3>
      <div class="foot">
        <span class="src">고용노동부</span>
        {"<span>· " + item['date'] + "</span>" if item['date'] else ""}
        <a class="link" href="{item['link']}" target="_blank">기사 보기 →</a>
      </div>
    </div>"""

        sections_html += f"""
    <div class="section-title">
      <div class="ico" style="background:{s['color']};">{s['icon']}</div>
      <h2>{s['name']}</h2>
      <span class="count">{len(s['items'])}건</span>
    </div>
    {cards_html}"""

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>안전보건 뉴스레터 - {now.strftime('%Y.%m.%d')}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Malgun Gothic', '맑은 고딕', -apple-system, sans-serif;
    background: #e9edf2; color: #2c3338; line-height: 1.6; padding: 24px 12px;
  }}
  .wrap {{ max-width: 680px; margin: 0 auto; }}

  /* HEADER */
  .header {{
    background: linear-gradient(135deg, #16335e 0%, #1b4f8c 60%, #2266a8 100%);
    border-radius: 16px 16px 0 0; padding: 28px 32px 24px; color: #fff;
    position: relative; overflow: hidden;
  }}
  .header::after {{
    content: ""; position: absolute; right: -40px; top: -40px;
    width: 180px; height: 180px; background: rgba(255,255,255,0.06); border-radius: 50%;
  }}
  .brand {{ display: flex; align-items: center; gap: 12px; position: relative; z-index: 1; }}
  .logo {{
    width: 46px; height: 46px; background: #ffd24a; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 22px; font-weight: 800; color: #16335e;
  }}
  .header h1 {{ font-size: 24px; font-weight: 800; letter-spacing: -0.5px; }}
  .header .sub {{ font-size: 12px; color: #a8cdf0; margin-top: 2px; }}
  .meta {{ margin-top: 18px; display: flex; flex-wrap: wrap; gap: 8px; position: relative; z-index: 1; }}
  .pill {{
    background: rgba(255,255,255,0.14); border: 1px solid rgba(255,255,255,0.2);
    border-radius: 20px; padding: 5px 13px; font-size: 12px; font-weight: 600;
  }}

  /* SUMMARY */
  .summary {{ background: #fff; padding: 18px 32px; border-bottom: 1px solid #eef1f5; }}
  .ai-tag {{
    display: inline-flex; align-items: center; gap: 6px;
    background: #eef4fb; color: #1b4f8c; font-size: 11.5px; font-weight: 700;
    padding: 4px 11px; border-radius: 6px; margin-bottom: 10px;
  }}
  .summary p {{ font-size: 14px; color: #44505c; }}
  .summary b {{ color: #1b4f8c; }}

  /* BODY */
  .body {{ background: #fff; padding: 8px 32px 28px; }}
  .section-title {{
    display: flex; align-items: center; gap: 10px;
    margin: 28px 0 14px; padding-bottom: 9px; border-bottom: 2px solid #1b4f8c;
  }}
  .ico {{
    width: 30px; height: 30px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center; font-size: 16px; flex-shrink: 0;
  }}
  .section-title h2 {{ font-size: 17px; font-weight: 800; color: #16335e; }}
  .count {{
    margin-left: auto; font-size: 11.5px; color: #8a96a3;
    background: #f1f4f8; padding: 3px 9px; border-radius: 12px; font-weight: 600;
  }}

  /* CARD */
  .card {{
    border: 1px solid #e8ecf1; border-radius: 12px; padding: 16px 18px;
    margin-bottom: 12px; transition: 0.2s;
  }}
  .card:hover {{ border-color: #1b4f8c; box-shadow: 0 4px 14px rgba(27,79,140,0.08); }}
  .tags {{ display: flex; gap: 6px; margin-bottom: 9px; }}
  .tag {{ font-size: 10.5px; font-weight: 700; padding: 3px 9px; border-radius: 5px; }}
  .tag.urgent {{ background: #fdecea; color: #c0392b; }}
  .tag.law    {{ background: #eaf3fb; color: #1b6cb0; }}
  .tag.pcb    {{ background: #e8f5ec; color: #1a7a3f; }}
  .card h3 {{ font-size: 15px; font-weight: 700; color: #1f2933; margin-bottom: 10px; line-height: 1.45; }}
  .foot {{
    display: flex; align-items: center; gap: 10px; font-size: 11.5px; color: #97a2ad;
    padding-top: 9px; border-top: 1px dashed #eceff3;
  }}
  .src {{ font-weight: 700; color: #1b4f8c; }}
  .link {{ margin-left: auto; color: #1b4f8c; text-decoration: none; font-weight: 600; }}
  .link:hover {{ text-decoration: underline; }}

  /* FOOTER */
  .footer {{
    background: #16335e; border-radius: 0 0 16px 16px;
    padding: 22px 32px; color: #a8cdf0; font-size: 12px; text-align: center;
  }}
  .auto-badge {{
    display: inline-block; background: rgba(255,255,255,0.1);
    border-radius: 20px; padding: 5px 14px; font-size: 11px; color: #cfe0f2; margin-bottom: 14px;
  }}
  .footer .links {{ margin-bottom: 10px; }}
  .footer a {{ color: #ffd24a; text-decoration: none; margin: 0 8px; font-weight: 600; }}
  .footer .small {{ font-size: 11px; color: #6f8bb0; margin-top: 8px; line-height: 1.6; }}

  @media (max-width: 520px) {{
    .header, .body, .summary, .footer {{ padding-left: 20px; padding-right: 20px; }}
  }}
</style>
</head>
<body>
<div class="wrap">

  <div class="header">
    <div class="brand">
      <div class="logo">🛡️</div>
      <div>
        <h1>안전보건 뉴스레터</h1>
        <div class="sub">고용노동부 공식 RSS · 자동 수집</div>
      </div>
    </div>
    <div class="meta">
      <span class="pill">📅 {date_str}</span>
      <span class="pill">🗞️ 오늘의 안전뉴스 {total}건</span>
    </div>
  </div>

  <div class="summary">
    <span class="ai-tag">📌 수집 출처</span>
    <p>
      <b>고용노동부 공식 RSS</b>에서 자동 수집한 최신 안전보건 관련 소식입니다.
      <b>공지사항 · 정책자료 · 입법·행정예고</b> 3개 채널에서 <b>안전보건 관련 소식만</b> 골라 최대 {MAX_ITEMS}건씩 담았습니다.
    </p>
  </div>

  <div class="body">
    {sections_html}
  </div>

  <div class="footer">
    <div class="auto-badge">🤖 Python RSS 자동 수집 · {now.strftime('%Y.%m.%d %H:%M')} 기준</div>
    <div class="links">
      <a href="https://www.moel.go.kr" target="_blank">고용노동부 홈페이지</a> ·
      <a href="https://www.moel.go.kr/site/rss/rssList.do" target="_blank">RSS 서비스</a>
    </div>
    <div class="small">출처: 고용노동부 공식 RSS (moel.go.kr) · 본 페이지는 자동 생성됩니다.</div>
  </div>

</div>
</body>
</html>"""


def main():
    print("뉴스를 수집하는 중입니다...")
    sections = collect_all()

    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "safety_news.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(build_html(sections))

    print(f"완료: {output_path}")
    # 로컬 실행 시에만 브라우저 열기 (GitHub Actions 환경에서는 건너뜀)
    if sys.stdout.isatty():
        webbrowser.open(f"file:///{output_path}")


if __name__ == "__main__":
    main()
