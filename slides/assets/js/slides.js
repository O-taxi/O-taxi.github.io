// data-slide-deck を持つページだけでページ送りを有効にします。
const deck = document.querySelector('[data-slide-deck]');

if (deck) {
  const slides = [...deck.querySelectorAll('[data-slide]')];
  const controls = deck.querySelector('[data-slide-controls]');
  const previous = deck.querySelector('[data-slide-previous]');
  const next = deck.querySelector('[data-slide-next]');
  const status = deck.querySelector('[data-slide-status]');
  const fullscreenButton = deck.querySelector('[data-slide-fullscreen]');
  const fullscreenLabel = deck.querySelector('[data-slide-fullscreen-label]');
  const fullscreenTarget = deck.closest('.deck-stage');
  let current = 0;

  function render(focusHeading = false) {
    const index = slides.findIndex(slide => `#${slide.id}` === location.hash);
    current = index < 0 ? 0 : index;
    slides.forEach((slide, i) => { slide.hidden = i !== current; });
    previous.disabled = current === 0;
    next.disabled = current === slides.length - 1;
    status.textContent = `${current + 1} / ${slides.length}`;
    if (focusHeading) slides[current].querySelector('h1, h2').focus();
  }

  function move(index) {
    if (index < 0 || index >= slides.length || index === current) return;
    location.hash = slides[index].id;
  }

  function updateFullscreenButton() {
    if (!fullscreenButton || !fullscreenLabel) return;
    const active = document.fullscreenElement === fullscreenTarget;
    fullscreenButton.setAttribute('aria-pressed', String(active));
    fullscreenButton.setAttribute('aria-label', active ? '全画面表示を終了' : '全画面で表示');
    fullscreenLabel.textContent = active ? '終了' : '全画面';
  }

  async function toggleFullscreen() {
    if (!fullscreenTarget || !document.fullscreenEnabled) return;
    try {
      if (document.fullscreenElement === fullscreenTarget) {
        await document.exitFullscreen();
      } else {
        await fullscreenTarget.requestFullscreen();
      }
    } catch (error) {
      console.warn('全画面表示へ切り替えられませんでした。', error);
    }
  }

  if (slides.length && controls && previous && next && status) {
    render();
    controls.hidden = false;
    previous.addEventListener('click', () => move(current - 1));
    next.addEventListener('click', () => move(current + 1));
    window.addEventListener('hashchange', () => render(true));
    if (fullscreenButton && fullscreenTarget && document.fullscreenEnabled) {
      fullscreenButton.hidden = false;
      fullscreenButton.addEventListener('click', toggleFullscreen);
      document.addEventListener('fullscreenchange', updateFullscreenButton);
      updateFullscreenButton();
    }
    document.addEventListener('keydown', event => {
      if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      if (event.target.closest('a, button, input, textarea, select, [contenteditable], pre')) return;
      if (event.key.toLowerCase() === 'f') {
        event.preventDefault();
        toggleFullscreen();
        return;
      }
      const destinations = { ArrowLeft: current - 1, ArrowRight: current + 1, Home: 0, End: slides.length - 1 };
      if (!(event.key in destinations)) return;
      event.preventDefault();
      move(destinations[event.key]);
    });
  }
}
