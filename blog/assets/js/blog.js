const toc = document.querySelector('[data-blog-toc]');
const tocList = document.querySelector('[data-blog-toc-list]');
const headings = [...document.querySelectorAll('.article-body h2, .article-body h3')];

if (toc && tocList) {
  if (!headings.length) {
    toc.hidden = true;
  } else {
    const usedIds = new Set(
      [...document.querySelectorAll('[id]')].map(element => element.id)
    );
    const links = new Map();

    headings.forEach((heading, index) => {
      if (!heading.id) {
        const base = heading.textContent
          .normalize('NFKC')
          .toLocaleLowerCase('ja')
          .replace(/\s+/g, '-')
          .replace(/[^\w\u3040-\u30ff\u3400-\u9fff-]/g, '') || `section-${index + 1}`;
        let candidate = base;
        let suffix = 2;
        while (usedIds.has(candidate)) candidate = `${base}-${suffix++}`;
        heading.id = candidate;
        usedIds.add(candidate);
      }

      const item = document.createElement('li');
      if (heading.tagName === 'H3') item.classList.add('toc-level-3');
      const link = document.createElement('a');
      link.href = `#${heading.id}`;
      link.textContent = heading.textContent;
      item.append(link);
      tocList.append(item);
      links.set(heading.id, link);
    });

    if (window.matchMedia('(min-width: 64.01rem)').matches) toc.open = true;

    let scheduled = false;
    function updateCurrentHeading() {
      const offset = 120;
      let current = headings[0];
      headings.forEach(heading => {
        if (heading.getBoundingClientRect().top <= offset) current = heading;
      });
      links.forEach((link, id) => {
        if (id === current.id) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
      scheduled = false;
    }

    function scheduleUpdate() {
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(updateCurrentHeading);
    }

    document.addEventListener('scroll', scheduleUpdate, { passive: true });
    window.addEventListener('hashchange', scheduleUpdate);
    updateCurrentHeading();
  }
}
