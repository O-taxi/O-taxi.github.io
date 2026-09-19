// data-slide-deck を持つページだけでページ送りを有効にします。
const deck = document.querySelector('[data-slide-deck]');

if (deck) {
  const footer = deck.querySelector('[data-slide-footer]');

  if (footer) {
    const backLink = document.createElement('a');
    backLink.href = footer.dataset.indexHref || '../index.html';
    backLink.textContent = '← スライド一覧へ';

    const controls = document.createElement('nav');
    controls.className = 'slide-controls';
    controls.dataset.slideControls = '';
    controls.setAttribute('aria-label', 'スライドのページ送り');
    controls.hidden = true;

    const previous = document.createElement('button');
    previous.type = 'button';
    previous.dataset.slidePrevious = '';
    previous.setAttribute('aria-label', '前のスライド');
    previous.textContent = '←';

    const status = document.createElement('span');
    status.dataset.slideStatus = '';
    status.setAttribute('role', 'status');
    status.setAttribute('aria-live', 'polite');
    status.setAttribute('aria-atomic', 'true');

    const next = document.createElement('button');
    next.type = 'button';
    next.dataset.slideNext = '';
    next.setAttribute('aria-label', '次のスライド');
    next.textContent = '→';
    controls.append(previous, status, next);

    const meta = document.createElement('div');
    meta.className = 'slide-footer__meta';
    meta.setAttribute('aria-label', '発表情報');

    if (footer.dataset.event) {
      const event = document.createElement('span');
      event.className = 'slide-event';
      event.textContent = footer.dataset.event;
      meta.append(event);
    }
    if (footer.dataset.date) {
      const eventDate = document.createElement('time');
      eventDate.className = 'slide-date';
      eventDate.dateTime = footer.dataset.date;
      eventDate.textContent = footer.dataset.date;
      meta.append(eventDate);
    }
    if (footer.dataset.affiliationLogo) {
      const logo = document.createElement('img');
      logo.className = 'slide-affiliation-logo';
      logo.src = footer.dataset.affiliationLogo;
      logo.alt = footer.dataset.affiliationName || '';
      meta.append(logo);
    }

    const fullscreenButton = document.createElement('button');
    fullscreenButton.className = 'slide-fullscreen';
    fullscreenButton.type = 'button';
    fullscreenButton.dataset.slideFullscreen = '';
    fullscreenButton.hidden = true;

    const fullscreenIcon = document.createElement('span');
    fullscreenIcon.setAttribute('aria-hidden', 'true');
    fullscreenIcon.textContent = '⛶';
    const fullscreenLabel = document.createElement('span');
    fullscreenLabel.dataset.slideFullscreenLabel = '';
    fullscreenLabel.textContent = '全画面';
    fullscreenButton.append(fullscreenIcon, fullscreenLabel);

    const right = document.createElement('div');
    right.className = 'slide-footer__right';
    right.append(meta, fullscreenButton);
    footer.replaceChildren(backLink, controls, right);
  }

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
