/* =============================================================================
   Ad budget and GST calculator (free-tools/ad-budget-gst-calculator.html).
   total = spend + GST on spend (optional) + fee + GST on fee (default on) + other
   daily = spend / days (before GST). The cost-per-lead figure is labelled as a
   hypothetical: plain arithmetic on the user's own number, never a forecast.
   Runs entirely in the browser: no network requests, nothing stored.
   ============================================================================= */
(function (w, d) {
  'use strict';

  var T = w.ConsumeitTools;
  var form = d.getElementById('ab-form');
  if (!T || !form) return;

  var $ = function (id) { return d.getElementById(id); };
  var el = {
    spend: $('ab-spend'), fee: $('ab-fee'), feeLabel: $('ab-fee-label'), feeHint: $('ab-fee-hint'),
    pct: $('ab-type-pct'), gst: $('ab-gst'), gstFee: $('ab-gst-fee'), gstSpend: $('ab-gst-spend'),
    other: $('ab-other'), days: $('ab-days'), cpl: $('ab-cpl'),
    total: $('ab-total'), daily: $('ab-daily'),
    rSpend: $('ab-r-spend'), rGstSpend: $('ab-r-gst-spend'), rowGstSpend: $('ab-row-gst-spend'),
    rFee: $('ab-r-fee'), rFeeLabel: $('ab-r-fee-label'), rGstFee: $('ab-r-gst-fee'), rowGstFee: $('ab-row-gst-fee'),
    rOther: $('ab-r-other'), rTotal: $('ab-r-total'),
    hypo: $('ab-hypo'), hypoText: $('ab-hypo-text'),
    copy: $('ab-copy'), msgs: $('ab-msgs'), live: $('ab-live')
  };

  var fmt;
  try {
    fmt = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });
  } catch (e) {
    fmt = { format: function (n) { return '₹' + Math.round(n); } };
  }
  var money = function (n) { return fmt.format(Math.round(n)); };

  /* Parse "30,000", "₹ 30000", "18%" -> number; blank -> null; junk -> NaN */
  function num(input) {
    var s = String(input.value || '').replace(/[,\s₹%]/g, '');
    if (!s) return null;
    return /^(\d+\.?\d*|\.\d+)$/.test(s) ? parseFloat(s) : NaN;
  }

  var last = null;

  function calc() {
    var msgs = [];
    var bad = function (name, field, eg) { msgs.push({ kind: 'err', field: field, text: 'Check the ' + name + ': use numbers only, such as ' + (eg || '30000') + '.' }); };

    var spend = num(el.spend), fee = num(el.fee), rate = num(el.gst), other = num(el.other),
        days = num(el.days), cpl = num(el.cpl);
    var isPct = el.pct.checked;

    if (isNaN(spend)) { bad('ad spend', el.spend); spend = 0; }
    if (isNaN(fee)) { bad('agency fee', el.fee); fee = 0; }
    var rateBad = isNaN(rate);
    if (rateBad) { bad('GST rate', el.gst, '18'); rate = 0; }
    if (isNaN(other)) { bad('other costs', el.other); other = 0; }
    if (isNaN(cpl)) { bad('cost per lead', el.cpl); cpl = null; }
    if (isNaN(days)) { bad('number of days', el.days, '30'); days = null; }
    spend = spend || 0; fee = fee || 0; other = other || 0;
    rate = rate === null ? 0 : rate;

    if (!rateBad && !rate && (el.gstFee.checked || el.gstSpend.checked)) {
      msgs.push({ kind: 'warn', text: 'The GST rate is empty or 0, so no GST is added. Enter the rate on your invoices, or untick the GST boxes.' });
    }
    if (rate > 40) msgs.push({ kind: 'warn', text: 'A GST rate above 40% is unusual. Check the rate on your invoices.' });
    if (isPct && fee > 100) msgs.push({ kind: 'warn', text: 'The agency fee is more than 100% of ad spend. Check that you chose the right fee type.' });

    var feeAmt = isPct ? spend * fee / 100 : fee;
    var gstSpend = el.gstSpend.checked ? spend * rate / 100 : 0;
    var gstFee = el.gstFee.checked ? feeAmt * rate / 100 : 0;
    var total = spend + gstSpend + feeAmt + gstFee + other;

    if (days !== null && (days < 1 || days > 31 || Math.floor(days) !== days)) {
      msgs.push({ kind: 'warn', text: 'Days should be a whole number from 1 to 31. Using 30 for now.' });
      days = 30;
    }
    days = days || 30;
    var daily = spend / days;

    var hypo = null;
    if (cpl && cpl > 0 && spend > 0) {
      var leads = Math.floor(spend / cpl);
      hypo = { cpl: cpl, leads: leads, allIn: leads > 0 ? total / leads : null };
    } else if (cpl === 0) {
      msgs.push({ kind: 'warn', text: 'A cost per lead of ₹0 cannot be used. Leave it blank or enter an amount.' });
    }

    if (!spend && !feeAmt && !other) {
      return { empty: true, msgs: msgs };
    }
    return {
      spend: spend, gstSpend: gstSpend, fee: feeAmt, feePct: isPct ? fee : null, gstFee: gstFee,
      other: other, total: total, days: days, daily: daily, rate: rate, hypo: hypo, msgs: msgs
    };
  }

  function summaryText(r) {
    var lines = [
      'Monthly ad cost (Consumeit ad budget calculator)',
      'Ad spend: ' + money(r.spend)
    ];
    if (el.gstSpend.checked) lines.push('GST on ad spend (' + r.rate + '%): ' + money(r.gstSpend));
    lines.push('Agency fee' + (r.feePct !== null ? ' (' + r.feePct + '% of ad spend)' : '') + ': ' + money(r.fee));
    if (el.gstFee.checked) lines.push('GST on agency fee (' + r.rate + '%): ' + money(r.gstFee));
    lines.push('Other costs: ' + money(r.other));
    lines.push('Total per month: ' + money(r.total));
    lines.push('Daily ad spend over ' + r.days + ' days: ' + money(r.daily));
    if (r.hypo) {
      lines.push('Hypothetical, not a forecast: at ' + money(r.hypo.cpl) + ' per lead, about ' + r.hypo.leads + ' leads' +
        (r.hypo.allIn ? '; all-in cost per lead ' + money(r.hypo.allIn) : '') + '.');
    }
    lines.push('GST treatment depends on registration and invoicing. Confirm with your accountant.');
    return lines.join('\n');
  }

  var announce = T.debounce(function (r) {
    T.renderMsgs(el.msgs, r.msgs);
    el.live.textContent = r.empty ? '' :
      'Total monthly cost ' + money(r.total) + '. Daily ad spend ' + money(r.daily) + '.';
  }, 500);

  function render() {
    var isPct = el.pct.checked;
    el.feeLabel.textContent = isPct ? 'Agency fee (% of ad spend)' : 'Agency fee (₹ per month)';
    el.fee.placeholder = isPct ? '15' : '15,000';
    el.feeHint.textContent = isPct
      ? 'For example, 15 for 15% of the ad spend. Leave blank or 0 if you run the ads yourself.'
      : 'Leave blank or 0 if you run the ads yourself.';

    var r = calc();
    last = r.empty ? null : r;
    var z = money(0);

    el.rowGstSpend.hidden = !el.gstSpend.checked;
    el.rowGstFee.hidden = !el.gstFee.checked;

    if (r.empty) {
      [el.total, el.daily, el.rSpend, el.rGstSpend, el.rFee, el.rGstFee, el.rOther, el.rTotal]
        .forEach(function (n) { n.textContent = z; });
      el.rFeeLabel.textContent = 'Agency fee';
      el.hypo.hidden = true;
      T.setEnabled(el.copy, false);
      announce(r);
      return;
    }

    el.total.textContent = money(r.total);
    el.daily.textContent = money(r.daily);
    el.rSpend.textContent = money(r.spend);
    el.rGstSpend.textContent = money(r.gstSpend);
    el.rFeeLabel.textContent = r.feePct !== null ? 'Agency fee (' + r.feePct + '% of ad spend)' : 'Agency fee';
    el.rFee.textContent = money(r.fee);
    el.rGstFee.textContent = money(r.gstFee);
    el.rOther.textContent = money(r.other);
    el.rTotal.textContent = money(r.total);

    if (r.hypo) {
      el.hypoText.textContent = r.hypo.leads > 0
        ? 'At ' + money(r.hypo.cpl) + ' per lead, ' + money(r.spend) + ' of ad spend would bring about ' +
          r.hypo.leads + ' lead' + (r.hypo.leads === 1 ? '' : 's') + '. Counting the fee, GST and other costs, that is about ' +
          money(r.hypo.allIn) + ' per lead. This is arithmetic on the number you entered, not a prediction.'
        : 'At ' + money(r.hypo.cpl) + ' per lead, this ad spend would not cover a single lead.';
      el.hypo.hidden = false;
    } else {
      el.hypo.hidden = true;
    }
    T.setEnabled(el.copy, true);
    announce(r);
  }

  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (e) { e.preventDefault(); render(); });
  T.copyButton(el.copy, function () { return last ? summaryText(last) : ''; }, $('ab-copied'), 'ad-budget');

  render();
})(window, document);
