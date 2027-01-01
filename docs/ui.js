/* UI 컴포넌트 헬퍼 — 초급자 친화 다이어그램·표·GitHub 코드 링크 전용 빌더 (연습문제·인라인 코드 제외) */
(function () {
  'use strict';
  const { css, h, REPO_URL } = DECK;
  const BLOB_BASE = `${REPO_URL}/blob/main/`;
  const TREE_BASE = `${REPO_URL}/tree/main/`;

  function place(el, x, y, w, hh) {
    el.classList.add('abs');
    css(el, { left: x + 'px', top: y + 'px' });
    if (w != null) el.style.width = w + 'px';
    if (hh != null) el.style.height = hh + 'px';
    return el;
  }

  function box(parent, x, y, w, hh, cls = '', html = '') {
    return place(h('div', cls, parent, html), x, y, w, hh);
  }

  function text(parent, cls, html, x, y, w) {
    const e = h('div', cls, parent, html);
    place(e, x, y, w);
    return e;
  }

  function title(parent, kicker, html, o = {}) {
    const x = o.x ?? 100, y = o.y ?? 52, w = o.w ?? 1720;
    const wrap = place(h('div', 'ttl', parent), x, y, w);
    if (kicker) h('div', 'k', wrap, kicker);
    const t = h(o.tag || 'h2', o.cls || 'h2', wrap, html);
    if (kicker) css(t, { marginTop: '10px' });
    if (o.align) css(wrap, { textAlign: o.align });
    return { wrap, t };
  }

  function card(parent, o = {}) {
    const c = h('div', 'card', parent);
    place(c, o.x ?? 100, o.y ?? 215, o.w ?? 520, o.h ?? null);
    if (o.pad != null) css(c, { padding: o.pad + 'px' });
    return c;
  }

  function win(parent, o = {}) {
    const w = h('div', 'win' + (o.dark ? ' dark' : ''), parent);
    place(w, o.x ?? 100, o.y ?? 220, o.w ?? 800, o.h ?? 480);
    const bar = h('div', 'win-bar', w);
    h('div', 'win-dots', bar, '<i></i><i></i><i></i>');
    if (o.title) h('span', '', bar, o.title);
    if (o.right) { const r = h('span', '', bar, o.right); css(r, { marginLeft: 'auto' }); }
    const body = h('div', 'win-body', w);
    return { el: w, body };
  }

  function chip(parent, txt, o = {}) {
    const c = h('span', 'chip' + (o.size ? ' ' + o.size : ''), parent, txt);
    css(c, { background: o.bg || '#DCE6FF', color: o.fg || '#1E4FD0' });
    if (o.x != null) place(c, o.x, o.y);
    return c;
  }

  function esc(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }

  function abbr(parent, pairs, o = {}) {
    if (!pairs || !pairs.length) return null;
    const bar = h('div', 'abbr-bar' + (o.noChrome ? ' no-chrome' : ''), parent);
    bar.setAttribute('role', 'note');
    bar.setAttribute('aria-label', '영문 약자 전체 표기');
    bar.innerHTML = `<span class="abbr-tag">Terms</span>` +
      pairs.map(([k, v]) => `<span class="abbr-item"><b>${esc(k)}</b>${esc(v)}</span>`).join('');
    return bar;
  }

  function githubHref(relPath, isTree = false) {
    if (!relPath) return REPO_URL;
    if (/^https?:\/\//.test(relPath)) return relPath;
    return (isTree ? TREE_BASE : BLOB_BASE) + relPath.replace(/^\/+/, '');
  }

  function codeLinkPill(kind, label, relPath, isTree = false) {
    const icons = { ipynb: '📓', py: '🐍', l2: '🛠️', l3: '🚀', doc: '📖', viz: '🎨' };
    const icon = icons[kind] || '🔗';
    const href = kind === 'viz' ? relPath : githubHref(relPath, isTree);
    return `<a class="code-link-pill ${kind}" href="${href}" target="_blank" rel="noopener noreferrer">${icon} ${esc(label)} ↗</a>`;
  }

  function mermaidCard(parent, o = {}) {
    const c = card(parent, { x: o.x, y: o.y, w: o.w, h: o.h, pad: o.pad ?? 22 });
    let headHtml = '';
    if (o.title) {
      headHtml = `<div class="row" style="justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px">
        <div class="h4">${o.title}</div>
        ${o.badge ? `<span class="chip" style="background:${o.badgeBg || '#DCE6FF'};color:${o.badgeFg || '#1E4FD0'}">${esc(o.badge)}</span>` : ''}
      </div>`;
    }
    c.innerHTML = `${headHtml}<div class="mermaid-box" style="height:${o.boxH || (o.title ? o.h - 102 : o.h - 44)}px"><pre class="mermaid">${esc(o.diagram)}</pre></div>`;
    return c;
  }

  function partDividerSlide(el, A, spec) {
    const T = title(el, spec.kicker, spec.heading, { y: 52 });
    A(T.t, 'up', 0, { dur: 0.4 });

    const left = mermaidCard(el, {
      x: 100, y: 215, w: 830, h: 590, pad: 24,
      title: spec.diagramTitle || '이 파트의 전체 흐름',
      badge: spec.badge,
      badgeBg: spec.badgeBg,
      badgeFg: spec.badgeFg,
      diagram: spec.diagram,
      boxH: 485,
    });
    A(left, 'up', 0.1, { dur: 0.42 });

    const rowsHtml = (spec.rows || []).map(([ch, topic, goal, relPath]) => `
      <tr>
        <th scope="row">${ch}</th>
        <td><b>${topic}</b></td>
        <td>${goal}</td>
        <td>${codeLinkPill('doc', '폴더', relPath, true)}</td>
      </tr>`).join('');

    const right = card(el, { x: 960, y: 215, w: 860, h: 590, pad: 26 });
    right.innerHTML = `
      <div class="h4" style="margin-bottom:12px">${spec.tableTitle || '포함 챕터 & 핵심 학습 목표'}</div>
      <div class="table-wrapper" tabindex="0" role="region" aria-label="${esc(spec.tableTitle || '파트 요약표')}">
        <table class="tbl tbl-sm">
          <thead><tr><th scope="col">챕터</th><th scope="col">주제</th><th scope="col">초급자 눈높이 핵심</th><th scope="col">GitHub</th></tr></thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
      <div class="mini-card-grid" style="margin-top:20px">
        ${(spec.highlights || []).map(([k, v]) => `<div class="mini-card"><strong>${k}</strong><span>${v}</span></div>`).join('')}
      </div>`;
    A(right, 'up', 0.18, { dur: 0.42 });

    if (spec.callout) {
      const kc = h('div', 'key-callout', el, `<span class="kc-badge">핵심 질문</span><span>${spec.callout}</span>`);
      A(kc, 'up', 0.28, { dur: 0.4 });
    }
    if (spec.abbr) abbr(el, spec.abbr);
  }

  function vizLayout(el, A, spec) {
    const T = title(el, spec.kicker, spec.heading, { y: 50 });
    A(T.t, 'up', 0, { dur: 0.4 });

    const left = card(el, { x: 100, y: 210, w: 630, h: 705, pad: 24 });
    const linksHtml = (spec.links || []).map(([kind, lbl, path, isTree]) => codeLinkPill(kind, lbl, path, isTree)).join('');
    left.innerHTML = `
      <div class="h4" style="margin-bottom:12px">${spec.leftTitle || '입문자 핵심 포인트'}</div>
      <div class="b2" style="font-size:21.5px;line-height:1.56">${(spec.bullets || []).join('<br><br>')}</div>
      ${spec.note ? `<div class="mini-card" style="margin-top:18px"><strong>${spec.noteTitle || '초급자 주의사항'}</strong><span>${spec.note}</span></div>` : ''}
      <div class="link-group" style="margin-top:20px">
        ${codeLinkPill('viz', '시각화 새 창 열기', spec.href)}
        ${linksHtml}
      </div>`;
    A(left, 'up', 0.1, { dur: 0.4 });

    const right = card(el, { x: 760, y: 210, w: 1060, h: 705, pad: 14 });
    right.innerHTML = `<iframe class="viz-frame" src="${spec.href}" title="${esc(spec.iframeTitle || '인터랙티브 시각화')}" loading="lazy"></iframe>`;
    A(right, 'up', 0.18, { dur: 0.4 });

    if (spec.abbr) abbr(el, spec.abbr);
  }

  function codeNavSlide(el, A, spec) {
    const T = title(el, spec.kicker, spec.heading, { y: 46 });
    A(T.t, 'up', 0, { dur: 0.4 });

    const top = mermaidCard(el, {
      x: 100, y: 192, w: 1720, h: 178, pad: 16,
      diagram: spec.flowDiagram,
      boxH: 146,
    });
    A(top, 'up', 0.08, { dur: 0.38 });

    const rowsHtml = (spec.files || []).map((f) => {
      const linkPills = (f.links || []).map(([kind, lbl, relPath, isTree]) => codeLinkPill(kind, lbl, relPath, isTree)).join('');
      return `<tr>
        <th scope="row">${esc(f.level)}</th>
        <td><b>${esc(f.title)}</b></td>
        <td>${f.desc}</td>
        <td>${f.output ? `<code>${esc(f.output)}</code>` : '-'}</td>
        <td><div class="link-group">${linkPills}</div></td>
      </tr>`;
    }).join('');

    const tblCard = card(el, { x: 100, y: 388, w: 1720, h: 525, pad: 20 });
    tblCard.innerHTML = `
      <div class="row" style="justify-content:space-between;align-items:center;gap:12px;margin-bottom:10px;flex-wrap:wrap">
        <div class="h4">GitHub 코드 · 노트북 · 교안 바로가기 (클릭 시 새 탭 열림)</div>
        <div class="link-group">
          ${codeLinkPill('doc', '챕터 교안 (.md)', spec.docPath)}
          ${codeLinkPill('doc', '챕터 README', spec.readmePath)}
          ${codeLinkPill('viz', '시각화 대시보드', spec.vizHref)}
        </div>
      </div>
      <div class="table-wrapper" style="max-height:420px" tabindex="0" role="region" aria-label="${esc(spec.heading)} 코드 링크 목록">
        <table class="tbl tbl-xs">
          <thead>
            <tr>
              <th scope="col" style="width:110px">단계</th>
              <th scope="col" style="width:270px">파일 / 주제</th>
              <th scope="col">입문자 핵심 설명</th>
              <th scope="col" style="width:230px">주요 산출물</th>
              <th scope="col" style="width:280px">바로가기 링크</th>
            </tr>
          </thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>`;
    A(tblCard, 'up', 0.16, { dur: 0.42 });

    if (spec.abbr) abbr(el, spec.abbr);
  }

  window.UI = { place, box, text, title, card, win, chip, abbr, esc, githubHref, codeLinkPill, mermaidCard, partDividerSlide, vizLayout, codeNavSlide };
})();
