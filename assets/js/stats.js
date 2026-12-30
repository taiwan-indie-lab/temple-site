/* 訪客統計（Cloudflare Web Analytics，免費）：看每天多少人來、看哪些頁、從哪裡來。
   TOKEN 留空 = 不統計，也不會連到 Cloudflare。TOKEN 會出現在網頁原始碼裡，本來就是公開的，不是密碼。
   後台在 Cloudflare → Web Analytics。網址「?」後面的參數 Cloudflare 不記錄，
   所以每一場活動、每一間廟會合併算在 event.html、temple.html。 */
(function () {
  const TOKEN = "";
  if (!TOKEN || location.protocol !== "https:") return;   // 自己電腦上看（http）不列入
  const s = document.createElement("script");
  s.type = "module";
  s.src = "https://static.cloudflareinsights.com/beacon.min.js";
  s.setAttribute("data-cf-beacon", JSON.stringify({ token: TOKEN }));
  document.body.appendChild(s);
})();
