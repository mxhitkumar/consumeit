/* =============================================================================
   Consumeit free tools: shared helpers (copy to clipboard, debounce, messages).
   Loaded with `defer` before each tool's own script on free-tools/*.html.
   No network requests, no storage: nothing typed into a tool leaves the page.
   ============================================================================= */
(function (w, d) {
  'use strict';

  var A = function () { return w.ConsumeITAnalytics || { track: function () {} }; };

  /* Copy text. Uses the async Clipboard API where allowed, else a hidden
     textarea + execCommand. Resolves true on success. */
  function copy(text) {
    if (w.navigator.clipboard && w.isSecureContext) {
      return w.navigator.clipboard.writeText(text).then(function () { return true; }, function () { return legacy(text); });
    }
    return Promise.resolve(legacy(text));
  }
  function legacy(text) {
    var ta = d.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.className = 'visually-hidden';
    d.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = d.execCommand('copy'); } catch (e) { ok = false; }
    d.body.removeChild(ta);
    return ok;
  }

  /* Wire a copy button: getText() returns the text, status is a role=status node. */
  function copyButton(btn, getText, status, label) {
    if (!btn) return;
    var timer;
    btn.addEventListener('click', function () {
      var text = getText();
      if (!text) return;
      copy(text).then(function (ok) {
        if (status) {
          status.textContent = ok ? 'Copied to the clipboard.' : 'Could not copy. Select the text and copy it by hand.';
          clearTimeout(timer);
          timer = setTimeout(function () { status.textContent = ''; }, 4000);
        }
        // Only the event name and the tool's label are sent, never what was typed.
        if (ok) A().track('tool_copy', { label: label || '' });
      });
    });
  }

  function debounce(fn, ms) {
    var t;
    return function () {
      var args = arguments, self = this;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(self, args); }, ms);
    };
  }

  /* Drop lone UTF-16 surrogates (for example half an emoji left by maxlength
     truncation), which would make encodeURIComponent throw. */
  function wellFormed(s) {
    s = String(s == null ? '' : s);
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var c = s.charCodeAt(i);
      if (c >= 0xD800 && c <= 0xDBFF) {
        var n = s.charCodeAt(i + 1);
        if (n >= 0xDC00 && n <= 0xDFFF) { out += s.charAt(i) + s.charAt(i + 1); i++; }
        continue;
      }
      if (c >= 0xDC00 && c <= 0xDFFF) continue;
      out += s.charAt(i);
    }
    return out;
  }

  /* Render [{kind:'err'|'warn'|'ok'|'info', text:'...', field?: el | [el]}]
     into a <ul>. An 'err' with a field marks that field aria-invalid and adds
     the message's id to its aria-describedby; the next render undoes it. */
  function renderMsgs(ul, msgs) {
    if (!ul) return;
    (ul._invalid || []).forEach(function (f) {
      f.removeAttribute('aria-invalid');
      var base = f.getAttribute('data-describedby');
      if (base) f.setAttribute('aria-describedby', base);
      else f.removeAttribute('aria-describedby');
    });
    ul._invalid = [];
    ul.textContent = '';
    msgs.forEach(function (m, i) {
      var li = d.createElement('li');
      li.setAttribute('data-kind', m.kind);
      li.textContent = m.text;
      if (m.kind === 'err' && m.field) {
        li.id = (ul.id || 'tl-msgs') + '-' + i;
        [].concat(m.field).forEach(function (f) {
          if (!f) return;
          if (!f.hasAttribute('data-describedby')) f.setAttribute('data-describedby', f.getAttribute('aria-describedby') || '');
          var cur = f.getAttribute('aria-describedby');
          f.setAttribute('aria-describedby', (cur ? cur + ' ' : '') + li.id);
          f.setAttribute('aria-invalid', 'true');
          ul._invalid.push(f);
        });
      }
      ul.appendChild(li);
    });
    ul.hidden = msgs.length === 0;
  }

  function setEnabled(el, on) {
    if (!el) return;
    if (el.tagName === 'A') {
      if (on) { el.removeAttribute('aria-disabled'); el.removeAttribute('tabindex'); }
      else { el.setAttribute('aria-disabled', 'true'); el.setAttribute('tabindex', '-1'); el.removeAttribute('href'); }
    } else {
      el.disabled = !on;
    }
  }

  w.ConsumeitTools = Object.freeze({
    copy: copy,
    copyButton: copyButton,
    debounce: debounce,
    renderMsgs: renderMsgs,
    wellFormed: wellFormed,
    setEnabled: setEnabled
  });
})(window, document);
