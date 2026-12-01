(() => {
  const input = document.getElementById("sdk-q");
  const rows = [...document.querySelectorAll("[data-search]")];
  const groups = document.querySelectorAll(".sdk-group");
  const normalize = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replaceAll("đ","d");
  function filter() {
    const words = normalize(input.value.trim()).split(/\s+/);
    let count = 0;
    for (const row of rows) {
      row.hidden = !words.every(w => normalize(row.dataset.search).includes(w));
      if (!row.hidden) count++;
    }
    for (const group of groups) group.hidden = !group.querySelector("li:not([hidden])");
    document.getElementById("sdk-count").textContent = count ? count + " trang" : "Không có trang phù hợp.";
  }
  input.addEventListener("input", filter);
  document.getElementById("sdk-find").hidden = false;
  filter();
})();
