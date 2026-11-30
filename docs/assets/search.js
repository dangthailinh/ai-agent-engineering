const input = document.querySelector('#q');
const statusLine = document.querySelector('#result-count');
const compact = text => text.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().replaceAll('đ', 'd');
const items = Array.from(document.querySelectorAll('.posts li'), row => ({
  row, text: compact(row.textContent + ' ' + row.dataset.chapter)
}));

function update() {
  const words = compact(input.value.trim()).split(/\s+/).filter(Boolean);
  let matches = 0;
  for (const {row, text} of items) {
    row.hidden = !words.every(word => text.includes(word));
    if (!row.hidden) matches++;
  }
  statusLine.textContent = matches ? matches + ' bài học' : 'Không tìm thấy bài phù hợp.';
}

function syncQuery() {
  const url = new URL(location.href);
  if (input.value.trim()) url.searchParams.set('q', input.value.trim());
  else url.searchParams.delete('q');
  history.replaceState(null, '', url);
  update();
}

input.value = input.value || new URL(location.href).searchParams.get('q') || '';
input.addEventListener('input', syncQuery);
input.form.addEventListener('submit', event => { event.preventDefault(); syncQuery(); });
update();
input.form.dataset.ready = 'true';
