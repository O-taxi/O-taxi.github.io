const DEFAULT_PAGE_SIZE = 12;

function normalizeText(value) {
  return value.normalize('NFKC').toLocaleLowerCase('ja');
}

function entryTags(entry) {
  try {
    const tags = JSON.parse(entry.dataset.tags || '[]');
    return Array.isArray(tags) ? tags : [];
  } catch {
    return [];
  }
}

function pageSequence(current, total) {
  if (total <= 7) return Array.from({ length: total }, (_, index) => index + 1);

  const pages = [...new Set([1, total, current - 1, current, current + 1])]
    .filter(page => page >= 1 && page <= total)
    .sort((a, b) => a - b);
  const sequence = [];
  pages.forEach((page, index) => {
    if (index && page - pages[index - 1] > 1) sequence.push(null);
    sequence.push(page);
  });
  return sequence;
}

function buildIndexBrowserUi(browser) {
  const list = browser.querySelector('[data-index-list]');
  if (!list || browser.querySelector('[data-index-controls]')) return;

  const contentName = browser.dataset.indexContentName || 'コンテンツ';
  const template = document.createElement('template');
  template.innerHTML = `
    <form class="index-controls" data-index-controls hidden>
      <div class="index-filters">
        <label class="index-filter index-filter--search">
          <span>文字検索</span>
          <input type="search" name="q" placeholder="タイトル・概要から検索" autocomplete="off" data-index-query>
        </label>
        <label class="index-filter">
          <span>開始日</span>
          <input type="date" name="from" data-index-date-from>
        </label>
        <label class="index-filter">
          <span>終了日</span>
          <input type="date" name="to" data-index-date-to>
        </label>
        <label class="index-filter" data-index-series-filter hidden>
          <span>シリーズ</span>
          <select name="series" data-index-series>
            <option value="">すべてのシリーズ</option>
          </select>
        </label>
        <button class="index-reset" type="reset">条件をクリア</button>
      </div>
      <fieldset class="index-tag-filter" data-index-tag-filter hidden>
        <legend>タグ</legend>
        <div class="index-tag-buttons" data-index-tags></div>
      </fieldset>
      <p class="index-status" tabindex="-1" data-index-status aria-live="polite"></p>
    </form>
  `;
  browser.insertBefore(template.content, list);

  const empty = document.createElement('p');
  empty.className = 'index-empty';
  empty.dataset.indexEmpty = '';
  empty.textContent = `条件に一致する${contentName}がありません。`;
  empty.hidden = true;

  const pagination = document.createElement('nav');
  pagination.className = 'index-pagination';
  pagination.dataset.indexPagination = '';
  pagination.setAttribute('aria-label', `${contentName}一覧のページ送り`);
  pagination.hidden = true;

  const previous = document.createElement('button');
  previous.type = 'button';
  previous.dataset.indexPrevious = '';
  previous.textContent = '← 前へ';
  const pages = document.createElement('div');
  pages.className = 'index-pagination__pages';
  pages.dataset.indexPages = '';
  const next = document.createElement('button');
  next.type = 'button';
  next.dataset.indexNext = '';
  next.textContent = '次へ →';
  if (list.id) {
    previous.setAttribute('aria-controls', list.id);
    next.setAttribute('aria-controls', list.id);
  }
  pagination.append(previous, pages, next);
  browser.append(empty, pagination);
}

function initIndexBrowser(browser) {
  buildIndexBrowserUi(browser);
  const controls = browser.querySelector('[data-index-controls]');
  const list = browser.querySelector('[data-index-list]');
  const status = browser.querySelector('[data-index-status]');
  const empty = browser.querySelector('[data-index-empty]');
  const pagination = browser.querySelector('[data-index-pagination]');
  const previous = browser.querySelector('[data-index-previous]');
  const next = browser.querySelector('[data-index-next]');
  const pages = browser.querySelector('[data-index-pages]');
  const query = browser.querySelector('[data-index-query]');
  const dateFrom = browser.querySelector('[data-index-date-from]');
  const dateTo = browser.querySelector('[data-index-date-to]');
  const seriesFilter = browser.querySelector('[data-index-series-filter]');
  const seriesSelect = browser.querySelector('[data-index-series]');
  const tagFilter = browser.querySelector('[data-index-tag-filter]');
  const tagButtons = browser.querySelector('[data-index-tags]');
  const entries = list ? [...list.querySelectorAll('[data-index-entry]')] : [];

  if (!controls || !list || !status || !empty || !pagination || !previous ||
      !next || !pages || !query || !dateFrom || !dateTo) return;

  const configuredSize = Number.parseInt(list.dataset.pageSize, 10);
  const pageSize = configuredSize > 0 ? configuredSize : DEFAULT_PAGE_SIZE;
  const url = new URL(window.location.href);
  const initialPage = Number.parseInt(url.searchParams.get('page'), 10);
  const selectedTags = new Set(url.searchParams.getAll('tag'));
  let currentPage = initialPage > 0 ? initialPage : 1;

  query.value = url.searchParams.get('q') || '';
  dateFrom.value = url.searchParams.get('from') || '';
  dateTo.value = url.searchParams.get('to') || '';

  if (seriesFilter && seriesSelect) {
    const seriesNames = [...new Set(entries.map(entry => entry.dataset.series).filter(Boolean))]
      .sort((a, b) => a.localeCompare(b, 'ja'));
    seriesNames.forEach(name => {
      const option = document.createElement('option');
      option.value = name;
      option.textContent = name;
      seriesSelect.append(option);
    });
    seriesSelect.value = url.searchParams.get('series') || '';
    seriesFilter.hidden = seriesNames.length === 0;
  }

  if (tagFilter && tagButtons) {
    const tags = [...new Set(entries.flatMap(entryTags))].sort((a, b) => a.localeCompare(b, 'ja'));
    tags.forEach(tag => {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = `#${tag}`;
      button.dataset.indexTag = tag;
      button.setAttribute('aria-pressed', String(selectedTags.has(tag)));
      tagButtons.append(button);
    });
    tagFilter.hidden = tags.length === 0;
  }

  function updateUrl() {
    const parameters = url.searchParams;
    const values = {
      q: query.value.trim(),
      from: dateFrom.value,
      to: dateTo.value,
      series: seriesSelect?.value || '',
      page: currentPage > 1 ? String(currentPage) : '',
    };
    Object.entries(values).forEach(([name, value]) => {
      if (value) parameters.set(name, value);
      else parameters.delete(name);
    });
    parameters.delete('tag');
    [...selectedTags].sort((a, b) => a.localeCompare(b, 'ja'))
      .forEach(tag => parameters.append('tag', tag));
    const search = parameters.toString();
    history.replaceState(null, '', `${url.pathname}${search ? `?${search}` : ''}${url.hash}`);
  }

  function renderPageButtons(totalPages) {
    pages.replaceChildren();
    pageSequence(currentPage, totalPages).forEach(page => {
      if (page === null) {
        const separator = document.createElement('span');
        separator.textContent = '…';
        separator.setAttribute('aria-hidden', 'true');
        pages.append(separator);
        return;
      }
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = String(page);
      button.dataset.indexPage = String(page);
      button.setAttribute('aria-label', `${page}ページ目へ移動`);
      if (list.id) button.setAttribute('aria-controls', list.id);
      if (page === currentPage) button.setAttribute('aria-current', 'page');
      pages.append(button);
    });
  }

  function render(resetPage = false, focusStatus = false) {
    if (resetPage) currentPage = 1;
    const searchText = normalizeText(query.value.trim());
    const from = dateFrom.value;
    const to = dateTo.value;
    const selectedSeries = seriesSelect?.value || '';
    const invalidDateRange = from && to && from > to;
    const matching = invalidDateRange ? [] : entries.filter(entry => {
      const tags = entryTags(entry);
      const series = entry.dataset.series || '';
      const entryText = normalizeText(
        `${entry.dataset.title || ''} ${entry.dataset.summary || ''} ${series} ${tags.join(' ')}`
      );
      const entryDate = entry.dataset.date || '';
      if (searchText && !entryText.includes(searchText)) return false;
      if (from && (!entryDate || entryDate < from)) return false;
      if (to && (!entryDate || entryDate > to)) return false;
      if (selectedSeries && series !== selectedSeries) return false;
      if ([...selectedTags].some(tag => !tags.includes(tag))) return false;
      return true;
    });

    const totalPages = Math.max(1, Math.ceil(matching.length / pageSize));
    currentPage = Math.min(Math.max(currentPage, 1), totalPages);
    const pageStart = (currentPage - 1) * pageSize;
    const visible = new Set(matching.slice(pageStart, pageStart + pageSize));
    entries.forEach(entry => { entry.hidden = !visible.has(entry); });

    empty.hidden = matching.length !== 0;
    pagination.hidden = totalPages <= 1;
    previous.disabled = currentPage === 1;
    next.disabled = currentPage === totalPages;
    renderPageButtons(totalPages);

    if (invalidDateRange) {
      status.textContent = '開始日は終了日以前の日付を指定してください。';
    } else if (matching.length) {
      const first = pageStart + 1;
      const last = Math.min(pageStart + pageSize, matching.length);
      status.textContent = `${matching.length}件中 ${first}〜${last}件を表示`;
    } else {
      status.textContent = '該当するコンテンツはありません。';
    }
    updateUrl();
    if (focusStatus) status.focus();
  }

  controls.hidden = false;
  query.addEventListener('input', () => render(true));
  dateFrom.addEventListener('input', () => render(true));
  dateTo.addEventListener('input', () => render(true));
  seriesSelect?.addEventListener('change', () => render(true));
  controls.addEventListener('submit', event => event.preventDefault());
  controls.addEventListener('reset', () => setTimeout(() => {
    selectedTags.clear();
    tagButtons?.querySelectorAll('[data-index-tag]').forEach(button => {
      button.setAttribute('aria-pressed', 'false');
    });
    render(true);
  }, 0));
  previous.addEventListener('click', () => {
    currentPage -= 1;
    render(false, true);
  });
  next.addEventListener('click', () => {
    currentPage += 1;
    render(false, true);
  });
  pages.addEventListener('click', event => {
    const button = event.target.closest('[data-index-page]');
    if (!button) return;
    currentPage = Number.parseInt(button.dataset.indexPage, 10);
    render(false, true);
  });
  tagButtons?.addEventListener('click', event => {
    const button = event.target.closest('[data-index-tag]');
    if (!button) return;
    const tag = button.dataset.indexTag;
    if (selectedTags.has(tag)) selectedTags.delete(tag);
    else selectedTags.add(tag);
    button.setAttribute('aria-pressed', String(selectedTags.has(tag)));
    render(true);
  });
  window.addEventListener('popstate', () => window.location.reload());
  render();
}

export function initIndexBrowsers(root = document) {
  root.querySelectorAll('[data-index-browser]').forEach(initIndexBrowser);
}
