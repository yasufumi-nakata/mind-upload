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
  const finder = document.querySelector('[data-note-search]');
  if (finder) {
    const ja = document.documentElement.lang === 'ja';
    const query = finder.querySelector('input');
    const task = finder.querySelector('select');
    const status = finder.querySelector('[role=status]');
    const results = finder.querySelector('ul');
    const normalize = s => s.normalize('NFKC').toLowerCase().trim()
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC');
    const notes = Array.from(document.querySelectorAll('.ex-notes article'), item => {
      const link = item.querySelector('h3 a');
      const text = normalize([link.textContent, item.querySelector('p').textContent,
        item.dataset.sources, item.dataset.tasks, link.getAttribute('href')].join(' '));
      return {
        title: link.textContent, href: link.getAttribute('href'),
        tasks: item.dataset.tasks.split(' '), text,
        terms: text.split(/[^a-z0-9]+/)
      };
    });
    // Match Latin word starts so that a search for Ding skips "recording".
    const matches = (note, word) => {
      const r = word.match(/^r-?(\d{1,2})$/);
      if (r) return note.tasks.includes('R' + r[1].padStart(2, '0'));
      if (/^[a-z]+$/.test(word)) return note.terms.some(t => t.startsWith(word));
      return note.text.includes(word);
    };
    const update = () => {
      const words = normalize(query.value).replace(/(?:https?:\/\/(?:dx\.)?doi\.org\/|doi:\s*)/g, '')
        .split(/[\s,、]+/).filter(Boolean);
      const idle = words.length === 0 && task.value === '';
      const found = notes.filter(note => (!task.value || note.tasks.includes(task.value)) &&
        words.every(word => matches(note, word)));
      results.replaceChildren();
      results.hidden = idle || !found.length;
      if (idle) {
        status.textContent = ja ? '全' + notes.length + '本を下のテーマ別一覧で読めます。' :
          'All ' + notes.length + ' notes are listed by topic below.';
        return;
      }
      status.textContent = found.length ? (ja ? found.length + '本が該当します。' :
        found.length + (found.length === 1 ? ' match.' : ' matches.')) :
        (ja ? '0件です。研究課題を「すべての課題」に戻すか、検索語を減らしてください。' :
         'No matches. Try all tasks or fewer words.');
      const links = document.createDocumentFragment();
      for (const note of found) {
        const li = document.createElement('li');
        const a = document.createElement('a');
        a.href = note.href;
        a.textContent = note.title;
        li.append(a);
        links.append(li);
      }
      results.append(links);
    };
    query.addEventListener('input', update);
    task.addEventListener('change', update);
    finder.querySelector('button').addEventListener('click', () => {
      query.value = '';
      task.value = '';
      update();
      query.focus();
    });
    finder.hidden = false;
    update();
    window.addEventListener('pageshow', update);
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
