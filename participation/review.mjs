// The worker serves these interfaces at its own origin so device credentials stay on that origin.
const css = `
:root{color-scheme:dark;--bg:#0a0d14;--panel:#121829;--line:#374258;--ink:#e9edf7;--muted:#b3bfd2;--brand:#65daca;--action:#8eb0ff;font-family:Inter,"Noto Sans JP","Segoe UI",Meiryo,sans-serif}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);line-height:1.66}main,header{max-width:57rem;margin:auto;padding:1.2rem clamp(1rem,4vw,2rem)}header{border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between;gap:1rem}header a:first-child{font-weight:750;color:var(--ink)}a{color:var(--brand);text-decoration-thickness:.08em;text-underline-offset:.18em;overflow-wrap:anywhere}a:focus-visible,button:focus-visible,input:focus-visible,textarea:focus-visible,summary:focus-visible{outline:3px solid var(--action);outline-offset:3px}h1,h2,h3,p{margin:0 0 .75rem}h1{font-size:clamp(1.8rem,5vw,2.8rem);line-height:1.27;margin-top:.6rem}h2{font-size:1.33rem}h3{font-size:1.12rem}p,li,pre{overflow-wrap:anywhere}.intro{color:var(--muted);max-width:48rem}section{margin-top:1.7rem}.actions{display:flex;gap:.6rem;align-items:center;flex-wrap:wrap;margin:.75rem 0}button{font:inherit;font-weight:650;line-height:1.35;border-radius:.5rem;border:1px solid var(--line);padding:.65rem .95rem;min-height:44px;background:#1d283d;color:var(--ink);cursor:pointer}button.primary{background:var(--brand);color:#0a2323;border-color:var(--brand)}button:disabled{opacity:.55;cursor:default}article{padding:clamp(1rem,3vw,1.6rem);border-radius:.7rem;background:var(--panel);border:1px solid var(--line);margin:1rem 0}article h3{color:var(--ink)}label{font-weight:680;display:block;margin-top:.8rem}textarea{font:inherit;display:block;background:#0d1220;border:1px solid #64748a;color:var(--ink);border-radius:.4rem;padding:.55rem .7rem;width:100%;min-height:5.25rem;resize:vertical}pre{white-space:pre-wrap;word-break:break-word;line-height:1.45;background:#0b111d;border:1px solid var(--line);border-radius:.4rem;padding:.7rem;max-height:18rem;overflow:auto;font-size:.9rem}details{margin:.6rem 0}summary{cursor:pointer;color:var(--brand)}.hint{font-size:.92rem;color:var(--muted)}.status{font-weight:640}.status:empty{margin:0}.error{color:#ffafbd}.receipt{font-family:ui-monospace,monospace;word-break:break-all}ol{padding-left:1.6rem}li{padding:.25rem 0}[hidden]{display:none!important}@media(max-width:38rem){article{border-radius:.45rem}header{flex-wrap:wrap}main{padding-top:.75rem}.actions button{max-width:100%}}`;

// This is deliberately a literal script. Its DOM references and nonce survive JS bundling.
const client = String.raw`
(function () {
  "use strict";
  const admin = document.body.dataset.page === "review";
  const en = new URLSearchParams(location.search).get("lang") === "en" || document.documentElement.lang === "en";
  const lang = en ? "en" : "ja";
  const t = (ja, english) => en ? english : ja;
  const $ = id => document.getElementById(id);
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  const button = (name, fn, primary) => {
    const b = el("button", name, primary ? "primary" : "");
    b.type = "button";
    b.addEventListener("click", fn);
    return b;
  };
  function status(node, message, error = false) {
    node.textContent = message;
    node.classList.toggle("error", error);
  }
  function live() {
    const node = el("p", "", "status");
    node.setAttribute("role", "status");
    node.setAttribute("aria-live", "polite");
    return node;
  }
  function actions(...children) {
    const wrap = el("div", undefined, "actions");
    wrap.append(...children);
    return wrap;
  }
  function safeSource(card) {
    try {
      const u = new URL(card.source);
      return u.origin === "https://mind-upload.com" && !u.username && !u.password &&
          /^\/(?:ja\/)?projects\/[a-z0-9-]+\/$/.test(u.pathname) && !u.search &&
          u.hash === "#" + card.locator && /^[A-Za-z0-9_-]{1,100}$/.test(card.locator) ? u.href : null;
    } catch { return null; }
  }
  function evidence(card) {
    const url = safeSource(card);
    const p = el("p", t("出典　", "Source  "));
    if (url) {
      const a = el("a", url);
      a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer";
      p.append(a);
    } else p.append(document.createTextNode(t("出典を確認できません。", "Source unavailable.")));
    return p;
  }
  function resultBlock(seed, result) {
    const details = el("details");
    details.open = true;
    details.append(el("summary", t("合成計算の結果 · seed ", "Synthetic result · seed ") + String(seed)));
    details.append(el("pre", JSON.stringify(result, null, 2)));
    return details;
  }
  function stateName(state) {
    const states = {pending: t("編集待ち", "Pending review"), adopted: t("採用・公開待ち", "Adopted, awaiting publication"),
      published: t("公開済み", "Published"), declined: t("見送り", "Declined")};
    return Object.hasOwn(states, state) ? states[state] : t("状態未確認", "Status unknown");
  }
  const keyName = "mindupload.editorial.device.v1";
  let token = null, mode = null, cards = [];
  let loading = false, generation = 0, fieldID = 0;
  const projectCard = id => cards.find(p => p.id === id);
  const titleFor = c => c["name_" + lang] || c.id;
  const globalStatus = $("status"), workspace = $("workspace"), history = $("history"), controls = $("controls");
  function requestError(code) {
    const e = new Error(code); e.code = code; return e;
  }
  async function api(path, payload, auth = false) {
    const headers = {Accept: "application/json"};
    if (auth) { if (!token) throw requestError("token"); headers.Authorization = "Bearer " + token; }
    if (payload !== undefined) headers["Content-Type"] = "application/json";
    const abort = new AbortController();
    const timeout = setTimeout(() => abort.abort(), 15000);
    try {
      const r = await fetch(path, {method: payload === undefined ? "GET" : "POST", headers,
        body: payload === undefined ? undefined : JSON.stringify(payload), cache: "no-store",
        credentials: "same-origin", redirect: "error", signal: abort.signal});
      const data = await r.json();
      if (!r.ok) throw requestError(typeof data.error === "string" ? data.error : "http");
      return data;
    } catch (e) { if (e.code && typeof e.code === "string") throw e; throw requestError("network"); }
    finally { clearTimeout(timeout); }
  }
  function failure(e) {
    const messages = {
      storage: t("端末識別子を保存できません。このサイトのブラウザー保存を許可してから再試行してください。",
                 "This browser could not save its device identifier. Enable site storage and try again."),
      revoked_device: t("この端末の登録は解除されています。", "This device registration has been revoked."),
      unknown_or_revoked_device: t("この端末の有効な登録を確認できません。", "No active registration was found for this device."),
      case_fully_reviewed: t("この結果の編集枠は埋まりました。次の課題を取得できます。", "All review places on this result are filled. You can request another case."),
      different_note_already_received: t("この端末は同じ課題をすでに提出しています。受付履歴を確認してください。", "This device already submitted this case. Check your receipts."),
      short_original_text_required: t("各欄に10〜600字の独自の文章を入力し、URLや認証情報を除いてください。",
                                      "Enter 10–600 characters of original text per field and omit URLs and credentials."),
      registration_limit: t("本日の新規登録数が上限に達しました。時間をおいて再試行してください。", "The registration limit was reached. Try again later."),
      review_state_changed: t("別の操作で状態が変わりました。編集待ち一覧を更新してください。", "The decision state changed. Refresh the editorial queue."),
      editor_only: t("編集者の認証が必要です。", "Editor authentication is required."),
      reading_not_enabled: t("現在の端末状態では課題を取得できません。端末状態を確認してください。", "The device cannot request cases in its current state. Check its status."),
    };
    return Object.hasOwn(messages, e.code) ? messages[e.code] :
      t("通信結果を確認できません。接続を確認して再試行してください。", "The request could not be confirmed. Check the connection and try again.");
  }
  async function getCatalog() {
    const catalog = await api("/v1/catalog");
    if (!Array.isArray(catalog.projects) || !catalog.projects.length || typeof catalog.version !== "string") throw requestError("catalog");
    cards = catalog.projects;
    return catalog;
  }
  function savedToken() {
    try {
      const saved = localStorage.getItem(keyName);
      return saved && /^[A-Za-z0-9_-]{43}$/.test(saved) ? saved : null;
    } catch { throw requestError("storage"); }
  }
  function activateToken() {
    token = savedToken();
    if (token) return;
    const raw = crypto.getRandomValues(new Uint8Array(32));
    const value = btoa(String.fromCharCode(...raw)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    try { localStorage.setItem(keyName, value); } catch { throw requestError("storage"); }
    token = value;
  }
  function showReceiptList(mine) {
    history.replaceChildren(el("h2", t("この端末の受付履歴", "This device’s receipts")));
    const rows = Array.isArray(mine.editorial) ? mine.editorial : [];
    if (!rows.length) { history.append(el("p", t("提出した編集案はまだありません。", "No editorial contributions have been submitted."))); return; }
    const list = el("ol");
    for (const row of rows) {
      const c = projectCard(row.project);
      const item = el("li", (c ? titleFor(c) : row.project) + " · " + stateName(row.review) + " · ");
      item.append(el("span", row.receipt, "receipt")); list.append(item);
    }
    history.append(list);
  }
  async function readMine() {
    const requestedToken = token, requestedGeneration = generation;
    const mine = await api("/v1/mine", undefined, true);
    if (token !== requestedToken || generation !== requestedGeneration) throw requestError("changed_device");
    mode = mine.mode;
    showReceiptList(mine);
    return mine;
  }
  async function refreshMine() {
    try { await readMine(); setControls(); status(globalStatus, t("受付履歴を更新しました。", "Receipts updated.")); }
    catch (e) { status(globalStatus, failure(e), true); }
  }
  function noteField(form, label) {
    const id = "field-" + (++fieldID);
    const text = el("textarea");
    text.id = id; text.required = true; text.rows = 3;
    const caption = el("label", label); caption.htmlFor = id;
    form.append(caption, text);
    return text;
  }
  function validInput(input) {
    const text = input.value.trim();
    const count = Array.from(text).length;
    const bad = count < 10 || count > 600 || /[\u0000-\u0008\u000b-\u001f]|https?:\/\/|-----BEGIN|(?:sk-|gh[pousr]_|github_pat_)[A-Za-z0-9_-]{12,}/i.test(text);
    input.setCustomValidity(bad ? failure({code:"short_original_text_required"}) : "");
    return !bad;
  }
  function receiptLine(target, receipt, review) {
    target.replaceChildren(document.createTextNode(t("受付番号　", "Receipt  ")), el("span", receipt, "receipt"),
      document.createTextNode(" · " + stateName(review)));
    target.classList.remove("error");
  }
  async function loadCase(card, article, turn) {
    article.replaceChildren(el("h3", titleFor(card)));
    const info = live();
    article.append(info);
    status(info, t("課題を取得しています。", "Loading a case…"));
    const retry = () => { if (mode === "active" && turn === generation) loadCase(card, article, turn); };
    try {
      const work = await api("/v1/reading", {project: card.id}, true);
      if (turn !== generation || mode !== "active") return;
      if (work.state === "no_work") {
        status(info, t("現在、編集できる計算結果はありません。", "There are currently no results available for review."));
        article.append(button(t("もう一度確認", "Check again"), retry));
        return;
      }
      if (work.state !== "accepted" || work.project !== card.id || !work.receipt || !safeSource(card)) throw requestError("case");
      status(info, "");
      article.append(el("p", card["work_" + lang]), resultBlock(work.seed, work.result), evidence(card),
        el("p", card["prompt_" + lang]), el("p", card["acceptance_" + lang], "hint"));
      const form = el("form");
      form.append(el("p", t("各欄10〜600字。ご自身の観察と検証方法を書いてください。", "Write 10–600 characters of your own observations and checks in each field."), "hint"));
      const observation = noteField(form, t("結果から読み取れること", "Observation"));
      const next = noteField(form, t("次に確認すること", "Next check"));
      const send = el("button", t("編集案を提出", "Submit for review"), "primary"); send.type = "submit";
      form.append(actions(send)); const noteStatus = live();
      article.append(form, noteStatus);
      for (const input of [observation, next]) input.addEventListener("input", () => input.setCustomValidity(""));
      let busy = false;
      form.addEventListener("submit", async event => {
        event.preventDefault();
        if (busy || mode !== "active" || turn !== generation) return;
        if (!validInput(observation) || !validInput(next)) { form.reportValidity(); return; }
        busy = true; send.disabled = observation.disabled = next.disabled = true;
        status(noteStatus, t("送信しています。", "Submitting…"));
        let saved, problem;
        try {
          saved = await api("/v1/note", {receipt: work.receipt, locator: card.locator,
            observation: observation.value.trim(), next_check: next.value.trim()}, true);
        } catch (e) { problem = e; }
        try {
          const mine = await readMine();
          if (!saved) saved = mine.editorial.find(row => row.work_receipt === work.receipt);
        } catch { /* A successful submission already carries its own receipt. */ }
        if (turn !== generation) return;
        if (saved && saved.receipt) {
          receiptLine(noteStatus, saved.receipt, saved.review);
          if (problem) {
            noteStatus.prepend(document.createTextNode(t("この課題の既存の提出を履歴で確認しました。 ",
              "A submission for this case was found in your receipt history. ")));
            observation.disabled = next.disabled = false;
            observation.readOnly = next.readOnly = true;
          } else form.hidden = true;
          article.append(button(t("次の課題を確認", "Check for another case"), retry));
          return;
        }
        status(noteStatus, failure(problem || {}) + " " + t("入力内容を残しました。再送の前に受付履歴を更新してください。",
          "Your draft is still on this page. Refresh your receipts before resubmitting."), true);
        const closed = problem && ["case_fully_reviewed", "different_note_already_received"].includes(problem.code);
        busy = !!closed; send.disabled = !!closed; observation.disabled = next.disabled = false;
        if (closed) article.append(button(t("次の課題を確認", "Check for another case"), retry));
      });
    } catch (e) {
      if (turn !== generation) return;
      status(info, failure(e), true);
      article.append(button(t("再取得", "Retry this case"), retry));
    }
  }
  async function showCases() {
    const turn = ++generation;
    workspace.replaceChildren(el("h2", t("プロジェクト別の編集課題", "Editorial cases by project")));
    const tasks = cards.map(card => {
      const article = el("article"); workspace.append(article);
      return loadCase(card, article, turn);
    });
    await Promise.all(tasks);
  }
  async function changeMode(action) {
    if (loading) return;
    if (action === "revoke" && !window.confirm(t("この端末の登録を解除しますか。解除するとこの端末で受付履歴を確認できなくなります。必要な受付番号は先に控えてください。",
        "Revoke this device? It will lose access to its receipt history. Save any receipts you need first."))) return;
    loading = true; setControls();
    try {
      const result = await api("/v1/" + action, {}, true);
      mode = result.mode; ++generation; workspace.replaceChildren();
      if (mode === "revoked") {
        token = null; history.replaceChildren();
        try { localStorage.removeItem(keyName); } catch { /* The service already revoked it. */ }
        status(globalStatus, t("この端末の登録を解除しました。", "Device registration revoked."));
      } else if (mode === "active") {
        status(globalStatus, t("参加を再開しました。", "Participation resumed.")); await showCases();
      } else status(globalStatus, t("この端末の参加を停止しました。受付履歴はここで確認できます。", "Participation is stopped. You can still view your receipts here."));
    } catch (e) { status(globalStatus, failure(e), true); }
    finally { loading = false; setControls(); }
  }
  function setControls() {
    const known = token && mode && mode !== "revoked";
    controls.replaceChildren();
    if (!known) controls.append(button(t("この端末で8件の編集に参加", "Join the eight projects on this device"), begin, true));
    else {
      if (mode === "active") controls.append(button(t("参加を停止", "Stop participation"), () => changeMode("stop")));
      else controls.append(button(t("参加を再開", "Resume participation"), () => changeMode("resume"), true));
      controls.append(button(t("受付履歴を更新", "Refresh receipts"), refreshMine),
        button(t("端末登録を解除", "Revoke this device"), () => changeMode("revoke")));
    }
    if (loading) for (const b of controls.querySelectorAll("button")) b.disabled = true;
  }
  async function begin() {
    if (loading) return;
    loading = true; setControls();
    try {
      activateToken();
      const catalog = await getCatalog();
      await api("/v1/device", {version: catalog.version, projects: cards.map(c => c.id)}, true);
      await readMine();
      if (mode === "active") {
        status(globalStatus, t("各プロジェクトの計算結果を確認できます。", "The project results are ready to inspect."));
        await showCases();
      } else status(globalStatus, t("この端末の参加は停止中です。", "This device’s participation is stopped."));
    } catch (e) {
      if (e.code === "revoked_device") { try { localStorage.removeItem(keyName); } catch {} token = null; mode = null; }
      status(globalStatus, failure(e), true);
    } finally { loading = false; setControls(); }
  }
  function decisionCard(entry, queueStatus) {
    const card = projectCard(entry.project);
    const article = el("article");
    article.append(el("h3", (card ? titleFor(card) : entry.project) + " · " + stateName(entry.state)));
    if (card) article.append(evidence(card), el("p", card["prompt_" + lang]));
    let result = entry.result;
    if (typeof result === "string") { try { result = JSON.parse(result); } catch {} }
    article.append(resultBlock(entry.seed, result), el("p", t("出典箇所　", "Locator  ") + entry.locator, "hint"),
      el("h3", t("投稿者の観察", "Contributor observation")), el("p", entry.observation),
      el("h3", t("次の検証", "Next check")), el("p", entry.next_check),
      el("p", t("受付番号　", "Receipt  ") + entry.receipt, "receipt"));
    const feedback = live(), row = actions();
    let sending = false;
    async function decide(decision) {
      if (sending) return;
      if (decision === "published" && !window.confirm(t("採用済みのこの短文を公開しますか。", "Publish this adopted contribution?"))) return;
      sending = true;
      for (const b of row.querySelectorAll("button")) b.disabled = true;
      try {
        const r = await api("/v1/editor/decide", {receipt: entry.receipt, decision});
        status(queueStatus, t("受付番号　", "Receipt  ") + r.receipt + " · " + stateName(r.review));
        if (r.review === "adopted") article.replaceWith(decisionCard({...entry, state: "adopted"}, queueStatus));
        else { article.remove(); if (!workspace.querySelector("article")) workspace.append(el("p", t("編集待ちはありません。", "The queue is empty."))); }
      } catch (e) {
        status(feedback, failure(e) + " " + t("再操作の前に一覧を更新してください。", "Refresh the queue before deciding again."), true);
      }
    }
    if (entry.state === "pending") row.append(button(t("採用する", "Adopt"), () => decide("adopted"), true),
      button(t("見送る", "Decline"), () => decide("declined")));
    if (entry.state === "adopted") row.append(button(t("公開する", "Publish"), () => decide("published"), true));
    article.append(row, feedback); return article;
  }
  async function refreshQueue() {
    if (loading) return; loading = true;
    const refresh = controls.querySelector("button"); if (refresh) refresh.disabled = true;
    try {
      const [, queue] = await Promise.all([getCatalog(), api("/v1/editor/queue")]);
      if (!Array.isArray(queue)) throw requestError("queue");
      workspace.replaceChildren(el("h2", t("編集待ち一覧", "Editorial queue")));
      if (!queue.length) workspace.append(el("p", t("編集待ちはありません。", "The queue is empty.")));
      else for (const entry of queue) workspace.append(decisionCard(entry, globalStatus));
      status(globalStatus, t("一覧を更新しました。", "Queue refreshed."));
    } catch (e) { status(globalStatus, failure(e), true); }
    finally { loading = false; if (refresh) refresh.disabled = false; }
  }
  async function init() {
    $("requires-js").hidden = true;
    document.documentElement.lang = lang;
    const title = admin ? t("編集案を確認する", "Review contributions") : t("研究結果の編集に参加する", "Contribute a research note");
    document.title = title + " | Mind Uploading"; $("title").textContent = title;
    $("intro").textContent = admin ?
      t("公開計算と投稿者の説明を照合してください。採用した案はもう一度確認してから公開できます。",
        "Compare each submission with its public calculation. Adopt a contribution, then review it again before publication.") :
      t("8つのプロジェクトで、合成計算の結果と出典を読み、ご自身の観察と次の検証を提案できます。提出した短文は編集者が確認し、採用したものを公開します。",
        "Read a synthetic result and its source from any of eight projects. Submit your observation and a next check. An editor reviews each note before selecting it for publication.");
    const language = $("language"); language.textContent = en ? "日本語" : "English";
    language.href = (admin ? "/review" : "/participate") + (en ? "?lang=ja" : "?lang=en");
    $("home").href = en ? "https://mind-upload.com/contribute/" : "https://mind-upload.com/ja/contribute/";
    if (admin) {
      controls.append(button(t("一覧を更新", "Refresh queue"), refreshQueue));
      await refreshQueue(); return;
    }
    $("privacy").textContent = t("参加すると、このブラウザーに匿名の端末識別子を保存します。提出後の受付番号と編集状況を同じ端末で確認できます。",
      "Joining stores an anonymous device identifier in this browser so you can check receipts and editorial decisions here.");
    setControls();
    try {
      token = savedToken();
      if (!token) return;
      loading = true; setControls();
      await getCatalog(); await readMine();
      if (mode === "active") await showCases();
      else status(globalStatus, t("この端末の参加は停止中です。", "Participation on this device is stopped."));
    } catch (e) { status(globalStatus, failure(e), true); }
    finally { loading = false; setControls(); }
  }
  init().catch(e => status(globalStatus, failure(e), true));
})();
`;

function page(kind, language) {
  const en = language === "en";
  const admin = kind === "review";
  const title = admin ? (en ? "Review contributions" : "編集案を確認する") :
    (en ? "Contribute a research note" : "研究結果の編集に参加する");
  const noJs = en ? "Enable JavaScript to join and submit research notes." :
    "参加と編集案の送信にはブラウザーのJavaScriptを有効にしてください。";
  const nonce = crypto.randomUUID().replaceAll("-", "");
  const home = "https://mind-upload.com/" + (en ? "" : "ja/") + "contribute/";
  const other = (admin ? "/review" : "/participate") + "?lang=" + (en ? "ja" : "en");
  const html = [
    '<!doctype html><html lang="' + (en ? "en" : "ja") + '"><head><meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">',
    '<title>' + title + ' | Mind Uploading</title><style nonce="' + nonce + '">' + css + '</style></head>',
    '<body data-page="' + kind + '"><header><a id="home" href="' + home + '">Mind Uploading</a>',
    '<a id="language" href="' + other + '">' + (en ? "日本語" : "English") + '</a></header><main>',
    '<h1 id="title">' + title + '</h1><p class="intro" id="intro"></p><p class="hint" id="privacy"></p>',
    '<p id="requires-js">' + noJs + '</p><div class="actions" id="controls"></div>',
    '<p role="status" aria-live="polite" class="status" id="status"></p><section id="workspace"></section>',
    '<section id="history"></section></main><script nonce="' + nonce + '">' + client + '</script></body></html>',
  ].join("");
  return new Response(html, {headers: {
    "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff", "Content-Security-Policy": "default-src 'none'; script-src 'nonce-" + nonce +
      "'; style-src 'nonce-" + nonce + "'; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self' https://mind-upload.com",
  }});
}

export function reviewPage() { return page("review", "ja"); }
export function participationPage(lang) { return page("participate", lang === "en" ? "en" : "ja"); }
