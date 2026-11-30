(() => {
  const html = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: dark)');
  const key = 'agent-notes.theme';
  let choice;
  try { choice = localStorage.getItem(key); } catch { /* Use the system theme. */ }

  function applyTheme() {
    const dark = choice === 'dark' || (choice !== 'light' && system.matches);
    html.dataset.theme = dark ? 'dark' : 'light';
    const button = document.querySelector('.theme-btn');
    if (button) {
      const label = dark ? 'Chuyển sang giao diện sáng' : 'Chuyển sang giao diện tối';
      button.setAttribute('aria-label', label);
      button.title = label;
    }
  }

  html.classList.add('js');
  applyTheme();
  system.addEventListener('change', applyTheme);
  window.addEventListener('DOMContentLoaded', () => {
    applyTheme();
    document.querySelector('.theme-btn').addEventListener('click', () => {
      choice = html.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem(key, choice); } catch { /* Still apply for this page. */ }
      applyTheme();
    });

    const header = document.querySelector('header');
    const menu = header.querySelector('.menu-btn');
    function setMenu(open) {
      header.classList.toggle('open', open);
      menu.setAttribute('aria-expanded', String(open));
      menu.setAttribute('aria-label', open ? 'Đóng menu' : 'Mở menu');
    }
    menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
    header.addEventListener('keydown', event => {
      if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
        setMenu(false);
        menu.focus();
      }
    });
    matchMedia('(min-width: 640px)').addEventListener('change', () => setMenu(false));
    const contents = document.querySelector('.toc');
    if (contents) {
      const wide = matchMedia('(min-width: 1260px)');
      contents.open = wide.matches;
      wide.addEventListener('change', () => { contents.open = wide.matches; });
    }
  });
})();
