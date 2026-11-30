const player = document.querySelector('#video-khoa-hoc');
let pending = null;

function seek(time) {
  if (!Number.isFinite(time) || time < 0) return;
  if (player.readyState < HTMLMediaElement.HAVE_METADATA) {
    pending = time;
    return;
  }
  player.currentTime = Math.min(time, player.duration);
}

player.addEventListener('loadedmetadata', () => {
  if (pending !== null) seek(pending);
  pending = null;
});

function readTime() {
  const requested = new URL(location.href).searchParams.get('t');
  if (requested !== null && requested.trim()) seek(Number(requested));
}

document.addEventListener('click', event => {
  const link = event.target.closest('a[data-seek]');
  if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  history.replaceState(null, '', link.href);
  seek(Number(link.dataset.seek));
  player.scrollIntoView({block: 'center'});
  player.focus({preventScroll: true});
  player.play().catch(() => { /* Native controls remain available. */ });
});

readTime();
