/* The prompt and its instructions stay usable when clipboard or network access is unavailable. */
(() => {
  const ja = document.documentElement.lang === 'ja';
  // Modules loaded later carry the page's asset version, so a returning browser does not reuse an old copy.
  const version = document.currentScript ? new URL(document.currentScript.src).searchParams.get('v') || '' : '';
  const versioned = path => path + (version ? '?v=' + encodeURIComponent(version) : '');
  const prompt = document.querySelector('#agent-instruction');
  const copyButton = document.querySelector('[data-copy-instruction]');
  const feedback = document.querySelector('[data-copy-feedback]');
  copyButton.hidden = false;
  copyButton.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(prompt.textContent);
      feedback.textContent = ja ? '指示をコピーしました。' : 'Instruction copied.';
    } catch {
      prompt.focus();
      const range = document.createRange();
      range.selectNodeContents(prompt);
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      feedback.textContent = ja ? '指示を選択しました。端末のコピー操作を使ってください。' : 'Instruction selected. Use your device’s copy command.';
    }
  });

  const grid = document.querySelector('[data-status-url]');
  const cards = Array.from(grid.querySelectorAll('[data-work-project]'));
  const status = document.querySelector('#join-status');
  const refresh = document.querySelector('[data-refresh-status]');
  const fields = ['total', 'open', 'leased', 'accepted', 'review_pending', 'review_adopted', 'published'];
  const numbers = new Intl.NumberFormat(ja ? 'ja-JP' : 'en');
  const dates = new Intl.DateTimeFormat(ja ? 'ja-JP' : 'en', {dateStyle: 'medium', timeStyle: 'short'});
  let snapshotAt;
  refresh.hidden = false;

  function checkedCounts(data) {
    if (data.version !== grid.dataset.planVersion || !Number.isSafeInteger(data.updated_at) || data.updated_at <= 0 ||
        !Array.isArray(data.projects) || data.projects.length < cards.length || data.projects.length > 64) {
      // The register also keeps rows for retired tasks, so it can be longer than this page.
      throw new Error('Incomplete register');
    }
    const counts = new Map();
    for (const entry of data.projects) {
      if (!entry || counts.has(entry.id) || !fields.every(key => Number.isSafeInteger(entry[key]) && entry[key] >= 0)) {
        throw new Error('Invalid register entry');
      }
      counts.set(entry.id, entry);
    }
    if (!cards.every(card => counts.has(card.dataset.workProject))) {
      throw new Error('Unexpected project set');
    }
    return counts;
  }

  async function loadCounts() {
    refresh.disabled = true;
    status.textContent = ja ? '公開台帳を読み込んでいます。' : 'Reading the public register…';
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);
    try {
      const response = await fetch(grid.dataset.statusUrl, {signal: controller.signal, cache: 'no-store', credentials: 'omit'});
      if (!response.ok) throw new Error('Register unavailable');
      const data = await response.json();
      const counts = checkedCounts(data);
      const updatedAt = dates.format(new Date(data.updated_at * 1000));
      let available = 0;
      let total = 0;
      for (const card of cards) {
        const entry = counts.get(card.dataset.workProject);
        for (const field of card.querySelectorAll('[data-count]')) {
          field.textContent = numbers.format(entry[field.dataset.count]);
        }
        card.querySelector('[data-work-unknown]').hidden = true;
        card.querySelector('[data-work-counts]').hidden = false;
        available += entry.open;
        total += entry.total;
      }
      snapshotAt = updatedAt;
      status.textContent = ja
        ? '全' + numbers.format(total) + '件のうち受付可能 ' + numbers.format(available) + ' 件。台帳の更新日時 ' + snapshotAt
        : numbers.format(available) + ' of ' + numbers.format(total) + ' units available. Register updated ' + snapshotAt + '.';
    } catch {
      status.textContent = ja
        ? '公開台帳の最新件数を取得できませんでした。' + (snapshotAt ? '表示は ' + snapshotAt + ' の記録です。' : '')
        : 'Current counts are unavailable.' + (snapshotAt ? ' Showing the snapshot from ' + snapshotAt + '.' : '');
    } finally {
      clearTimeout(timeout);
      refresh.disabled = false;
    }
  }
  refresh.addEventListener('click', loadCounts);
  loadCounts();

  const board = document.querySelector('[data-challenge-board]');
  if (board) {
    import(versioned('./contribute-challenge.js')).then(module => module.startBoard(board, ja)).catch(() => {});
  }

  const editor = document.querySelector('[data-note-editor]');
  if (editor) {
    import(versioned('./contribute-note.js'))
      .then(module => module.startEditor(editor, ja))
      .catch(() => { document.querySelector('#note-fallback').hidden = false; });
  }
})();
