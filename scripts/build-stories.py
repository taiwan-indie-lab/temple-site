#!/usr/bin/env python3
"""廟宇故事・鄉土小教室：data/stories.json → stories/index.html + stories/<slug>.html（靜態頁，老師可投影、列印）
也會更新 assets/js/temple.js 裡 /*STORIES*/ 那一行（寺廟頁顯示「讀這間廟的故事」）。
用法：python3 scripts/build-stories.py"""
import json, os, re, html
from urllib.parse import quote
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BASE = "https://taiwan-indie-lab.github.io/temple-site/"
D = json.load(open("data/stories.json", encoding="utf-8"))
S = D["stories"]
e = html.escape
os.makedirs("stories", exist_ok=True)

STYLE = """<style>
.st-hero .emoji{font-size:2.4rem;line-height:1}
.st-sec h2{margin-top:0}
.st-sec p,.st-sec li{font-size:1.08rem;line-height:1.9}
.st-sec ul{padding-left:1.2em}
.quiz-opt{display:block;margin:6px 0;padding:8px 12px;border:2px solid var(--line);border-radius:12px;background:#fff;font-size:1.05rem}
.quiz details{margin-top:10px}.quiz summary{cursor:pointer;font-weight:700;color:var(--red,#b3261e)}
.src li{font-size:.9rem;line-height:1.6;word-break:break-all}
.st-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.st-card{display:block;text-decoration:none;color:inherit;margin:0}
.st-card b{font-size:1.15rem}.st-card .emoji{font-size:1.6rem;float:right}
.st-nav{display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap}
.write{border-bottom:1px dashed #999;height:2.2em;display:none}
@media print{.topbar,.no-print,footer{display:none!important}.card{box-shadow:none;border:1px solid #ccc;break-inside:avoid}.write{display:block}body{background:#fff}.quiz details{display:none}a{color:inherit;text-decoration:none}}
</style>"""

def head(title, desc, path):
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}｜廟會通</title>
  <meta name="description" content="{e(desc)}">
  <link rel="canonical" href="{BASE}{path}">
  <meta property="og:title" content="{e(title)}｜廟會通">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:image" content="{BASE}assets/og.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#b3261e">
  <link rel="icon" href="../assets/icons/icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="../assets/css/style.css">
  {STYLE}
</head>
<body>"""

SAY = """<script>
document.querySelectorAll("[data-say]").forEach(function (b) {
  if (!("speechSynthesis" in window)) { b.remove(); return; }
  b.addEventListener("click", function () {
    speechSynthesis.cancel();
    var t = Array.prototype.map.call(document.querySelectorAll(".st-sec [data-text]"), function (x) { return x.innerText; }).join("。");
    var u = new SpeechSynthesisUtterance(t.replace(/[（）「」]/g, "，")); u.lang = "zh-TW"; u.rate = 0.85;
    var v = speechSynthesis.getVoices().find(function (v) { return /zh[-_]TW/i.test(v.lang); }); if (v) u.voice = v;
    speechSynthesis.speak(u);
  });
});
document.querySelectorAll("[data-print]").forEach(function (b) { b.addEventListener("click", function () { window.print(); }); });
</script>"""

FOOT = """  <footer><p>內容整理自政府觀光、文化單位與媒體的公開資料，每篇附出處；標「相傳」的是民間傳說。各廟說法可能不同，歡迎廟方、老師<a href="../for-temples.html">來信指正</a>。</p><p>歡迎學校、老師免費用於教學（請註明出處「台灣廟會繞境通」）。</p></footer>"""

def para(xs): return "".join(f"<p>{x}</p>" for x in xs)

def food_html(s):
    f = s.get("food")
    if not f: return ""
    # 每家店附 Google 地圖搜尋連結（店名＋廟所在的區），從臉書點進來的人可以直接找路
    gm = lambda n: "https://www.google.com/maps/search/?api=1&query=" + quote(f"{n} {s.get('place', '')}")
    items = "".join(f'<li><b>{e(n)}</b>：{e(t)} <a class="food-map" href="{e(gm(n))}" target="_blank" rel="noopener">📍 地圖</a></li>' for n, t in f["items"])
    src = "、".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a>' for t, u in f["src"])
    return f"""<section class="card st-sec no-print" id="food"><h2>🍜 拜完吃什麼？</h2><p>{e(f["intro"])}</p><ul>{items}</ul>
      <p class="muted" style="font-size:.85rem">店家資料整理自：{src}。小店常會調整營業時間或歇業，出發前請先查一下。本站與店家沒有合作，不收廣告費。</p></section>"""

order = {s["slug"]: i for i, s in enumerate(S)}
for i, s in enumerate(S):
    q = s["quiz"]
    opts = "".join(f'<label class="quiz-opt"><input type="radio" name="q"> {"ABC"[k]}. {e(o)}</label>' for k, o in enumerate(q["options"]))
    prev, nxt = S[i - 1] if i else None, S[i + 1] if i + 1 < len(S) else None
    src = "".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a></li>' for t, u in s["sources"])
    desc = f'{s["name"]}（{s["place"]}，主祀{s["god"]}）：{s["tagline"]}。國小鄉土教材：廟的由來、神明故事、看點和考考你。'
    out = head(f'{s["name"]}的故事', desc, f'stories/{s["slug"]}.html') + f"""
  <header class="topbar"><a href="index.html">‹ 廟宇故事</a><h1>📖 鄉土小教室</h1></header>
  <main class="wrap">
    <section class="card hero st-hero">
      <span class="emoji" aria-hidden="true">{s["emoji"]}</span>
      <h2>{e(s["name"])}</h2>
      <p class="temple">📍 {e(s["place"])}　🙏 主祀 {e(s["god"])}</p>
      <p><b>{e(s["tagline"])}</b></p>
      <p class="write">班級：＿＿＿＿　座號：＿＿＿　姓名：＿＿＿＿＿＿</p>
      <div class="btn-row no-print">
        {f'<a class="btn" href="../temple.html?id={s["id"]}">🛕 地址、導航</a>' if s.get("id") else '<a class="btn" href="../index.html">📍 找我附近的廟</a>'}
        <button class="btn ghost" data-say>🔊 唸給我聽</button>
        <button class="btn ghost" data-print>🖨️ 列印學習單</button>
      </div>
    </section>
    <section class="card st-sec"><h2>📜 廟是怎麼來的？</h2><div data-text>{para(s["origin"])}</div></section>
    <section class="card st-sec"><h2>🙏 主神的故事</h2><div data-text>{para(s["deity"])}</div></section>
    <section class="card st-sec"><h2>👀 去廟裡找找看</h2><ul data-text>{"".join(f"<li>{h}</li>" for h in s["highlights"])}</ul></section>
    <section class="card st-sec quiz"><h2>❓ 考考你</h2><p><b>{e(q["q"])}</b></p>{opts}
      <details><summary>看答案</summary><p>答案是 <b>{"ABC"[q["answer"]]}. {e(q["options"][q["answer"]])}</b>。{e(q["why"])}</p></details></section>
    <section class="card st-sec"><h2>💭 想一想、聊一聊</h2><p>{e(s["think"])}</p><p class="write"></p><p class="write"></p></section>
    {food_html(s)}
    <section class="card src"><h2>📚 資料出處</h2><ul>{src}</ul></section>
    <nav class="st-nav no-print">
      {f'<a class="btn ghost" href="{prev["slug"]}.html">‹ {e(prev["name"])}</a>' if prev else '<span></span>'}
      <a class="btn ghost" href="index.html">全部廟宇故事</a>
      {f'<a class="btn ghost" href="{nxt["slug"]}.html">{e(nxt["name"])} ›</a>' if nxt else '<span></span>'}
    </nav>
  </main>
{FOOT}
{SAY}
  <script defer src="../assets/js/stats.js"></script>
</body>
</html>
"""
    open(f'stories/{s["slug"]}.html', "w", encoding="utf-8").write(out)

cards = "".join(f'<a class="card st-card" href="{s["slug"]}.html"><span class="emoji" aria-hidden="true">{s["emoji"]}</span><b>{e(s["name"])}</b><br><small class="muted">📍 {e(s["place"])}・{e(s["god"])}</small><p>{e(s["tagline"])}{"　<span class=\"badge\">🍜 附近美食</span>" if s.get("food") else ""}</p></a>' for s in S)
idx = head("廟宇故事・鄉土小教室", f'{len(S)} 間臺灣代表性廟宇的由來、神明故事、建築看點與「考考你」，用國小學生看得懂的話寫成，可投影、可列印成學習單。', "stories/") + f"""
  <header class="topbar"><a href="../index.html">‹ 全台</a><h1>📖 廟宇故事</h1></header>
  <main class="wrap">
    <section class="card hero">
      <h2>廟宇故事・鄉土小教室</h2>
      <p>{e(D["about"])}</p>
      <p>每一篇都有：📜 廟的由來、🙏 主神的故事、👀 去廟裡找找看、❓ 考考你、💭 想一想。</p>
    </section>
    <section class="card">
      <h2>👩‍🏫 給老師</h2>
      <ul>
        <li>每篇約 5 分鐘讀完，適合國小中、高年級「認識家鄉」「家鄉的信仰與節慶」等單元。</li>
        <li>可以直接投影；按「🖨️ 列印學習單」會加上姓名欄、寫字線，並隱藏答案。</li>
        <li>「🔊 唸給我聽」可以讓低年級或識字較少的孩子用聽的。</li>
        <li>帶學生校外參訪前，可以先讀「去廟裡找找看」，到現場分組找。</li>
      </ul>
    </section>
    <div class="st-grid">{cards}</div>
    <section class="card"><p class="muted">更多廟宇陸續加入。想推薦你家鄉的廟？<a href="../for-temples.html">告訴我們</a>。</p>
      <div class="btn-row"><a class="btn" href="../index.html">🛕 找附近的廟</a><a class="btn ghost" href="../guide.html">🙏 拜拜指南</a></div></section>
  </main>
{FOOT}
  <script defer src="../assets/js/stats.js"></script>
</body>
</html>
"""
open("stories/index.html", "w", encoding="utf-8").write(idx)

# 寺廟頁：有故事的廟顯示連結
js = open("assets/js/temple.js", encoding="utf-8").read()
m = json.dumps({s["id"]: s["slug"] for s in S if s.get("id")}, ensure_ascii=False, separators=(",", ":"))
js2 = re.sub(r"const STORIES = \{.*?\}; /\*STORIES\*/", f"const STORIES = {m}; /*STORIES*/", js)
if js2 != js: open("assets/js/temple.js", "w", encoding="utf-8").write(js2)
print(f"{len(S)} 篇 → stories/")

# sitemap：把故事頁加進去（已經有就不重複）
from datetime import date
urls = [BASE + "stories/"] + [f'{BASE}stories/{s["slug"]}.html' for s in S]
sm = open("sitemap.xml", encoding="utf-8").read()
add = "".join(f"  <url><loc>{e(u)}</loc><lastmod>{date.today().isoformat()}</lastmod></url>\n" for u in urls if f"<loc>{e(u)}</loc>" not in sm)
if add:
    open("sitemap.xml", "w", encoding="utf-8", newline="\n").write(sm.replace("</urlset>", add + "</urlset>"))
