import { initIndexBrowsers } from './index-list.js';

initIndexBrowsers();

document.querySelectorAll('[data-site-footer]').forEach(footer => {
  const container = document.createElement('div');
  container.className = 'container';
  const small = document.createElement('small');
  const link = document.createElement('a');
  link.href = 'https://twitter.com/psych_fl_wer2';
  link.textContent = 'Twitter: @psych_fl_wer2';
  small.append(link);
  container.append(small);
  footer.replaceChildren(container);
});
