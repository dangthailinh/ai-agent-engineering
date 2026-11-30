(() => {
  const back = document.querySelector("[data-return-feed]");
  if (!back || !document.referrer || history.length < 2) return;
  const previous = new URL(document.referrer);
  const catalog = new URL(back.href);
  if (previous.origin !== catalog.origin || previous.pathname !== catalog.pathname) return;
  for (const link of document.querySelectorAll("[data-return-feed]")) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      history.back();
    });
  }
})();
