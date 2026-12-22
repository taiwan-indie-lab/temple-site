/* 📣 廟方專用：把活動寫成臉書／LINE 貼文，附圖卡和連結，廟方複製就能貼到自己的粉專。
   文字全部從活動資料產生（時間、停駕點、延誤都跟著頁面走），不會自己編內容。 */
(function () {
  const start = () => run(window.__EV);
  if (window.__EV) start(); else window.addEventListener("ev-ready", start, { once: true });

  const clean = s => String(s || "").replace(/（.*?）|\(.*?\)/g, "").trim();
  const tag = s => "#" + clean(s).replace(/[^\p{L}\p{N}]/gu, "");
  const day = (d, y) => (y ? T.solarText(d) : T.solarText(d).replace(/^\d+\//, ""));

  // 介紹裡「廟方說…」「以廟方公告為準」這種我們站在旁邊講的句子，不能放進廟方自己的貼文
  const ownVoice = s => (String(s || "").match(/[^。！？]+[。！？]?/g) || []).filter(x => !/廟方|主辦單位|推估|暫定|參考|下面|這頁|本頁/.test(x)).join("").trim();
  // 時間有部分是我們推估的活動：貼文標「暫定」，也提醒廟方先改成正式時間
  const isDraftTime = ev => /推估|暫定|參考|預估/.test([ev.summary, ev.credit].concat((ev.stops || []).map(x => x.note)).join(" "));

  function build(C, kind) {
    const { ev, stops } = C, V = !!ev.venue;
    const s = new Date(ev.start), e = new Date(ev.end), multi = T.shortDate(s) !== T.shortDate(e);
    const temple = clean(ev.temple.name), url = T.shareUrl(ev), begin = V ? "開始" : "起駕";
    const tags = [...new Set([tag(ev.temple.name), tag(ev.title), V ? "" : "#遶境", "#廟會"].filter(x => x.length > 1))].join(" ");
    const when = `📅 ${day(s, true)}${multi ? " ～ " + day(e) : ""}　${T.lunar(s).text}\n⏰ ${multi ? T.shortDate(s) + " " : ""}${T.timeText(s)} ${begin}，預計 ${multi ? T.shortDate(e) + " " : ""}${T.timeText(e)} 結束${isDraftTime(ev) ? "（時間暫定）" : ""}`;
    const list = (arr, max) => arr.slice(0, max).map(x => `・${T.timeText(x.adj)}　${x.name}`).join("\n") + (arr.length > max ? `\n……共 ${arr.length} ${V ? "項" : "站"}，完整時間看下面連結` : "");
    const place = V && ev.temple.address ? `\n📍 ${ev.temple.address}` : "";
    const roads = (ev.traffic || []).filter(t => !t.kind).length;
    const more = `👇 ${V ? "節目時間、地點" : "路線地圖、每站預計時間"}${roads ? "、交通管制" : ""}都在這一頁`;

    if (kind === "off") return ev.status === "cancelled"
      ? `【取消公告】${ev.title}\n\n原訂 ${day(s, true)} 的活動取消，造成不便敬請見諒，也請幫忙轉告親友。\n\n最新消息看這裡：\n${url}\n\n${tags}`
      : `【延期公告】${ev.title}\n\n原訂 ${day(s, true)} 的活動延期，新的日期確定後會再公告，也請幫忙轉告親友。\n\n最新消息看這裡：\n${url}\n\n${tags}`;
    if (kind === "done") return `🙏 ${ev.title} 圓滿落幕\n\n感謝所有工作人員、陣頭和沿途信眾的參與，祈願神明保佑大家闔家平安。\n\n歡迎在留言分享你拍到的照片 📷\n\n${ev.recap ? "活動回顧：\n" + T.shareUrl(ev, "recap") : url}\n\n${tags}`;
    if (kind === "today") {
      // 多日活動：列「今天」的站；還沒開始就列第一天
      const now = T.now(), ref = now < s ? s : now > e ? e : now;
      const today = stops.filter(x => T.shortDate(x.adj) === T.shortDate(ref));
      const left = today.filter(x => x.adj >= now), arr = left.length ? left : today;
      const late = C.delay ? `\n⚠️ 目前行程延後約 ${C.delay} 分鐘，下面是調整後的時間。\n` : "";
      return `📢 今天！${ev.title}\n${late}\n${arr.length ? (V ? "接下來的節目：\n" : "今天預計經過：\n") + list(arr, 8) + "\n" : when + place + "\n"}\n${V ? "📱 現在進行到哪、最新公告看這裡：" : "📱 神轎大約到哪、最新公告看這裡："}\n${url}\n\n時間為預估，依現場狀況調整。\n\n${tags}`;
    }
    const mid = stops.slice(1, -1).filter(x => !/休息|續行|起駕|回駕|駐駕|用餐|入廟/.test(x.name)).filter((x, i, a) => a.findIndex(y => y.name === x.name) === i).map(x => clean(x.name));
    const via = !V && mid.length ? `\n🛕 沿途停駕：${mid.slice(0, 6).join("、")}${mid.length > 6 ? ` 等 ${mid.length} 站` : ""}` : "";
    const head = kind === "eve" ? `⏳ 明天就是 ${ev.title}！` : `【${temple}】${ev.title}`;
    const sum = ownVoice(ev.summary), intro = kind !== "eve" && sum ? `\n\n${sum}` : "";
    const tip = kind === "eve" ? `\n\n出門前記得看一下${roads ? "交通管制和" : ""}最新公告，路上注意安全 🙏` : "";
    return `${head}${intro}\n\n${when}${place}${via}${tip}\n\n${more}：\n${url}\n\n歡迎分享給親友，一起來參拜 🙏\n${tags}`;
  }

  function run(C) {
    const { ev } = C;
    if (T.params.get("draft") || T.params.get("mode") === "watch") return;   // 草稿還沒上線、親友模式不需要
    const st = T.eventStatus(ev).key, off = st === "cancelled" || st === "postponed";
    const KINDS = off ? [["off", st === "cancelled" ? "取消公告" : "延期公告"]] : [["pre", "活動預告"], ["eve", "明天提醒"], ["today", "當天貼文"], ["done", "圓滿感謝"]];
    let kind = off ? "off" : st === "done" ? "done" : st === "live" || T.relDays(new Date(ev.start)) === 0 ? "today" : T.relDays(new Date(ev.start)) === 1 ? "eve" : "pre";

    const box = document.createElement("details");
    box.className = "card post-kit no-print"; box.id = "post-kit";
    box.innerHTML = `<summary><h2 style="display:inline">📣 廟方專用：貼文寫好了</h2></summary>
      <p class="muted">文字、圖卡、連結都準備好了，貼到廟的臉書粉專或 LINE 群組就能用。不用登入，也不會自動發文。</p>
      <div class="kit-kinds" role="group" aria-label="選貼文種類">${KINDS.map(([k, n]) => `<button class="chip" data-kind="${k}">${n}</button>`).join("")}</div>
      <label class="field">1️⃣ 貼文文字（可以直接改）<textarea class="in" id="kit-text" rows="14"></textarea></label>
      <button class="btn" id="kit-copy" style="width:100%">📋 複製文字</button>
      ${off ? "" : `<p class="kit-step">2️⃣ 圖卡</p>
      <div id="kit-img" class="muted">圖卡準備中…</div>
      <div class="btn-row">
        <button class="btn ghost" id="kit-sq">⬇️ 方形圖卡</button>
        <button class="btn ghost" id="kit-story">⬇️ 限動直圖</button>
      </div>`}
      <p class="kit-step">${off ? "2️⃣" : "3️⃣"} 貼出去</p>
      <div class="btn-row">
        <button class="btn" id="kit-share" hidden>📤 圖文分享</button>
        <a class="btn ghost" href="${T.esc(ev.temple.facebook || "https://www.facebook.com/")}" target="_blank" rel="noopener">📘 開${ev.temple.facebook ? "粉專" : "臉書"}</a>
      </div>
      <p class="muted" style="font-size:.85rem">${isDraftTime(ev) ? "⚠️ 這場有些時間是我們推估的，<b>請先改成廟方的正式時間再發</b>。" : "發文前請廟方再核對一次日期和時間。"}</p>`;
    const ref = document.querySelector(".qr-box") || document.getElementById("app").lastElementChild;
    ref.before(box);

    const $ = id => box.querySelector("#" + id), ta = $("kit-text");
    const paint = () => {
      box.querySelectorAll("[data-kind]").forEach(b => { const on = b.dataset.kind === kind; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
      ta.value = build(C, kind);
    };
    box.querySelectorAll("[data-kind]").forEach(b => (b.onclick = () => { kind = b.dataset.kind; paint(); }));
    paint();

    const copy = async () => {
      try { await navigator.clipboard.writeText(ta.value); return true; }
      catch (e) { ta.focus(); ta.select(); try { return document.execCommand("copy"); } catch (e2) { return false; } }
    };
    $("kit-copy").onclick = async () => T.toast(await copy() ? "✅ 文字已複製，到臉書長按貼上" : "複製不了，請長按文字自己選取");

    // 圖卡程式打開這一塊才載入，一般信眾不用多下載
    let ready = null;
    const load = () => ready = ready || new Promise((ok, no) => {
      if (window.ShareCard) return ok();
      const v = (document.querySelector('script[src*="post-kit.js"]') || {}).src || "";
      const s = document.createElement("script");
      s.src = "assets/js/share-card.js" + (v.match(/\?v=.*$/) || [""])[0];
      s.onload = ok; s.onerror = () => { ready = null; s.remove(); no(new Error("load")); };
      document.head.appendChild(s);
    });
    const open = async () => {
      if (off || box.dataset.done) return;
      box.dataset.done = "1";
      try {
        await load();
        const img = new Image(); img.alt = `${ev.title} 圖卡`; img.src = ShareCard.draw(ev, C.url, false).toDataURL("image/png");
        $("kit-img").replaceChildren(img);
        // 手機才有「連圖一起分享」；電腦就下載圖卡再上傳
        const probe = new File([""], "a.png", { type: "image/png" });
        if (navigator.canShare && navigator.canShare({ files: [probe] })) $("kit-share").hidden = false;
      } catch (e) { delete box.dataset.done; $("kit-img").textContent = "圖卡載入失敗，請確認網路後把這一塊收起來再打開。"; }
    };
    box.addEventListener("toggle", () => { if (box.open) open(); });
    if (!off) {
      const save = story => load().then(() => ShareCard.save(ev, C.url, story)).catch(() => T.toast("圖卡載入失敗，請再試一次"));
      $("kit-sq").onclick = () => save(false);
      $("kit-story").onclick = () => save(true);
      $("kit-share").onclick = async () => {
        // 臉書 App 常常只收圖、不收文字，所以先把文字複製好
        if (await copy()) T.toast("文字也複製好了，沒帶到就長按貼上");
        if (!(await ShareCard.share(ev, C.url, ta.value))) save(false);
      };
    }
    if (T.params.get("kit") || location.hash === "#post-kit") { box.open = true; setTimeout(() => box.scrollIntoView(), 300); }
  }
})();
