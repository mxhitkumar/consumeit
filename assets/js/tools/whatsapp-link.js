/* =============================================================================
   Free WhatsApp link generator (free-tools/whatsapp-link-generator.html).
   Builds https://wa.me/<number>?text=<url-encoded message> as described in
   WhatsApp's "How to use click to chat" help page. Runs entirely in the
   browser: no network requests, nothing stored.
   ============================================================================= */
(function (w, d) {
  'use strict';

  var T = w.ConsumeitTools;
  var form = d.getElementById('wa-form');
  if (!T || !form) return;

  var $ = function (id) { return d.getElementById(id); };
  var ccEl = $('wa-cc'), numEl = $('wa-number'), msgEl = $('wa-msg'), noNumEl = $('wa-nonum');
  var out = $('wa-result'), copyBtn = $('wa-copy'), openA = $('wa-open');
  var countEl = $('wa-msg-count'), msgsEl = $('wa-msgs'), liveEl = $('wa-live');
  var MAX = parseInt(msgEl.getAttribute('maxlength'), 10) || 1000;

  var digits = function (s) { return String(s || '').replace(/\D+/g, ''); };

  /* Returns { link, msgs, summary } for the current inputs. */
  function build() {
    var msgs = [];
    var text = T.wellFormed(msgEl.value).replace(/^\s+|\s+$/g, '');
    var query = text ? '?text=' + encodeURIComponent(text) : '';

    if (noNumEl.checked) {
      if (!text) {
        return { link: '', msgs: [{ kind: 'err', field: msgEl, text: 'A link without a number needs a message. Type one above.' }], summary: 'Add a message to build the link.' };
      }
      msgs.push({ kind: 'ok', text: 'Link without a number: WhatsApp will ask the person to choose a contact.' });
      return { link: 'https://wa.me/' + query, msgs: msgs, summary: 'Link ready.' };
    }

    var rawNum = numEl.value.trim();
    var cc = digits(ccEl.value);
    var num = digits(rawNum);

    if (!num) {
      return { link: '', msgs: [], summary: '' };
    }

    // A number typed with + or 00 already carries its country code.
    var full, india = false;
    if (/^(\+|00)/.test(rawNum)) {
      full = rawNum.charAt(0) === '+' ? num : num.replace(/^00/, '');
      msgs.push({ kind: 'info', text: 'Your number already starts with a country code, so the country code box is ignored.' });
      cc = '';
      if (full.indexOf('91') === 0) {
        // +91 0XXXXX XXXXX: drop the trunk 0 after the country code too.
        india = true;
        num = full.slice(2);
        var nat = num.replace(/^0+/, '');
        if (nat !== num) {
          msgs.push({ kind: 'info', text: 'Removed the 0 after +91. International links never include it.' });
          num = nat;
        }
        full = '91' + num;
      }
    } else {
      if (!cc) {
        return { link: '', msgs: [{ kind: 'err', field: ccEl, text: 'Enter a country code. For India it is 91.' }], summary: 'Enter a country code.' };
      }
      if (cc.length > 3) {
        return { link: '', msgs: [{ kind: 'err', field: ccEl, text: 'Country codes have one to three digits. Check the country code box.' }], summary: 'Check the country code.' };
      }
      var stripped = num.replace(/^0+/, '');
      if (stripped !== num) {
        msgs.push({ kind: 'info', text: 'Removed the leading 0. International links never include it.' });
        num = stripped;
      }
      if (cc === '91' && num.length === 12 && num.indexOf('91') === 0) {
        num = num.slice(2);
        msgs.push({ kind: 'info', text: 'Your number already started with 91, so it was not added twice.' });
      } else if (cc !== '91' && num.indexOf(cc) === 0 && num.length > cc.length + 7) {
        msgs.push({ kind: 'warn', text: 'Your number starts with the country code. If you typed the code twice, remove it from the number box.' });
      }
      full = cc + num;
      india = cc === '91';
    }

    // Checks
    if (india) {
      var national = num;
      if (national.length !== 10) {
        msgs.push({ kind: 'err', field: numEl, text: 'An Indian number should have 10 digits after 91. This one has ' + national.length + '.' });
        return { link: '', msgs: msgs, summary: 'Check the number: an Indian number has 10 digits.' };
      }
      if (/^[6-9]/.test(national)) {
        msgs.push({ kind: 'ok', text: 'This looks like an Indian mobile number. Test the link to be sure it opens your chat.' });
      } else {
        msgs.push({ kind: 'warn', text: 'This does not look like an Indian mobile number. Check that WhatsApp is set up on it before you share the link.' });
      }
    } else if (full.length < 8) {
      msgs.push({ kind: 'err', field: numEl, text: 'That number looks too short. Check the country code and the number.' });
      return { link: '', msgs: msgs, summary: 'The number looks too short.' };
    } else if (full.length > 15) {
      msgs.push({ kind: 'err', field: numEl, text: 'That number looks too long. Check the country code and the number.' });
      return { link: '', msgs: msgs, summary: 'The number looks too long.' };
    } else {
      msgs.push({ kind: 'ok', text: 'The number format looks right. Test the link to be sure it opens your chat.' });
    }

    if (text.length > 300) {
      msgs.push({ kind: 'warn', text: 'Long opening messages are hard to read on a phone. One or two lines is usually enough.' });
    }
    return { link: 'https://wa.me/' + full + query, msgs: msgs, summary: 'Link ready.' };
  }

  var announce = T.debounce(function (r) {
    T.renderMsgs(msgsEl, r.msgs);
    liveEl.textContent = r.summary;
  }, 450);

  function update() {
    var off = noNumEl.checked;
    ccEl.disabled = off;
    numEl.disabled = off;
    countEl.textContent = msgEl.value.length + ' / ' + MAX + ' characters';

    var r;
    try { r = build(); } catch (e) {
      r = { link: '', msgs: [{ kind: 'err', field: msgEl, text: 'Something in the message could not be put in a link. Remove any broken emoji and try again.' }], summary: 'The link could not be built.' };
    }
    out.value = r.link;
    T.setEnabled(copyBtn, !!r.link);
    T.setEnabled(openA, !!r.link);
    announce(r);
  }

  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('submit', function (e) { e.preventDefault(); update(); });
  out.addEventListener('focus', function () { out.select(); });
  // A button, not a link, so analytics outbound-click tracking never sees the
  // number or message in the URL.
  openA.addEventListener('click', function () {
    if (out.value) w.open(out.value, '_blank', 'noopener,noreferrer');
  });
  T.copyButton(copyBtn, function () { return out.value; }, $('wa-copied'), 'whatsapp-link');

  update();
})(window, document);
