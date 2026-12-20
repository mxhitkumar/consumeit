/* Consumeit site search. No network; typed text is never logged or sent. */
((w, d) => {
'use strict';
const GR = { S: 'Services', I: 'Industries', L: 'Learn', C: 'Company', H: 'Help', G: 'Legal' },
 TAG = { p: 'price', l: 'learn', c: 'contact', g: 'legal' };
/* page | title | blurb | group | keywords | tag (s/ = services, l/ = locations) */
const DATA = [
'service|Digital marketing services|Every service in plain words, and how to pick one.|S|menu,everything,all services,services,digital marketing agency,agency',
'service#not-sure|Not sure what you need?|Tell us your goal. We suggest a step.|S|confused,where to start,advice',
's/branding-design|Branding, video and design|Reels, edits, thumbnails, logos and brand message.|S|video editing,thumbnail,logo,poster,branding,graphic design,reels',
's/digital-marketing|Social media marketing and ads|Posting, a growth plan and ads on Facebook, Instagram and Google.|S|social media,social media marketing,instagram,instagram page,page management,manage my page,social media management,facebook,meta ads,google ads,marketing,followers,grow',
's/web-development|Website design and development|A clear website that works on a phone, plus enquiry pages.|S|web design,website design,website development,landing page,wordpress,redesign',
's/web-development|Online shops: ask us first|Online shops are not listed. Ask us first.|S|ecommerce,e commerce,online shop,online store,shopify,cart,sell online',
's/seo|SEO services|Help people find you on Google, with no ranking promises.|S|seo,search engine optimisation,search engine optimization,first page,keywords,local,near me,google ranking',
's/ai-automation|AI automation for marketing|AI as a quick helper for content and marketing, with people in charge.|S|ai,chatgpt,chatbot,bot,automation',
'contact|Apps: tell us your idea|We have built apps too. Tell us what you need first.|H|app,mobile app,android,ios,iphone,software|c',
'industries|Industries we cover|Coaching, schools, clinics, shops, real estate, restaurants, D2C and CA firms.|I|industries,who do you help,which industries,sectors,niche',
'industries/coaching-institutes|Coaching institutes|Admissions marketing within the CCPA coaching rules.|I|coaching,coaching institute,coaching centre,tuition,institute,jee,neet,htet,hssc,cet,admissions,batch,ccpa,college,teacher,tutor,student',
'industries/schools|Schools|Admission-season content and parent-friendly websites.|I|school,schools,school admission,admissions,cbse,hbse,principal,nursery,private school,school website,parents',
'industries/clinics|Clinics and doctors|Google listings and patient education, within NMC rules.|I|doctor,clinic,hospital,dentist,dental,medical,health,physio,healthcare,nmc,patients',
'industries/local-retail|Local shops and retail|Google Maps, WhatsApp catalogue and festive Reels.|I|shop,local shop,store,retail,local business,boutique,jeweller,sweets,electronics,near me,whatsapp catalogue,diwali,small business,salon,gym',
'industries/real-estate|Real estate in Gurugram|Site-visit leads and RERA-compliant ads.|I|real estate,property,builder,developer,broker,channel partner,plots,flats,rera,hrera,site visit,gurugram,sonipat',
'industries#not-listed|Startups, finance and other businesses|Not on the list? We say honestly if we fit. No promised returns.|I|startup,founder,professional,trading,forex,stocks,share market,finance,investing,crypto,other industries',
'|Consumeit home|What we do and who we help.|C|home,homepage',
'#services|What we can do for you|A quick tour of how we help.|S|tour',
'#how-it-works|How it works, in short|Four steps: talk, plan, make, check.|C|steps,what happens next',
'#program|The program, in short|A short look at the live program.|L|program,creator|l',
'#faq|Quick answers|Short answers to what people ask first.|H|questions,faq',
'content-creation|Content creation course online|A live Google Meet program to start creating content. $149.|L|learn,teach,content creation,creator,youtuber,influencer,camera,microphone,149|l',
'content-creation#learn|What you learn|Twelve topics: gear, making content, smart choices.|L|syllabus,curriculum,gear,lighting,scripts|l',
'content-creation#join|How to join|Three easy steps: message us, get details, decide.|L|join,enroll,sign up,register,apply,who is it for|l',
'pricing|Digital marketing pricing in India|How we quote, what changes the price, and a written quote before you pay.|H|cost,how much,per month,monthly plan,retainer,quote,price list|p',
'pricing#ways|Starter plans and ways of working|Two starter plans with a fixed scope, or work quoted for you.|H|starter plan,starter plans,package,packages,fixed price,business owner plan,creator plan|p',
'pricing#separate|Ad budget and tools|Ad spend goes to the ad platform. Our fee is separate.|H|ad budget,ad spend,tools,hidden costs,extra charges,gst|p',
'pricing#before-you-pay|Before you pay|What you get in writing first. Ask us how to pay.|H|pay,dollars,usd,rupees,inr,invoice,bank,paypal,upi|p',
'about|About Consumeit: founder and story|Who we are, the founder, our story and the key facts.|C|about us,who are you,team,company,story,founded,facts,at a glance',
'about#founder|Rohit Mudgil, founder|Founder and CEO, 5+ years in content creation and strategy.|C|founder,rohit,rohit mudgil,ceo,owner,who runs',
'contact|Contact Consumeit|Send a message or email us. We reply by email.|C|contact,email,hire,get in touch,get started,support,address,form,meeting|c',
'faq|Digital marketing FAQs|Straight answers about cost, ads, websites and working with us.|H|faq,questions,help,doubts,seo,ai,gst,revisions,nda,lock in,notice period',
'faq#money|Cost, ads and results|How cost is decided and what we promise.|H|guarantee,results,roi,promise,how soon|p',
'faq#hiring|Agency, freelancer or in-house?|Choosing an agency, contracts and who owns the work.|H|agency vs freelancer,freelancer,in house,choose an agency,contract,lock in,ownership,who owns',
'l/global|Outsource digital marketing to India|Agreed call times, shared files and written quotes for clients abroad.|C|outsource,outsourcing,abroad,time zone,usa,america,united states,uk,britain,england,london,australia,canada,uae,dubai,europe,remote,nri,office',
'l/india|Digital marketing in Delhi NCR and India|An agency in Delhi NCR working with businesses across India.|C|delhi ncr,ncr,delhi,new delhi,gurugram,gurgaon,noida,faridabad,ghaziabad,sonipat,local,online meetings,google business profile,india,indian,hindi,hinglish,coaching,schools,clinics,shops,restaurants,ca firms',
'blog|Digital marketing blog|Plain-English guides for Indian businesses.|L|blog,guides,articles,read,tips',
'blog/how-to-choose-digital-marketing-agency-india|How to choose a digital marketing agency in India|Costs, agency vs freelancer, questions to ask and red flags.|L|choose an agency,hire an agency,best agency,compare agencies,agency checklist,roi,questions to ask',
'blog/how-to-choose-digital-marketing-agency-india#red-flags|Agency red flags|Warning signs to look for before you hire a marketing agency.|L|red flags,warning signs,scam,fake followers,guaranteed ranking',
'privacy|Privacy Policy|What we collect, why, and your choices.|G|privacy,gdpr,delete my data,erase,rights,unsubscribe|g',
'privacy#cookies|Cookies and analytics|No cookies of our own. Analytics only if you say yes.|G|analytics,consent,opt out|g',
'terms|Terms of Service|The rules for this site and working with us.|G|terms,terms of service,terms and conditions,conditions,agreement,contract,tos|g',
'terms#cancellation|Cancellation and refunds|What happens if you stop, and how refunds work.|G|stop,end contract,money back,notice period|g',
'terms#ownership|Who owns the work|Deliverables are yours on full payment.|G|copyright,license,source files|g',
'blog/how-long-does-seo-take|How long does SEO take?|An honest SEO timeline: what Google says, milestones and monthly checks.|L|how long seo,seo timeline,seo results,how long to rank,search console,seo time',
'blog/agency-vs-freelancer-vs-in-house|Agency vs freelancer vs in-house|Full cost, skills, continuity and the hybrid model compared honestly.|L|agency vs freelancer,freelancer,in-house,hire marketer,outsource marketing,hybrid team',
'blog/google-business-profile-guide-india|Google Business Profile guide for India|Service areas, categories, photos, reviews and NAP consistency.|L|google business profile,gbp,google maps,local seo,reviews,service area,nap,my business',
'blog/meta-ads-budget-india|How much to spend on Meta ads in India|Minimum budget, learning phase, daily budget maths and fee vs ad spend.|L|facebook ads budget,instagram ads cost,meta ads minimum budget,ad spend,learning phase,boost post,ads fee',
'blog/website-cost-india|Website cost in India for small businesses|Cost drivers, domain, hosting, upkeep and who should own the domain.|L|website cost,website price,website development cost,domain,hosting,maintenance,website quote',
'blog/social-media-marketing-cost-india|Social media marketing package prices in India|What drives the price, what is extra and how to compare quotes.|L|social media package,smm price,social media management cost,instagram management charges,monthly package,quote',
'blog/reels-plan-local-business|30-day Reels plan for local businesses|30 Reels ideas, phone filming tips, Hinglish hooks and how to measure saves and DMs.|L|reels ideas,instagram reels,small business reels,reels plan,hinglish hooks,content calendar,saves,shares',
'blog/advertising-rules-coaching-clinics-india|Advertising rules for coaching institutes and clinics|What the CCPA 2024 coaching guidelines and NMC 2026 rules allow in ads and posts.|L|ccpa coaching guidelines,coaching ads,toppers consent,nmc advertising,can doctors advertise,instagram doctors,clinic marketing rules,asci influencer',
'industries/restaurants|Restaurants and cafes|Maps, Zomato and Swiggy listings and dish Reels, within FSSAI rules.|I|restaurant,cafe,food,cloud kitchen,dhaba,sweet shop,bakery,zomato,swiggy,fssai,menu',
'industries/d2c-brands|D2C brands|Creative testing, labelled creator content and marketplace listings.|I|d2c,dtc,ecommerce,e-commerce,online brand,shopify,amazon,flipkart,marketplace,meta ads,ugc,influencer',
'industries/ca-firms|CA firms|Educational content and LinkedIn for chartered accountants, within ICAI rules.|I|ca,chartered accountant,ca firm,accountant,tax consultant,icai,gst,itr,audit firm',
'free-tools|Free marketing tools|WhatsApp link, ad budget + GST calculator and UTM builder. Free, in your browser.|L|free tools,tools,calculator,generator,free|l',
'free-tools/whatsapp-link-generator|WhatsApp link generator|Make a wa.me chat link with a pre-filled message.|L|whatsapp,wa.me,whatsapp link,click to chat,chat link,whatsapp button|l',
'free-tools/ad-budget-gst-calculator|Ad budget and GST calculator|Monthly ad cost with agency fee, GST and daily budget.|L|ad budget,budget calculator,gst,gst calculator,ad spend,daily budget,cost per lead,cpl|l',
'free-tools/utm-builder|UTM builder for campaign links|Tag ad, email and post links for Google Analytics 4.|L|utm,utm builder,campaign url,tracking link,google analytics,ga4,utm_source|l',
'glossary|Digital marketing glossary|78 marketing terms in plain English, from SEO and ROAS to RERA.|L|glossary,jargon,meaning,definition,what is seo,what is roas,cpc,cpm,cpl,ctr,utm,pixel,gbp,aeo,asci',
'how-we-work|How we work|Talk, plan, make, check, with a sample scope, calendar and report.|C|process,how it works,steps,sample report,monthly report,deliverables,content calendar,ownership,handover,tools,how long',
'how-we-work#sample-report|Sample monthly report|What our monthly report looks like, with made-up numbers.|C|report,reporting,kpi,metrics,cost per lead',
'how-we-work#sample-scope|Sample written scope|A one-page scope with made-up details, so you know what a quote covers.|C|scope,proposal,written quote,deliverables|p',
'service#compare|How our services compare|What you get from each service and the first deliverable.|S|compare services,which service,first deliverable',
'#which-service|Which service fits which goal?|Match your goal to a service in one table.|S|goal,which service,what do i need',
'about#editorial-policy|How we handle facts|Our editorial policy: sources, examples and no invented numbers.|C|editorial policy,fact check,sources,accuracy',
'l/india#hinglish|Hinglish FAQ|Common questions answered in Hinglish.|C|hinglish,hindi,sawal,jawab',
'blog/seo-cost-india|SEO cost in India|What a monthly SEO fee pays for, how to read an SEO quote and red flags.|L|seo cost,seo price,seo packages,monthly seo,seo charges,seo quote,local seo cost,seo retainer',
'blog/do-you-need-a-website-instagram|Do you need a website if you are on Instagram?|What a site does that a profile cannot, and when a profile is enough for now.|L|website or instagram,instagram enough,need a website,instagram only business,website vs instagram,link in bio,one page website',
'blog/ai-marketing-without-sounding-generic|Using AI for marketing without sounding generic|What Google says about AI content, what to check, what to keep private and AI labels.|L|ai content,ai marketing,chatgpt captions,ai seo,is ai content bad for seo,ai tools small business,ai label,made with ai,ai info'
];
const STOP = new Set('a an the and or but if so to of in on at by for with from as is are was were be do does can could would should will have i me my we us our you your it this that what which who when where why how about some any someone want wants need needs like looking help get make please just much tell show give find know'.split(' '));
/* synonym groups; "tag:" also sets the intent */
const SYN = [
'video reel short clip film footage youtube tiktok vlog',
'ad advert advertise advertising promote promotion ppc',
'website site webpage web landing',
'price:cost price fee charge rate quote pricing budget cheap expensive afford pay payment dollar rupee currency invoice money',
'learn:learn course class lesson train training teach tutorial study workshop mentor program programme beginner',
'contact:contact reach email mail message talk call hire phone whatsapp book meeting speak enquiry inquiry',
'google search seo rank ranking',
'refund cancel cancellation',
'legal:privacy data cookie gdpr tracking terms legal policy conditions',
'abroad overseas international global foreign worldwide country',
'ai chatbot gpt chatgpt automation bot',
'blog article guide'
];
const POP = [0,2,4,9,24,21], /* entries shown when nothing matches */
 CHIPS = ['video editing', 'website cost', 'Facebook ads', 'coaching institute', 'learn content creation'];

const norm = s => String(s || '').toLowerCase().normalize('NFD').replace(/['\u2019\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, ' ').trim().replace(/\bhow much\b/, 'cost');
const stem = t => {
 if (t.length > 2) t = t.replace(/ies$/, 'i').replace(/([^su])s$/, '$1');
 if (t.length > 5) t = t.replace(/ing$/, '');
 if (t.length > 4) t = t.replace(/(ed|er)$/, '');
 if (t.length > 3) t = t.replace(/([b-df-hj-np-tv-z])\1$/, '$1').replace(/e$/, '').replace(/y$/, 'i');
 return t;
};
const toks = s => {
 const a = norm(s).split(' ').filter(Boolean), f = a.filter(x => !STOP.has(x));
 return (f.length ? f : a).map(r => [r, stem(r)]);
};
const lev = (a, b) => {
 let r = [...Array(b.length + 1).keys()];
 for (let i = 1; i <= a.length; i++) {
  const n = [i];
  for (let j = 1; j <= b.length; j++) n[j] = Math.min(r[j] + 1, n[j - 1] + 1, r[j - 1] + (a[i - 1] !== b[j - 1]));
  r = n;
 }
 return r[b.length];
};

const DF = {}, SM = {}, IT = {}, E = [];
SYN.forEach(g => {
 const tag = /^(\w+):/.exec(g), st = g.replace(/^\w+:/, '').split(' ').map(stem);
 st.forEach(s => { SM[s] = (SM[s] || []).concat(st.filter(x => x !== s)); if (tag) IT[s] = tag[1]; });
});
DATA.forEach((line, i) => {
 const p = line.split('|'), u = p[0].replace(/^s\//, 'services/').replace(/^l\//, 'locations/'),
  e = { url: '/' + u.replace(/^([^#]*[a-z])(#|$)/, '$1.html$2'), title: p[1], blurb: p[2], group: GR[p[3]], tag: TAG[p[5]], i };
 e.t = toks(p[1]).map(x => x[1]);
 e.b = toks(p[2]).map(x => x[1]);
 e.ph = p[4].split(',').map(k => toks(k).map(x => x[1]));
 e.k = [].concat(...e.ph);
 new Set([...e.t, ...e.k, ...e.b]).forEach(s => { DF[s] = (DF[s] || 0) + 1; });
 E.push(e);
});
const idf = s => 1 + Math.log(E.length / (DF[s] || 1)) / 2;

/* strength: exact 1, prefix .6, typo .5 */
const best = (list, q, mult) => {
 let b = 0;
 for (const t of list) {
  let f = 0;
  if (t === q.s) f = 1;
  else if (!q.x) {
   if (q.last && q.r.length > 1 && (t.startsWith(q.s) || t.startsWith(q.r))) f = 0.6;
   else if (q.r.length > 4 && t.length > 3 && t[0] === q.s[0]) {
    const dd = q.r.length > 7 ? 2 : 1;
    if (lev(t, q.s) <= dd) f = 0.5;
   }
  }
  b = Math.max(b, f * mult * idf(t));
 }
 return b;
};

const search = query => {
 const raw = toks(query).filter((x, i, a) => a.findIndex(y => y[1] === x[1]) === i), qs = [], seen = new Set(), intents = {}, out = [];
 raw.forEach(([r, s], i) => {
  seen.add(s);
  qs.push({ s, r, w: 1, last: i === raw.length - 1, o: i });
  if (IT[s]) intents[IT[s]] = 1;
 });
 const qn = qs.length, qstr = ' ' + raw.map(x => x[1]).join(' ') + ' ';
 raw.forEach(([, s], i) => (SM[s] || []).forEach(x => {
  if (!seen.has(x)) { seen.add(x); qs.push({ s: x, r: x, w: 0.5, x: 1, o: i }); }
 }));
 E.forEach(e => {
  let sc = 0;
  const cov = new Set();
  qs.forEach(q => {
   const tot = best(e.t, q, 6) + best(e.k, q, 4) + best(e.b, q, 1.5);
   if (tot) { sc += tot * q.w; cov.add(q.o); }
  });
  if (!sc) return;
  e.ph.forEach(p => { if (p.length > 1 && qstr.includes(' ' + p.join(' ') + ' ')) sc += 5 + 2 * p.length; });
  sc *= 0.6 + 0.4 * cov.size / qn;
  const nt = norm(e.title);
  if (raw.length && raw.every(([, s]) => nt.includes(s))) sc += 6; /* the page is literally named by the query */
  if (intents[e.tag]) sc += 3;
  if (e.url.includes('#')) sc *= 0.85;
  if (sc >= 2.4) out.push({ e, score: sc });
 });
 out.sort((a, b) => b.score - a.score || a.e.i - b.e.i);
 const urls = new Set();
 return out.filter(({ e, score }) => score > out[0].score / 6 && !urls.has(e.url) && urls.add(e.url)).slice(0, 6)
  .map(({ e, score }) => ({ url: e.url, title: e.title, blurb: e.blurb, group: e.group, score: Math.round(score * 100) / 100 }));
};

/* UI: markup is built from our own strings only, never typed text.
 bind() wires a box with input, ul, .s-status, .s-extra (overlay and 404). */
const bind = (box, onGo) => {
 const $ = s => box.querySelector(s), input = $('input'), ul = $('ul'), st = $('.s-status'), ex = $('.s-extra');
 let timer;
 const paint = () => {
  const q = input.value;
  let r = search(q);
  const none = !r.length;
  if (!norm(q)) {
   ul.innerHTML = ''; st.textContent = '';
   ex.innerHTML = '<p class="s-try">Try:</p><div class="s-chips">' + CHIPS.map(c => `<button type="button" class="s-chip">${c}</button>`).join('') + '</div>';
   return;
  }
  if (none) r = E.filter(e => POP.includes(e.i)).slice(0, 5);
  st.textContent = none ? 'No close match. Press Enter and we will take you to the contact page, or pick a popular page.' : r.length + (r.length === 1 ? ' result' : ' results');
  ul.innerHTML = r.map((x, i) => `<li><a class="sr${i || none ? '' : ' is-top'}" href="${x.url}"><i>${x.group}</i><b>${x.title}</b><small>${x.blurb}</small></a></li>`).join('');
  ex.innerHTML = none ? '<a class="s-ask" href="/contact.html">Not finding it? Tell us what you need</a>' : '';
 };
 box.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(paint, 80); });
 box.addEventListener('click', e => {
  const c = e.target;
  if (c.className === 's-chip') { input.value = c.textContent; paint(); input.focus(); }
  else if (onGo && c.closest('a')) onGo();
 });
 box.addEventListener('keydown', e => {
  const k = e.key, f = [input, ...ul.querySelectorAll('a')], i = f.indexOf(d.activeElement);
  if (k === 'Enter' && i === 0) {
   e.preventDefault(); clearTimeout(timer); paint();
   /* Simple rule: a match goes to its page; no match goes to the contact page. */
   if (!norm(input.value)) return;
   const hit = search(input.value);
   if (onGo) onGo();
   w.location.href = hit.length ? hit[0].url : '/contact.html';
  } else if ((k === 'ArrowDown' || k === 'ArrowUp') && i > -1) {
   e.preventDefault();
   (f[i + (k === 'ArrowDown' ? 1 : -1)] || f[i]).focus();
  }
 });
 paint();
 return { input, paint };
};

let root, ui, opener, isOpen = false;
const close = restore => {
 if (!isOpen) return;
 isOpen = false;
 root.classList.remove('is-open'); root.hidden = true;
 d.documentElement.classList.remove('search-open');
 if (restore !== false && opener) opener.focus();
};
const open = from => {
 if (isOpen || !root) return;
 let a = d.activeElement;
 if (a.closest('.drawer')) { d.querySelector('.drawer [data-drawer="close"]').click(); a = d.querySelector('.nav__actions [data-drawer="open"]'); }
 opener = a === d.body ? from : a;
 root.hidden = false;
 void root.offsetWidth;
 root.classList.add('is-open');
 d.documentElement.classList.add('search-open');
 isOpen = true;
 ui.input.value = ''; ui.paint(); ui.input.focus();
};
const init = () => {
 root = d.getElementById('site-search');
 if (root) {
  const panel = root.querySelector('.s-panel');
  ui = bind(panel, () => close(false));
  root.addEventListener('click', e => { if (/^s-(scrim|close)$/.test(e.target.className)) close(true); });
  root.querySelector('form').addEventListener('submit', e => {
   e.preventDefault();
   if (!norm(ui.input.value)) return;
   const hit = search(ui.input.value);
   close(false);
   w.location.href = hit.length ? hit[0].url : '/contact.html';
  });
  root.addEventListener('keydown', e => {
   if (e.key === 'Escape') { e.preventDefault(); close(true); }
   if (e.key !== 'Tab') return;
   const f = [...panel.querySelectorAll('a, button, input')], i = f.indexOf(d.activeElement);
   if (e.shiftKey ? i < 1 : i === f.length - 1) { e.preventDefault(); f[e.shiftKey ? f.length - 1 : 0].focus(); }
  });
 }
 d.addEventListener('click', e => {
  const t = root && e.target.closest && e.target.closest('.search-btn, [data-search-open]');
  if (!t || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
  e.preventDefault(); open(t);
 });
 d.addEventListener('keydown', e => {
  const mod = e.metaKey || e.ctrlKey, typing = e.target.closest && e.target.closest('input,textarea,select,[contenteditable]');
  if (root && !isOpen && !e.altKey && ((mod && e.key.toLowerCase() === 'k') || (e.key === '/' && !mod && !typing))) {
   e.preventDefault(); open();
  }
 });
 const f = d.querySelector('[data-search-inline]');
 if (f) { f.hidden = false; bind(f, null); }
};
w.ConsumeITSearch = { search, open, close: () => close(true) };
if (d && d.addEventListener) {
 if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', init); else init();
}
})(typeof window !== 'undefined' ? window : this, typeof document !== 'undefined' ? document : null);
