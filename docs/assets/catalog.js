const filters = document.querySelector('#filters');
const groups = [...document.querySelectorAll('[data-chapter]')];
const buttons = [...filters.querySelectorAll('button')];
const result = document.querySelector('#filter-result');
filters.hidden = false;
for (const button of buttons) {
  button.addEventListener('click', () => {
    const mode = button.dataset.filter;
    for (const option of buttons) option.setAttribute('aria-pressed', String(option === button));
    let count = 0;
    for (const group of groups) {
      const cards = [...group.querySelectorAll('[data-state]')];
      for (const card of cards) card.hidden = mode !== 'all' && card.dataset.state !== mode;
      const visible = cards.filter(card => !card.hidden).length;
      group.hidden = visible === 0;
      count += visible;
    }
    result.textContent = 'Hiển thị ' + count + ' bài.';
  });
}
