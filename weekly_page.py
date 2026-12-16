# 오늘의안전 주간 후보 → HTML 페이지 생성
# 사용법: python weekly_page.py weekly/2026-12-16.json
#  - weekly/<날짜>.html 생성
#  - topics_used.json 에 이번 주 후보 제목 추가 (다음 주 중복 방지용)
#  - index.html 에 전체 주간 목록 갱신

import json
import os
import sys
import glob
import html

ROOT = os.path.dirname(os.path.abspath(__file__))
CAT_COLOR = {
    "법령·제도": ("#eaf3fb", "#1b6cb0"),
    "통계": ("#f3eefb", "#6a3fb0"),
    "계절": ("#e6f6f8", "#0f7a8a"),
    "공정안전": ("#fff4e0", "#b06a00"),
    "사고 교훈": ("#fdecea", "#c0392b"),
}

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Malgun Gothic','맑은 고딕',-apple-system,sans-serif;background:#eef1f5;color:#222;line-height:1.5;padding:24px 12px}
.wrap{max-width:1100px;margin:0 auto}
header{background:#16335e;color:#fff;border-radius:14px;padding:24px 28px;margin-bottom:18px}
header h1{font-size:24px;font-weight:800}
header p{font-size:13px;color:#b8d2f0;margin-top:6px}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px}
.filters button{border:1px solid #c9d3de;background:#fff;border-radius:20px;padding:6px 14px;font-size:13px;cursor:pointer;font-family:inherit}
.filters button.on{background:#16335e;color:#fff;border-color:#16335e}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:16px}
.card{background:#fff;border-radius:14px;padding:20px 20px 16px;border:2px solid transparent;display:flex;flex-direction:column}
.card.picked{border-color:#ffb400;box-shadow:0 0 0 3px rgba(255,180,0,.25)}
.top{display:flex;align-items:center;gap:8px;margin-bottom:10px}
.cat{font-size:11.5px;font-weight:700;padding:3px 9px;border-radius:5px}
.id{font-size:11px;color:#9aa5b1;margin-left:auto}
.pick{font-size:12px;display:flex;align-items:center;gap:4px;cursor:pointer;color:#555}
h2{font-size:23px;font-weight:900;line-height:1.3;letter-spacing:-.5px;color:#111;margin-bottom:10px}
.body{font-size:14.5px;line-height:1.6;color:#333;margin-bottom:14px}
.actions{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:12px}
.act{background:#f4f6f9;border-radius:8px;padding:9px 8px;font-size:12.5px;font-weight:600;line-height:1.4}
.act b{display:block;font-size:10.5px;color:#1b4f8c;margin-bottom:3px}
.src{font-size:11.5px;color:#6b7785;border-top:1px dashed #e2e6eb;padding-top:8px;margin-top:auto}
.src a{color:#1b4f8c;text-decoration:none;display:block}
.check{font-size:11.5px;color:#a15c00;background:#fff7e6;border-radius:6px;padding:6px 8px;margin-top:6px}
.bar{position:sticky;bottom:0;background:#16335e;color:#fff;border-radius:12px;padding:12px 18px;margin-top:18px;display:flex;gap:12px;align-items:center;font-size:14px}
.bar button{margin-left:auto;background:#ffd24a;border:0;border-radius:8px;padding:8px 14px;font-weight:800;cursor:pointer;font-family:inherit}
ul.list{background:#fff;border-radius:14px;padding:20px 28px;list-style:none}
ul.list li{padding:10px 0;border-bottom:1px solid #eef1f5;font-size:15px}
ul.list a{color:#16335e;font-weight:700;text-decoration:none}
@media print{.filters,.bar,.pick{display:none}body{background:#fff}}
"""

JS = """
const KEY='picks-'+document.body.dataset.week;
let picks=[];try{picks=JSON.parse(localStorage.getItem(KEY)||'[]')}catch(e){}
function render(){document.querySelectorAll('.card').forEach(c=>{const on=picks.includes(c.dataset.id);c.classList.toggle('picked',on);c.querySelector('input').checked=on});
document.getElementById('cnt').textContent=picks.length;}
document.querySelectorAll('.pick input').forEach(i=>i.addEventListener('change',e=>{const id=e.target.closest('.card').dataset.id;
picks=e.target.checked?[...picks,id]:picks.filter(x=>x!==id);try{localStorage.setItem(KEY,JSON.stringify(picks))}catch(e){};render()}));
document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('on'));b.classList.add('on');
const c=b.dataset.cat;document.querySelectorAll('.card').forEach(k=>k.style.display=(!c||k.dataset.cat===c)?'':'none')}));
document.getElementById('copy').addEventListener('click',()=>{const t=picks.map(id=>{const c=document.querySelector('.card[data-id="'+id+'"]');return id+' '+c.querySelector('h2').textContent}).join('\\n');
navigator.clipboard.writeText(t).then(()=>alert('선택한 주제를 복사했습니다'))});
render();
"""


def e(s):
    return html.escape(s or "")


def build_week(data):
    cats = []
    for c in data["candidates"]:
        if c["category"] not in cats:
            cats.append(c["category"])
    btns = '<button class="on" data-cat="">전체 ' + str(len(data["candidates"])) + "</button>"
    for c in cats:
        n = sum(1 for x in data["candidates"] if x["category"] == c)
        btns += f'<button data-cat="{e(c)}">{e(c)} {n}</button>'

    cards = ""
    for c in data["candidates"]:
        bg, fg = CAT_COLOR.get(c["category"], ("#eee", "#333"))
        acts = "".join(f'<div class="act"><b>현장 적용</b>{e(a)}</div>' for a in c["actions"])
        srcs = "".join(f'<a href="{e(s["url"])}" target="_blank" rel="noopener">↗ {e(s["title"])}</a>' for s in c.get("sources", []))
        if not srcs:
            srcs = "근거 링크 없음"
        check = f'<div class="check">⚠ 발송 전 확인: {e(c["check"])}</div>' if c.get("check") else ""
        cards += f"""
<div class="card" data-id="{e(c['id'])}" data-cat="{e(c['category'])}">
  <div class="top"><span class="cat" style="background:{bg};color:{fg}">{e(c['category'])}</span>
  <label class="pick"><input type="checkbox"> 선택</label><span class="id">{e(c['id'])}</span></div>
  <h2>{e(c['headline'])}</h2>
  <p class="body">{e(c['body'])}</p>
  <div class="actions">{acts}</div>
  <div class="src">근거 {srcs}</div>{check}
</div>"""

    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>오늘의안전 후보 — {e(data['week_of'])}</title><style>{CSS}</style></head>
<body data-week="{e(data['week_of'])}"><div class="wrap">
<header><h1>오늘의안전 · 주간 후보 {len(data['candidates'])}편</h1>
<p>작성 {e(data['week_of'])} · 발송 대상 주간 {e(data.get('target_week',''))} · 후보 번호는 선택용이며 카드뉴스에는 넣지 않습니다</p></header>
<div class="filters">{btns}</div>
<div class="grid">{cards}</div>
<div class="bar">선택 <b id="cnt">0</b>편 <button id="copy">선택 주제 복사</button></div>
<p style="font-size:12px;color:#7a8794;margin-top:14px">AI가 공개 자료를 바탕으로 만든 초안입니다. 수치·기준은 근거 링크에서 확인한 뒤 발송하세요. <a href="../index.html">← 전체 목록</a></p>
</div><script>{JS}</script></body></html>"""


def update_used(data):
    path = os.path.join(ROOT, "topics_used.json")
    used = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            used = json.load(f)
    used = [u for u in used if u["week"] != data["week_of"]]
    for c in data["candidates"]:
        used.append({"week": data["week_of"], "id": c["id"], "category": c["category"], "headline": c["headline"], "sent": False})
    with open(path, "w", encoding="utf-8") as f:
        json.dump(used, f, ensure_ascii=False, indent=1)


def build_index():
    weeks = sorted(glob.glob(os.path.join(ROOT, "weekly", "*.html")), reverse=True)
    items = "".join(f'<li><a href="weekly/{os.path.basename(w)}">{os.path.basename(w)[:-5]} 주간 후보</a></li>' for w in weeks)
    page = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>오늘의안전</title><style>{CSS}</style></head>
<body><div class="wrap"><header><h1>오늘의안전</h1><p>매주 수요일 주간 후보 · 매일 아침 고용노동부 안전보건 소식</p></header>
<ul class="list"><li><a href="safety_news.html">📰 오늘의 고용노동부 안전보건 소식 (매일 07시 자동 갱신)</a></li>{items}</ul>
</div></body></html>"""
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)


def main():
    src = sys.argv[1]
    with open(src, encoding="utf-8") as f:
        data = json.load(f)
    out = os.path.join(ROOT, "weekly", data["week_of"] + ".html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(build_week(data))
    update_used(data)
    build_index()
    print("완료:", out)


if __name__ == "__main__":
    main()
