/* =============================================================================
   UTM builder (free-tools/utm-builder.html).
   Adds utm_source, utm_medium, utm_campaign, utm_id, utm_term and utm_content to
   a URL, before any #fragment, replacing UTM tags already in it and keeping
   every other parameter as it was. Optional cleaning lowercases values and
   turns spaces and symbols into hyphens. Medium checks follow the GA4 default
   channel group rules. Runs entirely in the browser: nothing sent or stored.
   ============================================================================= */
(function (w, d) {
  'use strict';

  var T = w.ConsumeitTools;
  var form = d.getElementById('utm-form');
  if (!T || !form) return;

  var $ = function (id) { return d.getElementById(id); };
  var urlEl = $('utm-url'), cleanEl = $('utm-clean');
  var out = $('utm-result'), copyBtn = $('utm-copy'), openA = $('utm-open');
  var msgsEl = $('utm-msgs'), liveEl = $('utm-live');

  // Order in the finished link. `req` marks the three Google says to always use.
  var FIELDS = [
    { key: 'utm_source', el: $('utm-source'), label: 'source', req: true },
    { key: 'utm_medium', el: $('utm-medium'), label: 'medium', req: true },
    { key: 'utm_campaign', el: $('utm-campaign'), label: 'campaign', req: true },
    { key: 'utm_id', el: $('utm-id'), label: 'campaign ID' },
    { key: 'utm_term', el: $('utm-term'), label: 'term' },
    { key: 'utm_content', el: $('utm-content'), label: 'content' }
  ];

  var MEDIUM_WORDS = /^(cpc|ppc|cpm|email|e-mail|social|paid|paid_social|paid-social|paidsocial|referral|organic|display|banner|affiliate)$/;
  var SOURCE_WORDS = /^(facebook|fb|instagram|ig|google|youtube|linkedin|whatsapp|twitter|x|newsletter)$/;
  // GA4 default channel group mediums (support.google.com/analytics/answer/9756891)
  var KNOWN_MEDIUM = /^(.*cp.*|ppc|retargeting|paid.*|social|social-network|social-media|sm|social network|social media|email|e-mail|e_mail|e mail|referral|app|link|organic|display|banner|expandable|interstitial|affiliate|audio|sms|.*video.*|.*push|.*mobile.*|.*notification.*)$/i;
  var KEYS = FIELDS.map(function (f) { return f.key; });

  function clean(v) {
    return v.toLowerCase()
      .replace(/\s+/g, '-')
      .replace(/[^a-z0-9._-]+/g, '-')
      .replace(/-{2,}/g, '-')
      .replace(/^[-_.]+|[-_.]+$/g, '');
  }

  function build() {
    var msgs = [];
    var raw = T.wellFormed(urlEl.value).trim();
    var doClean = cleanEl.checked;

    var vals = {};
    var missing = [];
    FIELDS.forEach(function (f) {
      var v = T.wellFormed(f.el.value).trim();
      if (v && doClean) {
        var c = clean(v);
        if (!c) {
          // Nothing left after cleaning (for example a Hindi value): keep it as typed.
          msgs.push({ kind: 'warn', text: f.key + ' has no letters or digits the cleaner can keep, so "' + v + '" was left as typed and will be encoded in the link. Latin letters and digits are easier to read in reports.' });
        } else {
          if (c !== v) msgs.push({ kind: 'info', text: 'Cleaned ' + f.key + ': "' + v + '" became "' + c + '".' });
          v = c;
        }
      } else if (v && /[A-Z]/.test(v)) {
        msgs.push({ kind: 'warn', text: f.key + ' has capital letters. Values are case-sensitive, so "' + v + '" and "' + v.toLowerCase() + '" would count as different values.' });
      }
      if (v && !doClean && /\s/.test(v)) {
        msgs.push({ kind: 'warn', text: f.key + ' contains spaces. They will be encoded as %20, which makes the link long and easy to break.' });
      }
      vals[f.key] = v;
      if (f.req && !v) missing.push(f.key);
    });

    if (!raw) return { link: '', msgs: [], summary: '' };

    // Normalise the URL
    if (!/^[a-z][a-z0-9+.-]*:\/\//i.test(raw)) {
      if (/^[a-z][a-z0-9+.-]*:/i.test(raw) && !/^[^:]+:\d/.test(raw)) {
        return { link: '', msgs: [{ kind: 'err', field: urlEl, text: 'Use a web address that starts with https:// or http://.' }], summary: 'Check the web address.' };
      }
      raw = 'https://' + raw.replace(/^\/+/, '');
      msgs.unshift({ kind: 'info', text: 'Added https:// to the start of your address.' });
    }
    var u;
    try { u = new URL(raw); } catch (e) {
      return { link: '', msgs: [{ kind: 'err', field: urlEl, text: 'That does not look like a full web address. Try something like https://www.example.com/page.' }], summary: 'Check the web address.' };
    }
    if (u.protocol !== 'https:' && u.protocol !== 'http:') {
      return { link: '', msgs: [{ kind: 'err', field: urlEl, text: 'Use a web address that starts with https:// or http://.' }], summary: 'Check the web address.' };
    }
    if (!/\./.test(u.hostname)) {
      msgs.push({ kind: 'warn', text: 'The address has no domain ending such as .com or .in. Check it is complete.' });
    }
    if (/(^|\.)wa\.me$/i.test(u.hostname) || /(^|\.)whatsapp\.com$/i.test(u.hostname)) {
      msgs.push({ kind: 'warn', text: 'This is a WhatsApp link. It opens WhatsApp, not your website, so analytics cannot read UTM tags on it.' });
    }

    // Keep non-UTM parameters exactly as typed; drop old utm_* ones.
    // Only the six keys this tool writes are replaced; other utm_* keys such as
    // utm_source_platform are kept.
    var kept = [], dropped = [];
    u.search.replace(/^\?/, '').split('&').forEach(function (pair) {
      if (!pair) return;
      var k = pair.split('=')[0];
      try { k = decodeURIComponent(k.replace(/\+/g, ' ')); } catch (e) { /* keep raw */ }
      k = k.toLowerCase();
      if (KEYS.indexOf(k) !== -1) { if (dropped.indexOf(k) === -1) dropped.push(k); return; }
      kept.push(pair);
    });
    if (dropped.length) msgs.push({ kind: 'warn', text: 'Your address already had ' + dropped.join(', ') + '. ' + (dropped.length === 1 ? 'It was' : 'They were') + ' replaced with the values above.' });

    if (missing.length) {
      msgs.push({ kind: 'err', field: FIELDS.filter(function (f) { return missing.indexOf(f.key) !== -1; }).map(function (f) { return f.el; }), text: 'Add ' + missing.join(', ') + '. Google recommends all three on every tagged link; without them reports show (not set).' });
    }

    // Field-level checks
    var src = vals.utm_source, med = vals.utm_medium;
    if (src && MEDIUM_WORDS.test(src.toLowerCase())) {
      msgs.push({ kind: 'warn', text: '"' + src + '" looks like a medium. utm_source should say where visitors came from (instagram, google), and utm_medium what kind of link it was (cpc, email).' });
    }
    if (med && SOURCE_WORDS.test(med.toLowerCase())) {
      msgs.push({ kind: 'warn', text: '"' + med + '" looks like a source. Put the platform in utm_source and the link type (cpc, paid_social, social, email) in utm_medium.' });
    } else if (med && med.toLowerCase() === 'social') {
      msgs.push({ kind: 'info', text: 'GA4 counts medium "social" as Organic Social. If this link is in a paid ad, use paid_social or cpc instead.' });
    } else if (med && !KNOWN_MEDIUM.test(med)) {
      msgs.push({ kind: 'warn', text: 'GA4\'s default channel groups may not recognise the medium "' + med + '", so these visits could show as Unassigned. Common choices are cpc, paid_social, social, email and referral.' });
    }

    var add = FIELDS.filter(function (f) { return vals[f.key]; })
      .map(function (f) { return f.key + '=' + encodeURIComponent(vals[f.key]); });
    if (!add.length) {
      return { link: '', msgs: msgs, summary: 'Add a source, medium and campaign.' };
    }

    var base = u.href.split('#')[0].split('?')[0];
    var link = base + '?' + kept.concat(add).join('&') + u.hash;

    if (!missing.length && !msgs.some(function (m) { return m.kind === 'err' || m.kind === 'warn'; })) {
      msgs.push({ kind: 'ok', text: 'Looks good. Open the link once to check the page loads.' });
    }
    return { link: missing.length ? '' : link, msgs: msgs, summary: missing.length ? 'Add ' + missing.join(', ') + '.' : 'Link ready.' };
  }

  var announce = T.debounce(function (r) {
    T.renderMsgs(msgsEl, r.msgs);
    liveEl.textContent = r.summary;
  }, 450);

  function update() {
    var r;
    try { r = build(); } catch (e) {
      r = { link: '', msgs: [{ kind: 'err', text: 'One of the values could not be put in a link. Remove any broken characters and try again.' }], summary: 'The link could not be built.' };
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
  // A button, not a link, so analytics outbound-click tracking never sees the URL.
  openA.addEventListener('click', function () {
    if (out.value) w.open(out.value, '_blank', 'noopener,noreferrer');
  });
  T.copyButton(copyBtn, function () { return out.value; }, $('utm-copied'), 'utm-builder');

  update();
})(window, document);
