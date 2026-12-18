/* 鴻達淨水 — site interactions */
(function () {
  var SITE = window.SITE || {};

  /* LINE links: prefill message only for an official account (SITE.lineOa, "@xxx").
     A personal lineId cannot use oaMessage, so links keep the add-friend URL from build.py. */
  if (SITE.lineOa) {
    document.querySelectorAll('[data-line-text]').forEach(function (el) {
      el.href = 'https://line.me/R/oaMessage/' + encodeURIComponent(SITE.lineOa) + '/?' + encodeURIComponent(el.getAttribute('data-line-text') || '');
    });
  }

  /* Copy inquiry text (product pages): LINE click copies in the background and never blocks the link;
     the "複製機型與詢問文字" button copies on its own. Clipboard API first, textarea/execCommand fallback
     for older browsers and in-app WebViews; failures are silent on LINE clicks. */
  var toastEl, toastTimer;
  function toast(msg) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'toast';
      toastEl.setAttribute('role', 'status');
      toastEl.setAttribute('aria-live', 'polite');
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('on'); }, 2600);
  }
  function legacyCopy(text) {
    var prev = document.activeElement, ok = false, ta;
    try {
      ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.cssText = 'position:fixed;top:0;left:0;width:1px;height:1px;padding:0;border:0;opacity:0;font-size:16px';
      document.body.appendChild(ta);
      ta.select();
      try { ta.setSelectionRange(0, text.length); } catch (x) {}
      ok = document.execCommand('copy');
    } catch (x) { ok = false; }
    if (ta && ta.parentNode) ta.parentNode.removeChild(ta);
    if (prev && prev.focus) { try { prev.focus({ preventScroll: true }); } catch (x) {} }
    return !!ok;
  }
  function copyText(text, done) {
    var called = false;
    function cb(ok) { if (!called) { called = true; done(ok); } }
    try {
      if (navigator.clipboard && navigator.clipboard.writeText && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(function () { cb(true); }, function () { cb(legacyCopy(text)); });
        return;
      }
    } catch (x) {}
    cb(legacyCopy(text));
  }
  document.addEventListener('click', function (ev) {
    var t = ev.target;
    if (!t || !t.closest) return;
    var link = t.closest('a[data-copy-text]');
    if (link) {
      /* do not preventDefault: LINE opens immediately; toast only when the copy actually succeeded */
      copyText(link.getAttribute('data-copy-text') || '', function (ok) { if (ok) toast('已複製詢問文字，到 LINE 貼上即可詢問'); });
      return;
    }
    var btn = t.closest('[data-copy-btn]');
    if (btn) {
      copyText(btn.getAttribute('data-copy-text') || '', function (ok) {
        toast(ok ? '已複製，貼上即可詢問' : '這個瀏覽器無法自動複製，請直接在 LINE 告訴我們機型');
      });
    }
  });
  document.querySelectorAll('[data-copy-btn]').forEach(function (b) { b.hidden = false; });

  /* mobile nav */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('main-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  /* homepage water-path diagram */
  document.querySelectorAll('[data-flow-root]').forEach(function (root) {
    var nodes = root.querySelectorAll('.flow-node');
    var detail = root.querySelector('.flow-detail');
    function show(i) {
      nodes.forEach(function (n, j) {
        n.classList.toggle('on', i === j);
        n.setAttribute('aria-pressed', i === j ? 'true' : 'false');
      });
      var tpl = nodes[i].parentNode.querySelector('template');
      detail.innerHTML = tpl.innerHTML;
    }
    nodes.forEach(function (n, i) { n.addEventListener('click', function () { show(i); }); });
    show(0);
  });

  /* product catalog filters (state kept in URL) */
  document.querySelectorAll('[data-catalog]').forEach(function (root) {
    var params = new URLSearchParams(location.search);
    var state = { cat: params.get('cat') || '', brand: params.get('brand') || '' };
    var cards = [].slice.call(root.querySelectorAll('.p-card'));
    var count = root.querySelector('.result-count');
    var empty = root.querySelector('.empty');
    var btns = root.querySelectorAll('.fchip[data-f], .ctab[data-f]');
    var sel = root.querySelector('select[data-f]');
    var info = root.querySelector('.cat-info');
    var subs = [].slice.call(root.querySelectorAll('.sub-sec'));
    var jumps = subs.length ? [].slice.call(document.querySelectorAll('.sub-jump a[href^="#sub-"]')) : [];
    var arrow = ' <svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    function n(cat, brand) {
      return cards.filter(function (c) { return (!cat || c.dataset.cat === cat) && (!brand || c.dataset.brand === brand); }).length;
    }
    if (sel && state.brand && !sel.querySelector('option[value="' + state.brand + '"]')) state.brand = '';
    function apply() {
      var shown = 0;
      cards.forEach(function (c) {
        var ok = (!state.cat || c.dataset.cat === state.cat) && (!state.brand || c.dataset.brand === state.brand);
        c.hidden = !ok;
        if (ok) shown++;
      });
      btns.forEach(function (b) {
        var on = state[b.dataset.f] === b.dataset.v;
        b.classList.toggle('on', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
        var sm = b.querySelector('small');
        if (sm && b.dataset.f === 'cat') { var k = n(b.dataset.v, state.brand); sm.textContent = k; b.classList.toggle('zero', !k); }
      });
      if (sel) {
        sel.value = state.brand;
        [].forEach.call(sel.options, function (o) {
          if (!o.value) return;
          var k = n(state.cat, o.value);
          o.textContent = o.dataset.name + '（' + k + '）';
          o.disabled = k === 0 && o.value !== state.brand;
        });
      }
      if (info) {
        var cb = state.cat && root.querySelector('.ctab[data-v="' + state.cat + '"]');
        var bo = state.brand && sel && sel.querySelector('option[value="' + state.brand + '"]');
        info.hidden = !cb && !bo;
        info.querySelector('[data-ci-title]').textContent = cb ? cb.dataset.name + (bo ? '・' + bo.dataset.name : '') : (bo ? bo.dataset.name : '');
        info.querySelector('[data-ci-desc]').textContent = cb ? cb.dataset.desc : '';
        var lc = info.querySelector('[data-ci-cat]'), lb = info.querySelector('[data-ci-brand]');
        lc.hidden = !cb; if (cb) { lc.href = cb.dataset.url; lc.innerHTML = '看分類介紹與安裝條件' + arrow; }
        lb.hidden = !bo; if (bo) { lb.href = bo.dataset.url; lb.innerHTML = '看品牌介紹' + arrow; }
      }
      /* 分類頁分組（全戶淨水：前置過濾／全戶濾淨）：同步數量，沒有商品的分組整段隱藏 */
      subs.forEach(function (sec) {
        var k = sec.querySelectorAll('.p-card:not([hidden])').length;
        sec.hidden = k === 0;
        var sm = sec.querySelector('[data-sub-count]');
        if (sm) sm.textContent = k + ' ' + (sm.getAttribute('data-unit') || '款');
      });
      jumps.forEach(function (a) {
        var t = root.ownerDocument.getElementById(a.getAttribute('href').slice(1));
        a.hidden = !!(t && t.hidden);
      });
      count.textContent = '共 ' + shown + ' 項產品';
      empty.hidden = shown > 0;
      var q = new URLSearchParams();
      if (state.cat) q.set('cat', state.cat);
      if (state.brand) q.set('brand', state.brand);
      var qs = q.toString();
      history.replaceState(null, '', location.pathname + (qs ? '?' + qs : ''));
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        state[b.dataset.f] = b.dataset.v;
        if (sel && b.dataset.f === 'cat' && state.brand && !n(state.cat, state.brand)) state.brand = '';
        apply();
      });
    });
    if (sel) sel.addEventListener('change', function () { state.brand = sel.value; apply(); });
    apply();
    var tabsEl = root.querySelector('.cat-tabs'), onTab = tabsEl && tabsEl.querySelector('.ctab.on');
    if (onTab) tabsEl.scrollLeft = onTab.offsetLeft - (tabsEl.clientWidth - onTab.offsetWidth) / 2;
  });

  /* 3-step finder quiz */
  var LABEL = {
    home: { apt: '公寓／大樓', house: '透天／獨棟' },
    need: { drink: '想直接生飲', scale: '水垢、洗澡用水', tank: '水塔、水管髒污', all: '全屋一次規劃' },
    budget: { low: '2 萬以內', mid: '2～6 萬', high: '6 萬以上', unsure: '還不確定' }
  };
  var R = {
    heater: { t: '廚下加熱器', d: '接在淨水設備後，熱水、冰水即開即用', h: '/products/under-sink-heater/' },
    ro: { t: '直輸 RO 淨水器', d: '過濾精度最高的生飲方案，需電源與排水', h: '/products/ro/' },
    whole: { t: '全戶前置過濾', d: '總進水端攔截泥沙鐵鏽，保護全屋設備', h: '/products/whole-house/' },
    soft: { t: '全戶軟水機', d: '降低硬度，減少熱水器與衛浴水垢', h: '/products/water-softener/' },
    tank: { t: '水塔清洗', d: '建議至少每半年清洗一次', h: '/services/tank-cleaning.html' },
    tankApt: { t: '水塔清洗（請管委會安排）', d: '公寓大樓共用水塔，由管委會統一安排清洗；可請管委會加 LINE 聯絡我們', h: '/services/tank-cleaning.html' },
    pipe: { t: '自來水管路清洗', d: '清除管內鏽垢與沉積物', h: '/services/pipe-cleaning.html' },
    test: { t: 'LINE 預約諮詢', d: '到府看過用水與管路狀況，再建議適合的設備', h: '/contact.html' }
  };
  function recommend(a) {
    var out = [];
    if (a.need === 'drink') out = a.budget === 'low' ? [R.ro, R.test] : [R.ro, R.heater];
    else if (a.need === 'scale') out = a.budget === 'low' ? [R.test, R.whole] : [R.soft, R.whole, R.test];
    else if (a.need === 'tank') out = a.home === 'house' ? [R.tank, R.pipe, R.whole] : [R.tank, R.pipe];
    else out = a.budget === 'low' ? [R.test, R.ro, R.tank]
      : a.home === 'house' ? [R.whole, R.soft, R.ro, R.tank] : [R.ro, R.whole, R.tank];
    /* 公寓／大樓的水塔是共用的，住戶無法自行安排清洗 */
    if (a.home !== 'house') out = out.map(function (r) { return r === R.tank ? R.tankApt : r; });
    if (a.budget === 'unsure' && out.indexOf(R.test) < 0) out.push(R.test);
    return out;
  }
  document.querySelectorAll('[data-quiz]').forEach(function (quiz) {
    var steps = quiz.querySelectorAll('.q-step');
    var marks = quiz.querySelectorAll('.quiz-steps li');
    var prev = quiz.querySelector('[data-prev]');
    var next = quiz.querySelector('[data-next]');
    var form = quiz.querySelector('.quiz-form');
    var result = quiz.querySelector('.q-result');
    var cur = 0;
    var timer = null;
    function answered(i) { return !!steps[i].querySelector('input:checked'); }
    function cancel() { if (timer) { clearTimeout(timer); timer = null; } }
    function go(i) {
      cancel();
      cur = i;
      steps.forEach(function (s, j) { s.classList.toggle('on', j === i); });
      marks.forEach(function (m, j) { m.classList.toggle('on', j <= i); });
      prev.hidden = i === 0;
      if (next) {
        /* returning to an answered step: allow keeping the same answer */
        next.hidden = !answered(i);
        next.textContent = i < steps.length - 1 ? '下一步' : '看建議結果';
      }
    }
    function advance() {
      cancel();
      if (!answered(cur)) return;
      if (cur < steps.length - 1) go(cur + 1); else finish();
    }
    function answers() {
      var a = {};
      ['home', 'need', 'budget'].forEach(function (k) {
        var el = form.querySelector('input[name="' + k + '"]:checked');
        a[k] = el ? el.value : '';
      });
      return a;
    }
    function finish() {
      var a = answers();
      var recs = recommend(a);
      var sum = LABEL.home[a.home] + '・' + LABEL.need[a.need] + '・預算' + LABEL.budget[a.budget];
      var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
      result.innerHTML =
        '<h2>建議你可以先看這些方案</h2><p class="q-sum">' + esc(sum) + '</p><ul class="q-recs">' +
        recs.map(function (r) {
          return '<li><a href="' + r.h + '"><span><b>' + esc(r.t) + '</b><small>' + esc(r.d) + '</small></span>' +
            '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a></li>';
        }).join('') +
        '</ul><div class="q-actions"><a class="btn btn-line" href="' + esc(SITE.lineUrl || '/contact.html') + '">LINE 預約諮詢</a>' +
        '<button type="button" class="btn btn-ghost" data-restart>重新測驗</button></div>' +
        '<p class="q-line-hint">加入 LINE 好友後，告訴我們上面的測驗需求即可，我們會協助評估並預約現場實地勘查。</p>';
      form.hidden = true;
      quiz.querySelector('.quiz-steps').hidden = true;
      result.hidden = false;
      result.querySelector('[data-restart]').addEventListener('click', function () {
        form.reset(); form.hidden = false; result.hidden = true; quiz.querySelector('.quiz-steps').hidden = false; go(0);
      });
    }
    form.addEventListener('change', function (ev) {
      if (ev.target.type !== 'radio') return;
      if (!steps[cur].contains(ev.target)) return;
      if (next) next.hidden = false;
      /* rapid re-selection only restarts the delay: one answer advances one step */
      cancel();
      timer = setTimeout(advance, 180);
    });
    if (next) next.addEventListener('click', advance);
    prev.addEventListener('click', function () { if (cur > 0) go(cur - 1); });
    go(0);
  });
})();
