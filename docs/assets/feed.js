(() => {
  "use strict";
  const byId = id => document.getElementById(id);
  const list = byId("feed-list");
  const kind = byId("feed-kind");
  const search = byId("feed-search");
  const onlySaved = byId("feed-saved");
  const refresh = byId("feed-refresh");
  const kinds = { article: "Bài viết", skill: "Skill", video: "Video", image: "Hình ảnh", guide: "Hướng dẫn", release: "Bản phát hành" };
  const localSources = { aidex: "AIDEX", spec: "Agent Skills" };
  const lessons = {
    "Harness": "harness-engineering", "Agent": "vong-lap-agent", "SDK": "agent-dau-tien",
    "Agent Skills": "agent-skills", "RAG": "truy-xuat-tai-lieu", "Đánh giá": "danh-gia",
    "Tài liệu và dữ liệu": "truy-xuat-tai-lieu", "Đa phương thức": "chung-tu-da-phuong-thuc",
    "Lập trình với AI": "coding-agent"
  };
  const storeKey = "aidex.feed.saved.v1";
  const pageSize = 12;
  let archive;
  let names;
  let limit = pageSize;
  const selected = new Set();
  let saved = new Set();
  let returning = history.state?.aidexFeed;
  try {
    const stored = JSON.parse(localStorage.getItem(storeKey) || "[]");
    if (Array.isArray(stored)) saved = new Set(stored.filter(id => typeof id === "string"));
  } catch { /* Reading still works without local storage. */ }

  const fold = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replaceAll("đ", "d");
  const stamp = r => r.published || r.changed || r.seen || "";
  const day = s => new Date(s).toLocaleDateString("vi-VN");
  const moment = s => new Date(s).toLocaleString("vi-VN", { dateStyle: "short", timeStyle: "short" });
  const ui = (tag, value, className) => {
    const node = document.createElement(tag);
    if (value) node.textContent = value;
    if (className) node.className = className;
    return node;
  };
  function link(value, url) {
    const a = ui("a", value);
    if (url.startsWith("https://")) a.href = url;
    else if (/^[a-z0-9-]+\/[\w./-]+$/.test(url) && !url.includes("..")) a.href = "../" + url;
    return a;
  }

  function filtersChanged() { limit = pageSize; render(); }
  function mix(rows) {
    const queues = new Map();
    for (const row of rows) {
      if (!queues.has(row.source)) queues.set(row.source, []);
      queues.get(row.source).push(row);
    }
    const result = [];
    while (queues.size) {
      for (const [key, queue] of queues) {
        result.push(queue.shift());
        if (!queue.length) queues.delete(key);
      }
    }
    return result;
  }
  function makeCard(row) {
    const li = ui("li", "", "feed-card");
    const meta = [names[row.source], kinds[row.kind], row.topic];
    if (row.published) meta.push(day(row.published));
    else if (stamp(row)) meta.push("Ghi nhận " + day(stamp(row)));
    li.append(ui("p", meta.join(" · "), "feed-meta"));
    const body = ui("div", "", "feed-card-body");
    const content = ui("div");
    const heading = ui("h3");
    const reader = ui("a", row.title);
    reader.href = "doc/" + encodeURIComponent(row.id) + "/";
    reader.dataset.reader = row.id;
    heading.append(reader);
    content.append(heading);
    if (row.note) content.append(ui("p", row.note, "feed-note"));
    if (row.excerpt) {
      const excerpt = ui("p", "“" + row.excerpt + "”", "feed-note");
      excerpt.lang = "en";
      content.append(excerpt);
    }
    body.append(content);
    if (row.kind === "image" || row.poster) {
      const preview = ui("img");
      preview.alt = "";
      preview.loading = "lazy";
      preview.src = "../" + (row.poster || row.url);
      body.append(preview);
    }
    li.append(body);
    const actions = ui("div", "", "feed-actions");
    const bookmark = ui("button", saved.has(row.id) ? "✓ Đã lưu" : "+ Lưu");
    bookmark.type = "button";
    bookmark.className = "feed-save";
    bookmark.dataset.save = row.id;
    bookmark.setAttribute("aria-label", (saved.has(row.id) ? "Bỏ lưu " : "Lưu ") + row.title);
    bookmark.setAttribute("aria-pressed", String(saved.has(row.id)));
    actions.append(bookmark);
    if (row.file) {
      const ext = row.file.split(".").pop().toUpperCase();
      const download = link("Tải " + ext + " ↓", row.file);
      download.download = "";
      actions.append(download);
    }
    if (lessons[row.topic] && row.source !== "aidex") {
      actions.append(link("Bài học liên quan →", "bai/" + lessons[row.topic] + "/"));
    }
    li.append(actions);
    return li;
  }

  function render() {
    const words = fold(search.value.trim()).split(/\s+/).filter(Boolean);
    const rows = archive.items.filter(r => {
      if (kind.value && r.kind !== kind.value || onlySaved.checked && !saved.has(r.id)) return false;
      if (selected.size && !selected.has(r.source)) return false;
      const haystack = fold([r.title, r.topic, r.note || "", r.excerpt || "", names[r.source], kinds[r.kind]].join(" "));
      return words.every(word => haystack.includes(word));
    }).sort((a, b) => stamp(b).localeCompare(stamp(a)) || a.title.localeCompare(b.title, "vi"));
    const result = byId("feed-order").value === "mix" ? mix(rows) : rows;
    list.replaceChildren(...result.slice(0, limit).map(makeCard));
    byId("feed-count").textContent = result.length
      ? "Hiển thị " + Math.min(limit, result.length) + " / " + result.length + " mục"
      : onlySaved.checked && !saved.size ? "Chưa lưu mục nào. Bỏ chọn bộ lọc đã lưu để khám phá kho." : "Không tìm thấy mục phù hợp.";
    byId("saved-count").textContent = "(" + saved.size + ")";
    byId("publisher-count").textContent = selected.size ? "(" + selected.size + ")" : "(tất cả)";
    byId("feed-more").hidden = limit >= result.length;
    byId("feed-reset").hidden = !(words.length || selected.size || kind.value || onlySaved.checked);
  }
  function updateSources() {
    names = { ...Object.fromEntries(archive.sources.map(s => [s.id, s.name])), ...localSources };
    const filters = byId("feed-checkboxes");
    const health = byId("feed-health");
    filters.replaceChildren();
    health.replaceChildren();
    for (const [id, name] of Object.entries(names)) {
      const label = ui("label");
      const checkbox = ui("input");
      checkbox.type = "checkbox";
      checkbox.value = id;
      checkbox.checked = selected.has(id);
      label.append(checkbox, " " + name);
      filters.append(label);
    }
    for (const source of archive.sources) {
      const li = ui("li");
      li.append(link(source.name, source.home));
      const status = source.ok ? "đã đồng bộ" : "tạm lỗi, giữ dữ liệu cũ";
      li.append(" · " + status);
      if (source.lastSuccess) li.append(ui("span", " · " + moment(source.lastSuccess), "feed-health-time"));
      health.append(li);
    }
    byId("feed-checked").textContent = "Lần kiểm tra nguồn " + moment(archive.checked);
  }
  async function load(manual) {
    refresh.disabled = true;
    const message = byId("feed-message");
    message.textContent = manual ? "Đang kiểm tra bản xuất bản…" : "";
    try {
      const response = await fetch("kho.json", { cache: "no-store", signal: AbortSignal.timeout(20000) });
      if (!response.ok) throw Error("HTTP " + response.status);
      const next = await response.json();
      if (next.schema !== 1 || !Array.isArray(next.items) || !Array.isArray(next.sources)) throw Error("Invalid archive");
      const unchanged = next.checked === archive?.checked;
      archive = next;
      updateSources();
      if (returning) {
        kind.value = returning.kind || "";
        search.value = returning.query || "";
        onlySaved.checked = !!returning.saved;
        byId("feed-order").value = returning.order || "mix";
        limit = Math.max(pageSize, Number(returning.limit) || pageSize);
        byId("feed-publishers").open = !!returning.open;
        for (const input of byId("feed-checkboxes").querySelectorAll("input")) {
          input.checked = returning.sources?.includes(input.value) || false;
          if (input.checked) selected.add(input.value);
        }
      }
      render();
      byId("feed-fallback").hidden = true;
      byId("feed-tools").hidden = false;
      if (returning) {
        const last = returning;
        returning = null;
        requestAnimationFrame(() => {
          list.querySelector('[data-reader="' + CSS.escape(last.id) + '"]')?.focus({ preventScroll: true });
          window.scrollTo(0, last.top);
        });
      }
      if (manual) message.textContent = unchanged ? "Đang hiển thị bản mới nhất đã xuất bản." : "Đã tải bản cập nhật mới.";
    } catch {
      message.textContent = archive ? "Chưa tải được bản mới. Các mục đang mở vẫn đọc được." : "Chưa tải được kho. Các liên kết đọc ngay nằm bên dưới.";
      if (!archive) {
        const retry = ui("button", "Thử tải lại", "feed-button");
        retry.onclick = () => load(false);
        message.append(" ", retry);
      }
    } finally { refresh.disabled = false; }
  }
  kind.add(new Option("Mọi định dạng", ""));
  for (const [value, label] of Object.entries(kinds)) kind.add(new Option(label, value));
  byId("feed-filters").addEventListener("submit", e => e.preventDefault());
  search.addEventListener("input", filtersChanged);
  for (const control of [kind, onlySaved, byId("feed-order")]) control.addEventListener("change", filtersChanged);
  byId("feed-checkboxes").addEventListener("change", ({ target }) => {
    if (target.checked) selected.add(target.value); else selected.delete(target.value);
    filtersChanged();
  });
  byId("feed-reset").onclick = () => {
    byId("feed-filters").reset();
    selected.clear();
    filtersChanged();
    search.focus();
  };
  byId("feed-more").onclick = () => {
    const first = list.children.length;
    limit += pageSize;
    render();
    list.children[first]?.querySelector("h3 a")?.focus();
  };
  list.addEventListener("click", e => {
    const reader = e.target.closest("[data-reader]");
    if (reader && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.altKey) {
      const view = {id: reader.dataset.reader, top: scrollY, query: search.value,
        kind: kind.value, order: byId("feed-order").value, saved: onlySaved.checked,
        limit, sources: [...selected], open: byId("feed-publishers").open};
      history.replaceState({ ...history.state, aidexFeed: view }, "");
    }
    const button = e.target.closest("[data-save]");
    if (!button) return;
    const id = button.dataset.save;
    const index = [...list.children].indexOf(button.closest("li"));
    if (saved.has(id)) saved.delete(id); else saved.add(id);
    try { localStorage.setItem(storeKey, JSON.stringify([...saved])); }
    catch { byId("feed-message").textContent = "Trình duyệt chỉ giữ được dấu lưu trong lần mở này."; }
    render();
    (list.querySelector('[data-save="' + CSS.escape(id) + '"]') ||
      list.children[Math.min(index, list.children.length - 1)]?.querySelector("button") || onlySaved).focus();
  });
  refresh.onclick = () => load(true);
  load(false);
})();
