// Enhance local tables only. Every result is also available in the static document.
(() => {
  'use strict';
  const widgets = document.querySelectorAll('[data-comparison]');
  for (const widget of widgets) {
    const select = widget.querySelector('select');
    const outputs = widget.querySelectorAll('dd');
    const update = () => {
      const cells = JSON.parse(select.selectedOptions[0].dataset.values);
      outputs.forEach((out, i) => { out.textContent = cells[i]; });
    };
    select.addEventListener('change', update);
    update();
    widget.hidden = false;
  }
  // Mark only tables that actually scroll. Keep the caption in the viewport.
  if ('ResizeObserver' in window) {
    const observer = new ResizeObserver(entries => {
      for (const { target } of entries) {
        const wide = target.scrollWidth > target.clientWidth + 1;
        target.classList.toggle('ex-wide', wide);
        target.tabIndex = wide ? 0 : -1;
      }
    });
    document.querySelectorAll('.ex-table').forEach(el => observer.observe(el));
  }
  // Preserve the reader's choice when returning from print preview.
  const closed = new Set();
  window.addEventListener('beforeprint', () => {
    for (const box of document.querySelectorAll('details.ex-more:not([open])')) {
      closed.add(box);
      box.open = true;
    }
  });
  window.addEventListener('afterprint', () => {
    closed.forEach(box => { box.open = false; });
    closed.clear();
  });
})();
