// Load source Markdown directly from its publisher when the reader requests it.
(() => {
  const panel = document.querySelector("[data-document]");
  if (!panel) return;
  const status = panel.querySelector(".skill-status");
  const output = panel.querySelector(".skill-content");
  let loaded = false;
  let pending = false;

  function display(markdown) {
    const parser = window.markdownit({html: false});
    function resolve(value) {
      try {
        const url = new URL(value, panel.dataset.document);
        return url.protocol === "https:" ? url : null;
      } catch { return null; }
    }
    parser.validateLink = value => Boolean(resolve(value));
    const tokens = parser.parse(markdown.replace(/\r\n/g, "\n").replace(/^---\n[\s\S]*?\n---\s*\n/, ""), {});
    function prepare(token) {
      for (const attr of ["src", "href"]) {
        const value = token.attrGet(attr);
        if (value) token.attrSet(attr, resolve(value)?.href || "");
      }
      if (token.type === "image") token.attrSet("loading", "lazy");
      if (token.type === "heading_open" || token.type === "heading_close") {
        token.tag = "h" + Math.min(6, Number(token.tag.slice(1)) + 2);
      }
      token.children?.forEach(prepare);
    }
    tokens.forEach(prepare);
    output.innerHTML = parser.renderer.render(tokens, parser.options, {});
    for (const table of output.querySelectorAll("table")) {
      const box = document.createElement("div");
      box.className = "reader-table";
      box.tabIndex = 0;
      table.replaceWith(box);
      box.append(table);
    }
  }
  async function read() {
    if (!panel.open || loaded || pending) return;
    pending = true;
    status.textContent = "Đang tải văn bản từ nhà xuất bản…";
    try {
      const res = await fetch(panel.dataset.document, {credentials: "omit", referrerPolicy: "no-referrer", signal: AbortSignal.timeout(15000)});
      if (!res.ok) throw new Error("HTTP " + res.status);
      const body = await res.text();
      if (!body.trim() || body.length > 1000000) throw new Error("Invalid document");
      display(body);
      loaded = true;
      status.textContent = "Bản gốc tiếng Anh từ kho của tác giả.";
    } catch {
      const retry = document.createElement("button");
      retry.type = "button";
      retry.className = "feed-button";
      retry.textContent = "Thử lại";
      retry.onclick = read;
      status.replaceChildren("Chưa tải được bản gốc. ", retry);
    } finally { pending = false; }
  }
  panel.addEventListener("toggle", read);
  if (panel.open) read();
})();
