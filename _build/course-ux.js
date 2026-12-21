/* UI/UX 共學講義：外殼互動增強（執行時載入，不更動靜態正文 HTML）
 * 功能：預估時間與步驟進度、本頁步驟快跳、localStorage 進度記憶、一鍵複製回饋、
 *       跨章節引用自動連結、長節（>=15 步）中場暫停點。
 */
/*__UIUX_MAP__*/
(function () {
  'use strict';

  var PAGE = window.__UIUX_PAGE;
  var MAP = window.__UIUX_MAP;
  if (!PAGE || !MAP) return;

  var STORE_KEY = 'uiux_progress_v1';

  function loadStore() {
    try {
      var raw = localStorage.getItem(STORE_KEY);
      if (raw) {
        var obj = JSON.parse(raw);
        if (obj && typeof obj === 'object') {
          obj.steps = obj.steps && typeof obj.steps === 'object' ? obj.steps : {};
          obj.done = obj.done && typeof obj.done === 'object' ? obj.done : {};
          return obj;
        }
      }
    } catch (e) {}
    return { steps: {}, done: {}, last: null };
  }

  function saveStore(data) {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(data));
    } catch (e) {}
  }

  function parseCn(s) {
    var m = { '零': 0, '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9 };
    if (s === '十') return 10;
    if (s.indexOf('十') !== -1) {
      var parts = s.split('十');
      var t = parts[0] ? m[parts[0]] : 1;
      var o = parts[1] ? m[parts[1]] : 0;
      return (t === undefined || o === undefined) ? NaN : t * 10 + o;
    }
    return m[s] !== undefined ? m[s] : NaN;
  }

  function copyText(text, onOk) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(onOk, function () { fallbackCopy(text, onOk); });
    } else {
      fallbackCopy(text, onOk);
    }
  }

  function fallbackCopy(text, onOk) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      onOk();
    } catch (e) {}
  }

  function formatMeta(s) {
    return s > 0 ? ('共 ' + s + ' 步') : '純閱讀';
  }

  // ── 課程首頁：顯示完成勾勾、章進度與「繼續上次進度」 ──
  function enhanceHome() {
    var store = loadStore();

    // 1. 繼續上次進度按鈕
    if (store.last && store.last.key && store.last.label) {
      var actions = document.querySelector('.start-panel .actions');
      var firstBtn = actions ? actions.querySelector('.primary-action') : null;
      if (actions && firstBtn) {
        var resume = document.createElement('a');
        resume.className = 'primary-action ux-resume-btn';
        var hash = store.last.step ? '#step-' + store.last.step : '';
        resume.href = store.last.key + hash;
        resume.textContent = '繼續上次進度：' + store.last.label + ' →';
        firstBtn.className = 'secondary-action';
        actions.insertBefore(resume, firstBtn);
      }
    }

    // 2. 各章進度與節完成標記
    var rows = document.querySelectorAll('.overview-table tr.is-open');
    rows.forEach(function (tr) {
      var links = tr.querySelectorAll('.unit-parts a');
      var total = links.length;
      var doneCount = 0;
      links.forEach(function (a) {
        var href = a.getAttribute('href');
        if (!href) return;
        if (store.done[href]) {
          doneCount++;
          var mark = document.createElement('span');
          mark.className = 'ux-mini-done';
          mark.setAttribute('aria-label', '已完成');
          mark.textContent = '✓';
          a.appendChild(mark);
        }
      });
      if (doneCount > 0) {
        var statusTd = tr.querySelector('.unit-status');
        if (statusTd) {
          var badge = document.createElement('span');
          badge.className = doneCount === total ? 'ux-badge-done' : 'ux-badge-wip';
          badge.textContent = doneCount === total ? '✓ 本章完成' : '已完成 ' + doneCount + '／' + total;
          statusTd.innerHTML = '';
          statusTd.appendChild(badge);
        }
      }
    });
  }

  // ── 章目錄：顯示預估時間、步數與完成狀態 ──
  function enhanceToc() {
    var store = loadStore();
    var ch = MAP[String(PAGE.ch)];
    if (!ch) return;

    var byFile = {};
    Object.keys(ch.items).forEach(function (k) {
      byFile[ch.items[k].f] = ch.items[k];
    });

    var links = document.querySelectorAll('ul.toc li a');
    links.forEach(function (a) {
      var href = a.getAttribute('href');
      if (!href || !byFile[href]) return;
      var info = byFile[href];
      var key = ch.dir + '/' + href;
      var titleEl = a.querySelector('.t');
      if (!titleEl) return;

      var row = document.createElement('span');
      row.className = 'ux-toc-meta';
      row.textContent = formatMeta(info.s);

      if (store.done[key]) {
        var b = document.createElement('span');
        b.className = 'ux-badge-done';
        b.textContent = '✓ 已完成';
        row.appendChild(b);
      } else if (info.s > 0 && store.steps[key] && store.steps[key].length > 0) {
        var w = document.createElement('span');
        w.className = 'ux-badge-wip';
        w.textContent = '已做 ' + store.steps[key].length + '／' + info.s + ' 步';
        row.appendChild(w);
      }

      titleEl.insertAdjacentElement('afterend', row);
    });
  }

  // ── 講義頁增強 ──
  function enhanceLesson() {
    var main = document.getElementById('main');
    if (!main) return;
    var store = loadStore();
    var key = PAGE.key;

    // 記錄最近造訪（只記正文頁，不含附錄）
    if (PAGE.type === 'lesson') {
      var curStep = (store.steps[key] && store.steps[key].length) ? store.steps[key][store.steps[key].length - 1] : null;
      store.last = { key: key, label: PAGE.label || document.title.split('｜')[0], step: curStep };
      saveStore(store);
    }

    // 1. 收集所有步驟（相容第一章 .step 與第二～十六章 section[data-kind="步驟"]）
    var stepEls = Array.prototype.slice.call(
      main.querySelectorAll('section[data-kind="步驟"], div.step')
    );
    var totalSteps = stepEls.length;
    var checkedSet = {};
    (store.steps[key] || []).forEach(function (n) { checkedSet[String(n)] = true; });

    var stepMeta = [];
    stepEls.forEach(function (el, idx) {
      var num = el.getAttribute('data-label');
      if (!num) {
        var numSpan = el.querySelector('h3 .num');
        num = numSpan ? numSpan.textContent.trim() : String(idx + 1);
      }
      var id = 'step-' + num;
      if (!el.id) el.id = id;
      var h3 = el.querySelector('h3');
      var titleText = '';
      if (h3) {
        var clone = h3.cloneNode(true);
        var ns = clone.querySelector('.num');
        if (ns) ns.remove();
        titleText = clone.textContent.trim();
      }
      stepMeta.push({ el: el, num: num, id: id, title: titleText || ('第 ' + num + ' 步') });
    });

    // 2. 找出常見問題與檢查清單的錨點（供頁內導覽快跳）
    var extraJumps = [];
    var headings = main.querySelectorAll('h2, h3, p[data-kind="段"]');
    headings.forEach(function (h) {
      var txt = h.textContent.trim();
      if (txt === '做完之後' || txt === '檢查自己做對了沒') {
        if (!extraJumps.some(function (x) { return x.id === 'ux-after'; })) {
          if (!h.id) h.id = 'ux-after';
          extraJumps.push({ id: h.id, label: '做完之後／檢查' });
        }
      } else if (txt === '常見問題') {
        if (!h.id) h.id = 'ux-faq';
        extraJumps.push({ id: h.id, label: '常見問題' });
      }
    });

    // 3. 中場暫停點（步驟 >= 15 時插在中點步驟之後）
    var midIdx = totalSteps >= 15 ? Math.floor(totalSteps / 2) : 0;
    if (midIdx > 0 && stepEls[midIdx - 1]) {
      var brk = document.createElement('aside');
      brk.className = 'ux-break';
      brk.id = 'mid-break';
      brk.innerHTML =
        '<div class="ux-break-eyebrow">中場暫停點 · 已完成前半段（第 ' + midIdx + '／' + totalSteps + ' 步）</div>' +
        '<p>這一節步驟較多，做到這裡可以先停下來休息一下。記得確認工具裡的檔案已存好；下次再打開這一頁，網頁會保留你勾選到第幾步。</p>';
      stepEls[midIdx - 1].insertAdjacentElement('afterend', brk);
    }

    // 4. 在 h1 後插入「預估時間・進度條・本頁導覽」
    var h1 = main.querySelector('h1');
    var progressFill = null;
    var progressTrack = null;
    var progressText = null;
    var jumpLinksByNum = {};

    function countChecked() {
      return stepMeta.filter(function (s) { return !!checkedSet[s.num]; }).length;
    }

    function syncProgressUI() {
      var doneN = countChecked();
      var pct = totalSteps > 0 ? Math.round((doneN / totalSteps) * 100) : (store.done[key] ? 100 : 0);
      if (progressFill) progressFill.style.width = pct + '%';
      if (progressTrack) progressTrack.setAttribute('aria-valuenow', String(pct));
      if (progressText) {
        progressText.textContent = totalSteps > 0
          ? '已完成 ' + doneN + '／' + totalSteps + ' 步'
          : (store.done[key] ? '已標記讀完' : '純閱讀');
      }
      stepMeta.forEach(function (s) {
        var on = !!checkedSet[s.num];
        s.el.classList.toggle('ux-done', on);
        if (s.btn) {
          s.btn.setAttribute('aria-pressed', on ? 'true' : 'false');
          s.btn.textContent = on ? '✓ 已完成' : '完成';
          s.btn.classList.toggle('is-on', on);
        }
        if (jumpLinksByNum[s.num]) {
          jumpLinksByNum[s.num].forEach(function (a) { a.classList.toggle('is-done', on); });
        }
      });
      if (finishBtn) {
        var allDone = !!store.done[key];
        finishBtn.setAttribute('aria-pressed', allDone ? 'true' : 'false');
        finishBtn.classList.toggle('is-on', allDone);
        finishBtn.textContent = allDone ? '✓ 這一節已完成' : '標記這一節已完成';
      }
    }

    function persistSteps(lastStepNum) {
      var arr = stepMeta.filter(function (s) { return !!checkedSet[s.num]; }).map(function (s) { return s.num; });
      if (arr.length) store.steps[key] = arr;
      else delete store.steps[key];
      if (totalSteps > 0 && arr.length === totalSteps) {
        store.done[key] = true;
      }
      if (PAGE.type === 'lesson') {
        store.last = { key: key, label: PAGE.label || document.title.split('｜')[0], step: lastStepNum || null };
      }
      saveStore(store);
      syncProgressUI();
    }

    function buildJumpList(onSelect) {
      var list = document.createElement('ol');
      list.className = 'ux-jump-list';
      stepMeta.forEach(function (s, idx) {
        var li = document.createElement('li');
        var a = document.createElement('a');
        a.href = '#' + s.id;
        a.className = 'ux-jump-link';
        a.innerHTML = '<span class="ux-jn">' + s.num + '</span><span class="ux-jt"></span>';
        a.querySelector('.ux-jt').textContent = s.title;
        if (onSelect) a.addEventListener('click', onSelect);
        li.appendChild(a);
        list.appendChild(li);
        jumpLinksByNum[s.num] = jumpLinksByNum[s.num] || [];
        jumpLinksByNum[s.num].push(a);

        if (midIdx > 0 && idx + 1 === midIdx) {
          var midLi = document.createElement('li');
          midLi.className = 'ux-jump-mid';
          var ma = document.createElement('a');
          ma.href = '#mid-break';
          ma.className = 'ux-jump-link ux-jump-break';
          ma.textContent = '中場暫停點（前半段完成）';
          if (onSelect) ma.addEventListener('click', onSelect);
          midLi.appendChild(ma);
          list.appendChild(midLi);
        }
      });
      extraJumps.forEach(function (ex) {
        var li = document.createElement('li');
        li.className = 'ux-jump-extra';
        var a = document.createElement('a');
        a.href = '#' + ex.id;
        a.className = 'ux-jump-link';
        a.textContent = ex.label;
        if (onSelect) a.addEventListener('click', onSelect);
        li.appendChild(a);
        list.appendChild(li);
      });
      return list;
    }

    if (h1 && PAGE.type === 'lesson') {
      var bar = document.createElement('div');
      bar.className = 'ux-meta-bar';

      var topRow = document.createElement('div');
      topRow.className = 'ux-meta-row';

      progressText = document.createElement('span');
      progressText.className = totalSteps > 0 ? 'ux-meta-item ux-meta-prog' : 'ux-meta-item';
      topRow.appendChild(progressText);

      if (totalSteps > 0 || extraJumps.length > 0) {
        var toggle = document.createElement('button');
        toggle.type = 'button';
        toggle.className = 'ux-jump-toggle';
        toggle.setAttribute('aria-expanded', 'false');
        toggle.textContent = '本頁導覽';

        var panel = document.createElement('div');
        panel.className = 'ux-jump-panel';
        panel.hidden = true;
        panel.appendChild(buildJumpList(function () {
          panel.hidden = true;
          toggle.setAttribute('aria-expanded', 'false');
        }));

        toggle.addEventListener('click', function () {
          var open = panel.hidden;
          panel.hidden = !open;
          toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
        });

        topRow.appendChild(toggle);
        bar.appendChild(topRow);
        if (totalSteps > 0) {
          progressTrack = document.createElement('div');
          progressTrack.className = 'ux-prog-track';
          progressTrack.setAttribute('role', 'progressbar');
          progressTrack.setAttribute('aria-label', '本節步驟進度');
          progressTrack.setAttribute('aria-valuemin', '0');
          progressTrack.setAttribute('aria-valuemax', '100');
          progressTrack.setAttribute('aria-valuenow', '0');
          progressFill = document.createElement('div');
          progressFill.className = 'ux-prog-fill';
          progressTrack.appendChild(progressFill);
          bar.appendChild(progressTrack);
        }
        bar.appendChild(panel);
      } else {
        bar.appendChild(topRow);
      }

      h1.insertAdjacentElement('afterend', bar);
    }

    // 5. 在 .topbar 加一顆隨時可用的「步驟目錄」快跳按鈕
    var topbar = document.querySelector('header.topbar');
    if (topbar && totalSteps > 0) {
      var popWrap = document.createElement('div');
      popWrap.className = 'ux-topjump-wrap';

      var topBtn = document.createElement('button');
      topBtn.type = 'button';
      topBtn.className = 'ux-topjump-btn';
      topBtn.setAttribute('aria-expanded', 'false');
      topBtn.textContent = '步驟目錄';

      var pop = document.createElement('div');
      pop.className = 'ux-topjump-pop';
      pop.hidden = true;
      var popHead = document.createElement('div');
      popHead.className = 'ux-topjump-head';
      popHead.textContent = '快速跳轉（共 ' + totalSteps + ' 步）';
      pop.appendChild(popHead);
      pop.appendChild(buildJumpList(function () {
        pop.hidden = true;
        topBtn.setAttribute('aria-expanded', 'false');
      }));

      topBtn.addEventListener('click', function (e) {
        e.stopPropagation();
        var open = pop.hidden;
        pop.hidden = !open;
        topBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      document.addEventListener('click', function (e) {
        if (!pop.hidden && !popWrap.contains(e.target)) {
          pop.hidden = true;
          topBtn.setAttribute('aria-expanded', 'false');
        }
      });
      document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && !pop.hidden) {
          pop.hidden = true;
          topBtn.setAttribute('aria-expanded', 'false');
          topBtn.focus();
        }
      });

      popWrap.appendChild(topBtn);
      popWrap.appendChild(pop);
      var tag = topbar.querySelector('.tag');
      if (tag) topbar.insertBefore(popWrap, tag);
      else topbar.appendChild(popWrap);
    }

    // 6. 每個步驟卡片加上「完成」勾選按鈕
    stepMeta.forEach(function (s) {
      var h3 = s.el.querySelector('h3');
      if (!h3) return;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'ux-step-done';
      btn.setAttribute('aria-pressed', 'false');
      btn.setAttribute('aria-label', '標記第 ' + s.num + ' 步完成');
      btn.textContent = '完成';
      btn.addEventListener('click', function () {
        if (checkedSet[s.num]) delete checkedSet[s.num];
        else checkedSet[s.num] = true;
        persistSteps(checkedSet[s.num] ? s.num : null);
      });
      s.btn = btn;
      h3.appendChild(btn);
    });

    // 7. 頁尾「標記這一節已完成」切換列（放進 .nav 之前，不動 <main>）
    var finishBtn = null;
    var nav = document.querySelector('nav.nav');
    if (nav && PAGE.type === 'lesson') {
      var fbar = document.createElement('div');
      fbar.className = 'ux-finish-bar';
      finishBtn = document.createElement('button');
      finishBtn.type = 'button';
      finishBtn.className = 'ux-finish-btn';
      finishBtn.setAttribute('aria-pressed', 'false');
      finishBtn.addEventListener('click', function () {
        if (store.done[key]) delete store.done[key];
        else store.done[key] = true;
        saveStore(store);
        syncProgressUI();
      });
      fbar.appendChild(finishBtn);
      nav.parentNode.insertBefore(fbar, nav);
    }

    syncProgressUI();

    // 8. 一鍵複製按鈕（pre[data-kind="複製"]、code[data-kind="複製"]、第一章 .copy）
    var copyEls = Array.prototype.slice.call(
      main.querySelectorAll('pre[data-kind="複製"], code[data-kind="複製"], .copy')
    );
    copyEls.forEach(function (el) {
      var txt = el.textContent.trim();
      if (!txt) return;
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'ux-copy-btn';
      btn.textContent = '複製';
      btn.setAttribute('aria-label', '複製內容');
      var timer = null;
      btn.addEventListener('click', function () {
        copyText(txt, function () {
          btn.textContent = '已複製 ✓';
          btn.classList.add('is-copied');
          clearTimeout(timer);
          timer = setTimeout(function () {
            btn.textContent = '複製';
            btn.classList.remove('is-copied');
          }, 1600);
        });
      });

      var isBlockPre = el.tagName === 'PRE' || el.classList.contains('copy');
      var pParent = el.parentNode && el.parentNode.tagName === 'P' ? el.parentNode : null;
      var soleInP = false;
      if (!isBlockPre && pParent) {
        var nonEmpty = Array.prototype.filter.call(pParent.childNodes, function (n) {
          return n.nodeType === 1 || (n.nodeType === 3 && n.nodeValue.trim() !== '');
        });
        soleInP = nonEmpty.length === 1 && nonEmpty[0] === el;
      }

      if (isBlockPre) {
        var wrap = document.createElement('div');
        wrap.className = 'ux-copy-block';
        el.parentNode.insertBefore(wrap, el);
        wrap.appendChild(el);
        wrap.appendChild(btn);
      } else if (soleInP) {
        pParent.classList.add('ux-copy-block', 'ux-copy-p');
        pParent.appendChild(btn);
      } else {
        btn.classList.add('ux-copy-inline');
        var span = document.createElement('span');
        span.className = 'ux-copy-inline-wrap';
        el.parentNode.insertBefore(span, el);
        span.appendChild(el);
        span.appendChild(btn);
      }
    });

    // 9. 跨章節／跨步驟引用自動轉為超連結
    autoLinkReferences(main, PAGE.ch, PAGE.les);
  }

  function autoLinkReferences(root, curCh, curLes) {
    var SKIP_TAGS = { A: 1, CODE: 1, PRE: 1, H1: 1, H2: 1, H3: 1, H4: 1, SUMMARY: 1, BUTTON: 1, FIGCAPTION: 1, SCRIPT: 1, STYLE: 1 };
    var RE = /第([一二三四五六七八九十]+)章\s*第\s*(\d+)\s*節(?:\s*第\s*(\d+)\s*步)?|第([一二三四五六七八九十]+)章(?:的)?開場|第\s*(\d+)\s*節(?:\s*第\s*(\d+)\s*步)?|第\s*(\d+)\s*步/g;

    var nodes = [];
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (node) {
        if (!node.nodeValue || node.nodeValue.indexOf('第') === -1) return NodeFilter.FILTER_REJECT;
        var p = node.parentElement;
        while (p && p !== root) {
          if (SKIP_TAGS[p.tagName]) return NodeFilter.FILTER_REJECT;
          var dk = p.getAttribute('data-kind');
          if (dk === '位置' || dk === '複製') return NodeFilter.FILTER_REJECT;
          if (p.classList.contains('cap') || p.classList.contains('ux-meta-bar') || p.classList.contains('ux-break')) {
            return NodeFilter.FILTER_REJECT;
          }
          p = p.parentElement;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    while (walker.nextNode()) nodes.push(walker.currentNode);

    nodes.forEach(function (node) {
      var text = node.nodeValue;
      RE.lastIndex = 0;
      var m, lastIdx = 0;
      var frag = null;

      while ((m = RE.exec(text)) !== null) {
        var targetCh = null, targetLes = null, targetStep = null;
        if (m[1]) {
          targetCh = parseCn(m[1]);
          targetLes = parseInt(m[2], 10);
          targetStep = m[3] ? parseInt(m[3], 10) : null;
        } else if (m[4]) {
          targetCh = parseCn(m[4]);
          targetLes = 0;
        } else if (m[5]) {
          targetCh = curCh;
          targetLes = parseInt(m[5], 10);
          targetStep = m[6] ? parseInt(m[6], 10) : null;
        } else if (m[7]) {
          targetCh = curCh;
          targetLes = curLes;
          targetStep = parseInt(m[7], 10);
        }

        var url = null, samePage = false, tip = '';
        if (targetCh === curCh && targetLes === curLes) {
          if (targetStep && document.getElementById('step-' + targetStep)) {
            // 若就在該步驟卡裡面，不連自己
            var stepBox = node.parentElement && node.parentElement.closest('section[data-kind="步驟"], div.step');
            if (!stepBox || stepBox.id !== 'step-' + targetStep) {
              url = '#step-' + targetStep;
              samePage = true;
              tip = '跳到本節第 ' + targetStep + ' 步';
            }
          }
        } else if (targetCh && targetLes !== null && !isNaN(targetCh)) {
          var chInfo = MAP[String(targetCh)];
          var lesInfo = chInfo && chInfo.items ? chInfo.items[String(targetLes)] : null;
          if (lesInfo) {
            var base = targetCh === curCh ? lesInfo.f : ('../' + chInfo.dir + '/' + lesInfo.f);
            url = base + (targetStep ? '#step-' + targetStep : '');
            tip = '在新分頁開啟：第 ' + targetCh + ' 章 ' + lesInfo.no + '《' + lesInfo.t + '》' + (targetStep ? '（第 ' + targetStep + ' 步）' : '');
          }
        }

        if (!url) continue;

        if (!frag) frag = document.createDocumentFragment();
        if (m.index > lastIdx) frag.appendChild(document.createTextNode(text.slice(lastIdx, m.index)));

        var a = document.createElement('a');
        a.className = samePage ? 'ux-ref ux-ref-local' : 'ux-ref';
        a.href = url;
        a.title = tip;
        if (!samePage) {
          a.target = '_blank';
          a.rel = 'noopener';
        }
        a.textContent = m[0];
        frag.appendChild(a);
        lastIdx = RE.lastIndex;
      }

      if (frag) {
        if (lastIdx < text.length) frag.appendChild(document.createTextNode(text.slice(lastIdx)));
        node.parentNode.replaceChild(frag, node);
      }
    });
  }

  function init() {
    if (PAGE.type === 'home') enhanceHome();
    else if (PAGE.type === 'toc') enhanceToc();
    else enhanceLesson();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
