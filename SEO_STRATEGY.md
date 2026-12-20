# Consumeit SEO Strategy (consumeit.in)

- **Prepared:** 2026-12-02
- **Repo:** `/Users/mohit/Code/consumeit`, branch `rohit_branch`. The live `/` ETag matches this branch's `index.html`, so production serves this branch.
- **Stack:** static HTML/CSS/vanilla JS, with shared partials stamped by `tools/stamp.py`. It is deployed on Render (static site) behind Cloudflare.
- **Scope:** an audit, a strategy, and a Phase 2 backlog. Phase 1 changed no site files; this document is the only file written.

**Owner decisions this plan follows:**

1. Programmatic SEO uses `/industries/[industry]` pages, **not** city pages.
2. Target keywords are blended into titles, H1s and FAQs, and the plain, honest voice stays. That means no "Best…", no guarantees, and no invented results.
3. The competitor set is three regional or similar-size agencies around Haryana and Delhi NCR.

**Facts checked against the repo, where the inputs disagreed:**

| Claim | Verified fact |
|---|---|
| Where "Rohtak" appears | Only at `README.md:4` ("based in Rohtak, India") and `assets/js/config.js:22` (`location: 'Rohtak, Haryana, India'`, which nothing reads). It appears on **zero** HTML pages, in no JSON-LD, and **not** in `search.js`. `search.js:32` has `founder,rohit`, which is the founder's first name, not the city. |
| Links to `locations/india.html` | It has **no** inbound HTML links. It appears only in `sitemap.xml:56` and as search entry `l/india` (`search.js:37`). |
| Stale demo and internals live (re-tested 2026-12-02 with `curl`) | These return 200: `/xxxxxxx/`, `/removedthings.html`, `/_partials/header.html`, `/README.md`, `/render.yaml`, `/about`, `/about/`, `/index.html`. These return 404: `/services/`, `/llms.txt`, `/does-not-exist` (a real 404, not a soft 404). `/assets/css/site.css` is served with `cache-control: public, max-age=0, s-maxage=300` and no HSTS or CSP. |
| Python note for `stamp.py` | `README.md:112` already says to use `python3.13`. So the "README should say 3.10+" note is mostly handled. |
| `SKIP_DIRS` | `tools/stamp.py:31` is `{"_partials", "tools", ".git", "xxxxxxx", "node_modules"}`. A new `_templates/` or `_data/` folder must be added to it. |
| Reviewer re-check (2026-12-02) | Titles, description lengths, H1s (19 files, one H1 each, 15 using `<em class="ser">`), main word counts, canonicals/`og:url`, sitemap (16 URLs), robots.txt, inbound links, broken links/fragments (0), JSON-LD (15 byte-identical org blocks; FAQPage text matches visible text), all 55 proposed title/description lengths and the 3 email word counts were re-measured with scripts. Live status codes re-tested with `curl`. Corrected: india overlap (55%, not 28%), service unique-word counts, pricing inbound links, several line numbers. |

Search volumes in this document are **qualitative estimates** (High, Med or Low). No paid keyword tool was used. Validate them in Google Search Console (GSC) or Google Keyword Planner before committing spend.

---

## 0. Executive summary

Consumeit has a **technically clean, honest, fast static site** that **cannot rank for any non-brand commercial query**. These five problems explain why:

- No title, H1 or H2 contains "digital marketing", "agency", "website design" or a city or state name. The only near-misses are the parenthetical "(SEO)" in the `services/seo.html` title and "India" in the `locations/india.html` H1 ("Consumeit in India").
- The city (Rohtak, Haryana) is missing from every page and from the schema.
- The location page is orphaned and thin (234 words, about 55% of them repeated from about and faq).
- Answer engines find no entity-definition sentence and no E-E-A-T proof: no people, no work samples, no NAP (name, address, phone), and a Gmail address.
- The production origin is serving a **stale ThemeForest demo and repo internals with HTTP 200**.

Competitors in Rohtak are weak on hygiene and honesty. The two Rohtak agencies stuff "Best…" claims, have NAP drift and template residue, and Smart Monki duplicates its blog posts across two URL paths. The strongest of the three, Seospidy, does not cover Rohtak. So the local SERP is winnable once the basics are fixed.

### Top 10 priorities

| # | Priority | Issue | Severity | Fix | Effort |
|---|---|---|---|---|---|
| 1 | P0 | Stale ThemeForest demo (`/xxxxxxx/*`, 20 pages), `/removedthings.html` and old theme assets live with 200 and indexable. `robots.txt` no longer blocks them (commit `f99fe08`). | **Critical** | Render "Clear build cache & deploy", confirm branch and publish dir, purge Cloudflare, re-test for 404. If they persist, add a Cloudflare WAF block. Run GSC Removals. Do **not** re-add a robots Disallow. | S (ops) |
| 2 | P0 | Repo internals published (`render.yaml:11 staticPublishPath: .`): `/_partials/*.html` (indexable fragments), `/README.md`, `/render.yaml`, `/tools/stamp.py`, `/.vscode/` | **High** | Move deployable files to `public/` and publish from it, updating `stamp.py` ROOT. Stopgap: Cloudflare WAF block on `/_partials/`, `/tools/`, `/.vscode/` and `.md`/`.py`/`.yaml`. | M |
| 3 | P0 | No commercial keyword in any title or H1, apart from a parenthetical "(SEO)" in the `services/seo.html` title (home is "Consumeit — Let the world consume your brand", 44 chars) | **High** | Keyword-blended titles, descriptions and H1s for all 16 indexable pages (section 2) | S–M |
| 4 | P0 | "Rohtak, Haryana" absent from HTML and schema. `PostalAddress` holds only `addressCountry:"IN"` in 15 copied org blocks. | **High** | Add `addressLocality`, `addressRegion`, `areaServed`, plus an entity sentence in the home eyebrow, the about page and the footer line | S |
| 5 | P0 | `locations/india.html` is orphaned and thin (234 words, about 55% shared with about and faq) | **High** | Footer links to both location pages. Rebuild india as the Rohtak/Haryana/India page (700–1,000 words, NAP, local FAQ). | M |
| 6 | P1 | `render.yaml` headers not applied live (no HSTS/CSP; `/assets/*` at `max-age=0`) | **High** | Connect as a Blueprint, or copy the rules to Dashboard → Headers. Add `?v=` cache-busting in `stamp.py` first. | S–M |
| 7 | P1 | Zero E-E-A-T proof: no named person, work samples, NAP, phone or WhatsApp; Gmail address | High (business) | Founder card plus `Person` schema, domain email, phone/WhatsApp, Google Business Profile (GBP), process artefacts (sample report, calendar) | M (owner data) |
| 8 | P1 | Industries is a dead end (`/#industries` nav, unlinked H3 cards at `index.html:396-411`) | Medium (High once pSEO launches) | `/industries.html` hub plus `/industries/<slug>.html`, data-driven and with anti-thin gates (section 7) | L |
| 9 | P1 | Service pages: thin unique copy (351–441 unique words), identical H2s, no FAQPage, minimal `Service` schema | Medium | Question H2s, FAQPage, `serviceType`/`areaServed`/`hasOfferCatalog`, +300–600 unique words per page | M |
| 10 | P2 | No blog, no INR price signals, no `llms.txt` | Medium | `/blog/` with the 10 posts in section 5, an honest INR "what it costs" guide, and `/llms.txt` | L |

---

## 1. Technical SEO analysis

### 1.1 Route, URL and sitemap inventory

The main-content word count covers `<main>` text only, without SVG, header or footer. "Unique" words on service pages are the words not covered by any word 5-gram that also appears on another `services/*.html` page.

| URL (canonical) | File | Robots | In sitemap | Indexable inbound | Main words | Title chars | Notes |
|---|---|---|---|---|---|---|---|
| `/` | `index.html` | index | yes | site-wide | 852 | 44 | Brand plus slogan only |
| `/service.html` | `service.html` | index | yes | site-wide | 464 | 54 | Hub; thin. The `Service` node is named "Services". |
| `/services/seo.html` | services/seo.html | index | yes | site-wide | 620 (412 unique) | 48 | |
| `/services/digital-marketing.html` | … | index | yes | site-wide | 634 (412) | 32 | |
| `/services/web-development.html` | … | index | yes | site-wide | 652 (402) | 38 | |
| `/services/branding-design.html` | … | index | yes | site-wide | 659 (441) | 36 | |
| `/services/ai-automation.html` | … | index | yes | site-wide; **no sibling "related" link** | 565 (351) | 51 | Thinnest service page |
| `/content-creation.html` | | index | yes | site-wide | 563 | 43 | No org block, Course or FAQPage |
| `/about.html` | | index | yes | site-wide | 467 | 48 | H2 at L230 is a 24-word sentence |
| `/contact.html` | | index | yes | site-wide | 292 | 45 | mailto-only form; no NAP |
| `/faq.html` | | index | yes | site-wide | 536 | 43 | FAQPage (12 Q&As) matches the visible text |
| `/pricing.html` | | index | yes | footer + 3 body links (`faq.html:390`, `terms.html:162`, `locations/global.html:343`); none from home or service pages | 462 | **29** | Contradicts the starter plans ("no fixed packages", L197) |
| `/privacy.html` | | index | yes | footer | 823 | 26 | No legal entity or grievance contact |
| `/terms.html` | | index | yes | footer | 1,040 | 28 | No governing law |
| `/locations/india.html` | | index | yes | **0 (orphan)** | **234** | 30 | Sitemap-only URL |
| `/locations/global.html` | | index | yes | 2 (faq:338, india:232); depth 2 | 382 | 33 | FAQPage 4/4 |
| `/business-owner-starter-plan.html` | | **noindex** | no | 0 | 850 | 60 | Campaign page; breadcrumb parent is Pricing |
| `/content-creation-starter-plan.html` | | **noindex** | no | 0 | 785 | 56 | References a non-existent "video editing package" |
| `/404.html` | | noindex | no | n/a | 44 | 26 | Live 404 status confirmed |

- **Sitemap:** 16 `<loc>` entries, exactly the 16 indexable canonicals. All have `lastmod 2026-10-10`, which is accurate today (last commit 2026-10-11 02:11 IST) but hand-maintained.
- **robots.txt:** `User-agent: * / Allow: / / Sitemap:`. AI crawlers are implicitly allowed.
- **Canonicals:** all 18 non-404 pages have one absolute, self-referencing `https://www…/*.html` canonical, and `og:url` equals the canonical. Internal links are 100% root-relative `.html` paths (or `/`).
- **Broken internal links:** 0. **Broken `#fragments`:** 0, including all `search.js` targets.

### 1.2 Issues by severity

#### Critical

**C1. Stale demo template and old files served with 200 (indexable)**

- **Affected:** `/xxxxxxx/` and `/xxxxxxx/index.html` (title "Exolax - Creative Agency Html Template"), `/xxxxxxx/team.html` (title "ConsumeIT"), 20 demo HTML pages in total, `/removedthings.html`, plus theme assets (`/assets/css/bootstrap.min.css`, `/assets/img/about/01.jpg`).
- **Evidence:** none of these files are in the repo. `last-modified` on them is 2026-10-10 19:10 UTC, while current pages show 20:41 UTC. `cf-cache-status: MISS`, so the Render origin is serving them, not only the Cloudflare cache.
- **Risk:** foreign duplicate content on the domain, brand mismatch, and a crawl-budget sink.

**Fix:**

1. Render → Manual Deploy → **Clear build cache & deploy**. Confirm the service branch is `rohit_branch` (or `main` after merge) and the publish directory is correct.
2. Cloudflare → Caching → **Purge Everything**.
3. Run `curl -sI https://www.consumeit.in/xxxxxxx/` and `/removedthings.html`. Both must return 404.
4. If they still return 200, add a Cloudflare WAF custom rule with action Block (or a 404/410 response): `starts_with(http.request.uri.path,"/xxxxxxx/") or http.request.uri.path eq "/removedthings.html" or http.request.uri.path eq "/assets/css/bootstrap.min.css" or starts_with(http.request.uri.path,"/assets/img/about/")`.
5. GSC: run `site:consumeit.in/xxxxxxx`, then Removals → temporary removal for any indexed URLs.
6. **Do not** re-add `Disallow: /xxxxxxx/`. Google must be able to crawl to see the 404.

#### High

**H1. Repo internals published because `render.yaml:11 staticPublishPath: .`**

- These return 200: `/_partials/header.html`, `/_partials/footer.html`, `/_partials/head-common.html`, `/tools/stamp.py`, `/README.md`, `/SECURITY.md`, `/render.yaml`, `/preview.py`, and `/.vscode/settings.json`. That last file was deleted in commit `f99fe08`, so it is a stale-deploy leftover like C1 and should go away with the C1 fix.
- The partials are crawlable HTML fragments with no title, canonical or noindex, and they are full of links. They count as thin indexable "pages".

**Fix (Phase 2 code plus a dashboard change):**

1. Move all deployable files into `public/`: every `*.html`, `assets/`, `services/`, `locations/`, `robots.txt`, `sitemap.xml`, and later `llms.txt`, `industries/` and `blog/`.
2. Set `staticPublishPath: ./public` in `render.yaml` **and** in the Render dashboard.
3. In `tools/stamp.py`, change ROOT and `pages()` to scan `public/` and read partials from `_partials/` at the repo root. In `preview.py`, serve from `public/`.
4. Stopgap until then: a Cloudflare WAF block on `starts_with(path,"/_partials/") or starts_with(path,"/tools/") or starts_with(path,"/.vscode/") or ends_with(path,".md") or ends_with(path,".py") or ends_with(path,".yaml")`.

**H2. `render.yaml` headers not applied in production**

- Live responses carry only `cache-control: public, max-age=0, s-maxage=300` and `x-content-type-options`.
- Missing: HSTS, CSP, X-Frame-Options, Referrer-Policy and Permissions-Policy. `/assets/*` is not served with the configured `max-age=604800` (`render.yaml:70-72`).
- `README.md:177` already warns that Blueprint headers apply only to Blueprint-managed services.

**Fix:**

1. Connect the service as a Blueprint, or copy each rule into Dashboard → Settings → Headers.
2. **Before** raising asset TTLs, add cache-busting. `stamp.py` appends `?v=<md5[:8]>` to `/assets/css/*.css` and `/assets/js/*.js` references in `_partials/head-common.html` and in the page `<link>`s. Then set `/assets/*` to `public, max-age=31536000, immutable`.

**H3. `locations/india.html` orphaned and thin**

- It has 0 internal inbound links and 234 words. About 55% of those words sit in word 5-grams shared with `about.html` (34%) and `faq.html` (31%); against all other pages it is 64%, leaving roughly 85 unique words. The 7-item list at `india.html:215-221` repeats `about.html:300-306` (and the india rows are not even links).

**Fix:**

1. Add a "Where we work" group to `_partials/footer.html` linking `/locations/india.html` ("Based in Rohtak, Haryana") and `/locations/global.html` ("Working with clients abroad"), then run `python3.13 tools/stamp.py`.
2. Link the page from `index.html:187` (eyebrow), `about.html` and `contact.html`.
3. Rebuild the content (section 2.14).

**H4. No locality in HTML or schema**

- Every page's eyebrow or copy says "Based in India". The `ProfessionalService` `address` is `{"@type":"PostalAddress","addressCountry":"IN"}` (`index.html:52-55`), byte-identical across 15 pages.

**Fix (all 15 org blocks; best done with the partial in M8):**

```json
"address": {"@type":"PostalAddress","addressLocality":"Rohtak","addressRegion":"Haryana","addressCountry":"IN"},
"areaServed": [{"@type":"City","name":"Rohtak"},{"@type":"State","name":"Haryana"},{"@type":"Place","name":"Delhi NCR"},{"@type":"Country","name":"India"},{"@type":"Place","name":"Worldwide"}],
"slogan": "Let the world consume your brand.",
"alternateName": ["ConsumeIT","Consume It","consumeit.in"]
```

- Add `postalCode`, `streetAddress`, `telephone`, `founder`, `foundingDate` and `hasMap` **only when the owner supplies real values**. Use no fake street address. A service-area business pattern is acceptable.
- Visible copy changes: the `index.html:187` eyebrow becomes "Based in Rohtak, Haryana. Working online with clients across India and abroad." Make the same change in the footer line (`_partials/footer.html`, `.footer-line`) and in `about.html:197`.

**H5. Titles and H1s carry no target terms**

- Examples: `index.html:6`/`:188`, `locations/india.html:6` "Where we are based", `pricing.html:6` "How pricing works" (29 chars), `services/digital-marketing.html:6` "Social media and ads" (32 chars).
- **Fix:** the title, description and H1 table in section 2. Mirror each change into `og:title`, `og:description`, `twitter:title` and `twitter:description` on the same page.

#### Medium

| # | Issue | Evidence | Exact fix |
|---|---|---|---|
| M1 | Duplicate URL variants return 200 | `/about`, `/about/`, `/index.html`, `/index`, `/services/seo` all 200. The canonicals already consolidate them. | Cloudflare Single Redirects (301), path only, keeping the query string: (1) `/index.html` or `/index` → `/`. (2) A trailing slash on a non-root path that has no real directory → strip the slash and add `.html`. (3) Extensionless and dot-less paths (except `/`) → `concat(path,".html")`. Exclude real directories (`/industries/`, `/blog/`) if they are added. Test with `curl -I`. |
| M2 | Two-hop apex redirect | `http://consumeit.in` → `https://consumeit.in` → `https://www…` | Cloudflare Single Redirect: `http.host eq "consumeit.in"` → `concat("https://www.consumeit.in", http.request.uri.path)`, 301, preserving the query string |
| M3 | Directory URLs 404 | `/services/`, `/services`, `/locations/` | Render Redirects/Rewrites: `/services/*` with no file → `/service.html`; `/locations`, `/locations/` → `/locations/india.html` (301) |
| M4 | Sitemap `lastmod` hand-maintained and uniform | `sitemap.xml` (all `2026-10-10`) | `stamp.py` regenerates `sitemap.xml` from pages without `noindex`, with lastmod from `git log -1 --format=%cs -- <file>` |
| M5 | `config.js` is parser-blocking | `_partials/head-common.html:7` | Use `<script src="/assets/js/config.js" defer></script>`. This is safe: there are no inline scripts, the other scripts are `defer`, and document order is preserved for `analytics.js`. |
| M6 | H1 serif font not preloaded (15 of 19 H1s use `<em class="ser">`) | `head-common.html:5` preloads Inter only | Add `<link rel="preload" href="/assets/fonts/InstrumentSerif-italic.woff2" as="font" type="font/woff2" crossorigin>` |
| M7 | No `llms.txt`; AI crawler policy implicit | `/llms.txt` 404 | Add `/llms.txt`: an entity blockquote, then Services, Company and Policies link lists. Check Cloudflare AI Crawl Control is set to Allow and "Managed robots.txt" is off. Optionally add an explicit robots group for GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User, Google-Extended, Applebot-Extended and CCBot with `Allow: /`. A named group ignores `*`, so mirror any future Disallow into it. |
| M8 | Org JSON-LD duplicated ×15 (drift risk); no WebPage graph | One hash across 15 pages | New `_partials/ld-org.html` stamped into every page, **or** keep the full node on index and about and use `{"@type":"WebPage","@id":"<canonical>#webpage","url":…,"isPartOf":{"@id":"…/#website"},"publisher":{"@id":"…/#organization"}}` elsewhere. Add `dateModified`. |
| M9 | `service.html` `Service` node named "Services" | `service.html:119-128` | Replace with `CollectionPage` + `mainEntity: ItemList` of the 5 service URLs |
| M10 | Service schema thin; no FAQPage on visible Q&A | `services/*:119-128`; Quick answers at L281-294 (4 Q&As); `index.html:489-554` (6 Q&As) | Add `serviceType`, `areaServed`, `audience: BusinessAudience`, `hasOfferCatalog`. Add FAQPage whose text matches the visible text word for word. FAQ rich results are gov/health-only since Aug 2023, so the win is answer-engine extraction, not SERP features. |
| M11 | Weak site-wide anchor text | `_partials/footer.html:16`: "Help people find you on Google", "Smart AI help" | Rename to "SEO: help people find you on Google", "Social media marketing and ads", "Website design and enquiry pages", "Branding, video and design", "AI automation for marketing". Make the same change on the `index.html:326-335` rows. |
| M12 | Industries nav is a hash link; cards are unlinked | `_partials/header.html:8,33` → `/#industries` | After the pSEO launch, point it to `/industries.html`, link the cards, and repoint the `search.js:17-20` rows |
| M13 | Pricing contradicts the starter plans | `pricing.html:197` "We do not sell fixed packages" vs. two package pages whose breadcrumb parent is Pricing (`business-owner-starter-plan.html:244`) | Owner decision. Either reword pricing ("Most work is quoted; two starter plans are fixed scopes"), or drop the Pricing breadcrumb parent. Do not index the plans until this is reconciled. |
| M14 | `ConsumeIT` brand casing | `config.js:7` (`brand`), `config.js:17` (WhatsApp prefill, user-visible once WhatsApp is set), `preview.py:2,32` | Change to `Consumeit` everywhere. Add `alternateName` (H4). |
| M15 | Raster logo missing for schema | `"logo"` is an SVG (`index.html:48`) | Add `/assets/img/logo/logo-512.png` (square) and point `logo` at it |
| M16 | One generic OG image; no `og:locale` | All pages use `og-image.png` | Per-service and per-industry OG images. Add `<meta property="og:locale" content="en_IN">` and `twitter:image:alt`. |
| M17 | Invalid SVG `viewBox` (6 numbers instead of 4; 5 occurrences) | `index.html:475` (`0 0 0 0 300 160`), `index.html:582`, `about.html:222`, `contact.html:213`, `404.html:89` | Drop the leading `0 0 `: `viewBox="0 0 300 160"` and so on. This is a rendering defect, not a ranking issue. |
| M18 | Thin hub `service.html` (464 words, mostly link labels) | `service.html:205-260` | Add question H2s with answers (section 2.2). Use fragment links (`#videos`, `#design`, `#brand`) with matching `id`s on the sub-page `.sv-grp` sections. |
| M19 | `aria-current="page"` on Services for every sub-page | `@stamp header current=/service.html` | Have the header partial support `aria-current="true"` for section parents (accessibility nit) |
| M20 | Footer `<h2>` nav titles in every outline | `_partials/footer.html:15,19,28` | Optional: `<p class="footer-title" id="f-svc">`, keeping `aria-labelledby` |

#### Not an issue (keep as is)

- `.html` canonical convention: keep it. **Do not** migrate to extensionless URLs.
- No `hreflang`: a single-language site needs none. Revisit only if `/hi/` pages ship.
- No `SearchAction`: the sitelinks search box was retired in Nov 2024.
- 404 returns a real 404 status.
- FAQPage on the noindex starter plans is harmless.
- Privacy and terms in the sitemap: fine.

---

## 2. On-page SEO audit

### 2.0 Shared patterns (fix once)

- **Keyword absence.** The terms "agency" and "India" appear 0 times in the visible main copy of the six service pages. "Rohtak" and "Haryana" appear on 0 pages.
- **Entity sentence missing everywhere.** Add one on the home page and reuse it on about, india and in `llms.txt`: *"Consumeit is a digital marketing agency in Rohtak, Haryana. We make videos, social posts, ads and websites for businesses across India and abroad, and we don't promise rankings."*
- **Service template H2s** (`services/*:227-313`) are identical across 5 pages: "Sound familiar?", "Talk, plan, make, check.", "Straight answers, no surprises.", "Quick answers", "Services that go well with this". The "In short" H2 (L227) is a 25–33-word sentence. Make it a definitional `<p>` and turn the repeated H2s into page-specific question H2s.
- **Contextual links.** No service page links in the body to `/pricing.html`, `/faq.html`, `/about.html` or `/locations/*`.
- **Boilerplate CTA H2** "Ready to talk? We are listening." appears on faq (L484), pricing (L318), india (L240) and global (L354).
- **Images.** The only `<img>` is the logo (×3 per page). The drawer logo has no `loading="lazy"`.

### 2.1 `index.html` (home): score 5/10

| Item | Current | Proposed |
|---|---|---|
| Title (L6) | "Consumeit — Let the world consume your brand" (44) | **"Digital Marketing Agency in Rohtak, Haryana \| Consumeit" (55)** |
| Description (L7) | 133 chars, no keyword | **"Consumeit is a digital marketing agency in Rohtak, Haryana. We make videos, social posts, ads and websites for businesses in India and abroad. No big promises." (159)** |
| H1 (L188) | "Let the world consume your brand." | Keep the slogan and add a keyworded eyebrow (`<p class="eyebrow">` above the H1, L187): "Digital marketing agency in Rohtak, Haryana". Lede (L189): start with the entity sentence. |

**Heading outline:** one H1, valid hierarchy, but no keyword in any H1 or H2. Proposed H2 changes:

- L320 "What we can do for you" → "Digital marketing services, in plain words"
- L391 "Who we help" → "Who we help: clinics, coaching institutes, finance brands and more"
- L485 "Quick answers" → "Questions about hiring a marketing agency"

**Keyword target:** primary "digital marketing agency in Rohtak / Haryana" (winnable). The relevance head term is "digital marketing agency in India".

**Internal linking:**

- On the home page, pricing is linked from the footer only (site-wide, the only body links to it are `faq.html:390`, `terms.html:162` and `locations/global.html:343`).
- `locations/*` is not linked.
- The FAQ answer at L541 (cost) should link `/pricing.html`. L508 (abroad) should link `/locations/global.html`.
- The industry cards at L394–413 should link `/industries/<slug>.html`.

**Missing entities:** Rohtak, Haryana, Delhi NCR, the founder (Person), Google Business Profile, the standard service terms (SEO, social media marketing, web design, video editing, Reels).

**Topical depth:** about 852 words. Add 3–4 answer-engine-optimisation (AEO) FAQs:

- "How much does digital marketing cost in India?" Answer with what drives cost, and add a minimum only if the owner agrees.
- "How long until SEO or social media shows results?" Honest answer: months, not weeks.
- "Are you a digital marketing agency in Rohtak?"
- "Do you work with international clients?" Link `/locations/global.html`.

Add FAQPage JSON-LD for the home Q&As, reworded so they don't duplicate `faq.html`.

**Other improvements:**

- Add `areaServed` and the locality to schema (H4).
- Change the service rows (L326–335) to standard terms ("Video editing and Reels", "Social media management", "SEO: help people find you on Google", "Website design").
- Move the $149 Program block (L450–478) below the FAQ. It serves a different audience.
- Add a reply-time line under the final CTA ("We reply within 1 working day", only if true).
- Add a WhatsApp link once a number exists.

### 2.2 `service.html` (hub): score 4/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Services: videos, design, ads and websites \| Consumeit" (54) | **"Digital Marketing Services in India: Pick One \| Consumeit" (57)** |
| Description | 153, no keyword | **"Social media, ads, SEO, websites, videos and AI help from one small team in India. Pick one service or several. Written quote first, and no ranking promises." (157)** |
| H1 (L205) | "Videos, posts, ads and websites. Pick one, or ask for the lot." | "Digital marketing services in India. Pick one, or ask for the lot." |

**Outline issues:**

- The H2 "Ten ways we can help" groups 10 rows that link to only 5 URLs (branding-design ×3, digital-marketing ×3, web-development ×2). Google mostly honours the first anchor per target.
- Use fragment URLs with matching `id`s on the sub-pages.

**Keyword target:** "digital marketing services in India". Secondary: "marketing agency for small business".

**Improvements:**

- Add 6 question H2s with 2–3 sentence answers:
  - What services does Consumeit offer?
  - Which service should a small business start with?
  - How much do digital marketing services cost? (link pricing)
  - Do you work outside India? (link global)
  - Do you guarantee rankings or leads? ("No.")
  - Which industries do you work with? (link industries)
- Replace the `Service` "Services" node with `CollectionPage`/`ItemList`.

### 2.3 `services/seo.html`: score 5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Help people find you on Google (SEO) \| Consumeit" (48) | **"SEO Services in India for Small Businesses \| Consumeit" (54)** |
| Description | 148 | **"SEO services in India for small businesses: fix website basics, research what people search and track your pages on Google. Honest reports, no ranking promises." (160)** |
| H1 (L211) | "Help people find you on Google." | "SEO services that help people find you on Google." |

**Issues:**

- The breadcrumb label (L210) "Help people find you on Google" does not match the JSON-LD name "(SEO)" (L148). Make them consistent.
- "How long does it take?" (L287) refuses to give any range. Answer "usually months, not weeks" without promising a ranking.

**Missing entities:** Google Search Console, Core Web Vitals, Google Business Profile (if offered), local SEO, technical SEO audit.

**Improvements:**

- Question H2s:
  - What do your SEO services include?
  - How long does SEO take?
  - Can you guarantee page one? Cite Google Search Central's "Do you need an SEO?" page.
  - Do I need a new website?
  - SEO vs Google Ads?
- Show a sample monthly report (clearly labelled as a sample).
- Add `serviceType:"Search engine optimization"` and FAQPage.
- Link pricing, faq, and the blog "How long does SEO take?".

### 2.4 `services/digital-marketing.html`: score 4.5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Social media and ads \| Consumeit" (32) | **"Social Media Marketing and Ads Agency in India \| Consumeit" (58)** |
| Description | 139 | **"Social media management, growth plans and Meta and Google ads for businesses in India and abroad. Simple reports, a plan agreed first. Ad spend is separate." (156)** |
| H1 | "Social media and ads, handled for you." | "Social media marketing and ads, handled for you." |

**Issues:**

- "Which platforms will you post on?" (L292) is evasive. Name the platforms the owner confirms.
- Nothing states posting cadence, report frequency, or that the client owns the ad account.
- Keep "digital marketing services" on the hub to avoid cannibalisation.

**Keyword target:** "social media marketing agency in India". Secondary: "social media management services", "Meta ads agency", "Google Ads management".

**Improvements:**

- Add an `id="ads"` anchor.
- Add a "You own the ad account and pages" statement, if true.
- Add `serviceType:["Social media marketing","Online advertising"]` and FAQPage.
- Link the Meta-ads budget and social-pricing blog posts.

### 2.5 `services/web-development.html`: score 5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Websites and enquiry pages \| Consumeit" (38) | **"Website Design and Development Company in India \| Consumeit" (59)** |
| Description | 140 | **"Mobile-friendly websites and landing pages for businesses, schools, coaching institutes and clinics. Clear pages, easy enquiry forms and SEO basics built in." (157)** |
| H1 | "A website that helps people get in touch." | "Website design and development that helps people get in touch." |

**Issues:**

- "Enquiry pages" is not a search term; use "landing pages".
- The page doesn't say who owns the domain and hosting, how edits work after launch, or what the timeline is (common "People also ask" questions in India).
- There is no portfolio. The site itself (fast, static, accessible) is an unused proof point.

**Improvements:**

- Question H2s:
  - What kinds of websites do you build?
  - How much does a website cost in India? (what drives cost; link pricing)
  - How long does a build take?
  - Who owns the domain and site? ("You do.")
  - Is SEO included? ("The basics are"; link the SEO service with anchor text "SEO services")
  - Can you redesign my site?
- Add `serviceType:"Web design and development"`.

### 2.6 `services/branding-design.html`: score 4/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Videos, design and brand \| Consumeit" (36) | **"Branding Agency in India for Video and Design \| Consumeit" (57)** |
| Description | 153 | **"Short videos, Reels, graphic design and brand messaging from a small branding team in India. One look and one voice on every platform, planned with you first." (158)** |
| H1 | "Videos and designs that look like one brand." | "Branding, video and design that look like one brand." |

**Issues:**

- It is a visual service with **zero visual examples**. This is the biggest E-E-A-T gap on the site.
- Cannibalisation risk with `content-creation.html` on "content creation". Keep this page on *done for you* and the Program on *learn it yourself*. The FAQ at L291 already draws that line.

**Improvements:**

- Add 3–6 self-hosted sample frames or MP4 posters (WebP, alt text, width/height, `loading="lazy"`). The CSP blocks Instagram embeds, so link the Instagram grid instead.
- Add `hasOfferCatalog` with Video production, Graphic design and Brand strategy.
- Add target phrases: "Reels editing services", "short video production for business".

### 2.7 `services/ai-automation.html`: score 4.5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Smart AI help for content and marketing \| Consumeit" (51) | **"AI Automation for Marketing and Content in India \| Consumeit" (60)** |
| Description | 142 | **"AI automation for marketing and content: faster videos, designs and ideas, plus simple routines that cut repeat work. AI drafts first. People check it all." (155)** |
| H1 | "Smart AI help for your content and marketing." | "AI automation for your marketing, with people in charge." |

**Issues:**

- Thinnest service page (351 unique words).
- No sibling page links to it from its "related" block.
- "What does automation mean here?" (L286) gives no concrete example.
- Nothing on data handling.

**Improvements:**

- Add 3–5 concrete use cases the owner confirms (repurposing one video into 5 formats, first-draft captions, enquiry sorting).
- Add a "What data goes into which tools" policy.
- Add it to the related blocks on digital-marketing and branding-design.
- Add FAQPage.

### 2.8 `content-creation.html` ($149 Program): score 5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Content Creation Program — $149 \| Consumeit" (43) | **"Content Creation Course Online: Live on Google Meet, $149" (57)** |
| Description | 128 | **"Learn to start creating content in a live Google Meet program: picking gear, shooting on a phone, editing and using AI tools. $149, dates confirmed first." (154)** |
| H1 (L120) | "Want to start creating content? Ask about the program." | "A live content creation course on Google Meet." |

**Issues:**

- Only a BreadcrumbList. There is no org block, `Course` or FAQPage, although there are 4 visible Q&As (L300–330).
- USD only.

**Improvements:**

- Add `Course` (provider `#organization`, `offers` with price 149 and currency USD once fixed) and FAQPage.
- Show an INR equivalent with a GST note, as an owner decision.
- Cross-link to `services/branding-design.html` ("Prefer we make it for you?").

### 2.9 `about.html`: score 4/10

| Item | Current | Proposed |
|---|---|---|
| Title | "About Us: Who We Are and How We Work \| Consumeit" (48) | **"About Consumeit: Digital Marketing Studio in Rohtak, India" (58)** |
| Description | 148 | **"Consumeit is a small content, marketing and web studio in Rohtak, Haryana. We make videos, posts, ads and websites for businesses in India and abroad." (150)** |
| H1 (L196) | "Hello, we're Consumeit." | "Hello, we're Consumeit, a small marketing studio in Rohtak, Haryana." |

**Issues:**

- The L230 H2 is a 24-word scroll-scrub sentence. Make it a `<p>`.
- The 7-item list (L300–306) is duplicated on `locations/india.html` (L215–221).
- No people, founding year or NAP. The founder's first name is indexed in `search.js:32` but never shown.
- No `AboutPage` node.

**Improvements:**

- Founder card plus `Person` schema (section 6).
- Founding year, credentials, NAP partial.
- "Rules we follow" with outbound sources.
- Links to pricing, faq, india and global.
- `AboutPage` with `mainEntity` → `#organization`.

### 2.10 `contact.html`: score 5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Contact Us: Tell Us What You Need \| Consumeit" (45) | **"Contact Consumeit: Digital Marketing Agency in Rohtak, India" (60)** |
| Description | 138 | **"Tell us about your business in a few lines. We reply by email with ideas and questions, then agree a written plan and price before any work starts." (147)** |
| H1 (L205) | "Let's talk about your brand" | Keep |

**Issues:**

- No NAP, phone, WhatsApp or hours.
- The form only opens a mailto link (L280–282).
- `ContactPage` has no `contactPoint`.

**Improvements:**

- NAP partial.
- `contactPoint` (`contactType:"sales"`, `availableLanguage:["English","Hindi"]`).
- Reply-time line.
- Links to pricing and india.

### 2.11 `faq.html`: score 6/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Common questions, plain answers \| Consumeit" (43) | **"Digital Marketing FAQs: Cost, Ads and Websites \| Consumeit" (58)** |
| Description | 135 | **"Plain answers on working with a digital marketing agency in India: how cost is decided, ad spend, websites, content, results and the $149 program." (146)** |
| H1 (L297) | "Straight answers to common questions." | Keep; add the keyword to the intro `<p>` |

**Issues:**

- No SEO or AI questions.
- Answers are 1–3 sentences.
- It doesn't use search phrasing, and it doesn't link individual service pages.

**Improvements:**

- Add a "Contracts and ownership" H2 group: lock-in and notice, who owns the accounts, GST, payment methods, revisions, reply time. Surface `terms.html:186-234`.
- Reword "Do you guarantee results?" to "Do you guarantee Google rankings or leads?".
- Keep FAQPage in sync with the visible text.

### 2.12 `pricing.html`: score 4/10

| Item | Current | Proposed |
|---|---|---|
| Title | "How pricing works \| Consumeit" (29) | **"Digital Marketing Pricing in India: How We Quote \| Consumeit" (60)** |
| Description | 157 | **"No fixed packages and no surprises. See what sets the price of social media, ads, websites and SEO work, and get a written quote before you pay." (144)** |
| H1 (L195) | "A clear quote, in writing, before you pay." | Keep; add a keyword sub-line "How digital marketing is priced at Consumeit" |

**Issues:**

- No figures, so it cannot rank for "price/packages India" queries.
- Contradicts the starter plans (M13).
- No FAQPage.

**Improvements:**

- Add a "What usually changes the price" table per service.
- Add a GST line ("18% GST applies if registered", owner to confirm).
- Optionally add "typical starting point" ranges (owner decision).
- Add FAQPage.
- Link the price guides in the blog.

### 2.13 `locations/global.html`: score 5/10

| Item | Current | Proposed |
|---|---|---|
| Title | "Working from anywhere \| Consumeit" (33) | **"Outsource Digital Marketing to India \| Consumeit" (48)** |
| Description | 136 | **"Outsource social media, ads, video, websites and SEO to a small team in India. Agreed call times, shared files, written quotes and no ranking promises." (151)** |
| H1 (L233) | "Working with Consumeit from anywhere" | "Outsource your digital marketing to a small team in India" |

**Add:**

- IST overlap windows (UK, US East, AU, UAE).
- Invoicing currency and payment.
- IP and ownership (link `terms.html#ownership`).
- What not to outsource.
- Expand the FAQ to 6–8 questions.
- Footer link.

### 2.14 `locations/india.html`: score 2/10, rebuild as the Rohtak/Haryana page

| Item | Current | Proposed |
|---|---|---|
| Title | "Where we are based \| Consumeit" (30) | **"Digital Marketing in Rohtak, Haryana and India \| Consumeit" (58)** |
| Description | 116 | **"A digital marketing agency in Rohtak, Haryana, working with businesses across India: social media, ads, videos, websites and SEO, with written quotes." (150)** |
| H1 (L195) | "Consumeit in India" | "A digital marketing agency in Rohtak, Haryana, working across India" |

Keep the URL; do not create separate city pages. Target 700–1,000 unique words with these new sections:

1. Visible NAP (partial).
2. Who we work with in Rohtak, Haryana and Delhi NCR. Mention in-person meetings only if true.
3. INR quotes and GST invoicing (only if registered).
4. Hindi and English communication, plus a short Hinglish FAQ block.
5. Industries served, linking `/industries/*`.
6. A 5-question local FAQ with FAQPage. For example: "Are you based in Rohtak?" and "Do you work with businesses in Gurugram or Delhi?" (online, honestly answered).
7. Links to about and global.

Also:

- Remove the 7-item list duplicated from `about.html`.
- Fix `search.js:37`: its keywords (`delhi,mumbai,bangalore,rupees,gst`) promise content the page lacks. Align the keywords with the new content.

### 2.15 `privacy.html` / `terms.html` / `404.html` / starter plans

| Page | Score | Proposed title | Proposed description | Fixes |
|---|---|---|---|---|
| privacy | 6 | "Privacy Policy: What We Collect and Why \| Consumeit" (51) | "How Consumeit handles information collected through consumeit.in: the analytics we run, cookies we set, what happens to enquiries, and your rights." (147) | Name the legal entity and a grievance or contact person (IT Rules 2011 r.5(9); DPDP Act 2023, with the owner confirming commencement dates) |
| terms | 6 | "Terms of Service for Website Use and Client Work \| Consumeit" (60) | "Terms for using the Consumeit website and the basis for client work: scope, quotes, ad spend, revisions, ownership of work and what we do not promise." (150) | Default governing law "Laws of India; courts at Rohtak, Haryana" (owner/legal decision, L239–241); legal entity name |
| 404 | 8 | keep | "That page could not be found. Search the site, head back to the home page, or tell us what you were looking for and we will point you to it." (140) | Add pricing and faq links |
| business-owner-starter-plan (noindex) | 4 | "Business Starter Plan: Logo, Website and Social Setup" (53) if it is indexed | — | Orphan; voice is salesier than the rest of the site; "within one business day" quote promise (L468) appears nowhere else; reconcile with pricing before indexing |
| content-creation-starter-plan (noindex) | 3 | "Creator Starter Plan: Profiles, 25 Videos, 90-Day Plan" (54) | — | FAQ refers to a non-existent "video editing package" (L451, and the FAQPage copy at L183); filename vs. H1 naming ("content-creation" vs "Content Creator"); cannibalisation with content-creation.html if indexed |

### 2.16 Cannibalisation map

| Page | Intent | Target |
|---|---|---|
| `/` | Brand + head commercial + local | "digital marketing agency Rohtak/Haryana", "Consumeit" |
| `service.html` | Commercial hub | "digital marketing services India" |
| `about.html` | Brand / E-E-A-T | "about Consumeit" |
| `locations/india.html` | Local + national commercial | "digital marketing Rohtak / Haryana / India" |
| `locations/global.html` | Outsourcing commercial | "outsource digital marketing to India" |
| `services/branding-design.html` vs `content-creation.html` | Done for you vs. learn it yourself | "Reels editing / branding agency" vs "content creation course" |

The home page and india page both mention Rohtak. Home owns the "agency" head term. India owns local detail (NAP, local FAQ, NCR coverage) and links back to home.

### 2.17 Scorecard

| Page | Score /10 |
|---|---|
| index | 5 |
| service | 4 |
| seo | 5 |
| digital-marketing | 4.5 |
| web-development | 5 |
| branding-design | 4 |
| ai-automation | 4.5 |
| content-creation | 5 |
| about | 4 |
| contact | 5 |
| faq | 6 |
| pricing | 4 |
| locations/india | 2 |
| locations/global | 5 |
| privacy | 6 |
| terms | 6 |
| 404 | 8 |
| business-owner-starter-plan (noindex) | 4 |
| content-creation-starter-plan (noindex) | 3 |

The two starter plans are scored as pages that may be indexed later. Today they are noindex, orphaned campaign pages, which is acceptable while M13 is open.

---

## 3. Keyword research map

> Volumes and difficulty are **qualitative estimates** from SERP make-up (directories, large agencies or thin vendor pages) and commercial intent. No paid tool was used. Validate them in GSC or Keyword Planner.

### 3.1 Primary head terms (relevance signals; not 12-month wins)

| Keyword | Market | Intent | Est. vol | Est. diff | Target URL | Page / blog ideas |
|---|---|---|---|---|---|---|
| digital marketing agency | IN | Comm/Trans | High | Very high | `/` | Home title + H1 eyebrow |
| digital marketing agency in India | IN | Comm | High | Very high | `/`, `locations/india.html` | Entity sentence; flagship blog "How to choose…" |
| digital marketing services India | IN | Comm | High | High | `service.html` | Hub question H2s |
| social media marketing agency | IN/global | Comm | High | High | `services/digital-marketing.html` | Social pricing guide |
| social media management services | IN/global | Comm/Trans | Med-High | High | `services/digital-marketing.html` | "What social media management includes" H2 |
| SEO services India | IN | Comm | High | Very high | `services/seo.html` | "How long does SEO take?" post |
| website development company | IN | Comm | High | Very high | `services/web-development.html` | Website cost post |
| video editing services / Reels editing | global/IN | Trans | Med-High | Med-High | `services/branding-design.html` | Reels plan post; sample frames |
| content creation agency / services | IN/global | Comm | Med | Med-High | `service.html`, `branding-design.html` | — |
| performance marketing / Meta ads agency | IN | Comm | Med | High | `digital-marketing.html#ads` | Meta-ads budget post |
| AI automation agency (marketing) | IN/global | Comm | Med, rising | Med-High | `services/ai-automation.html` | "Using AI for marketing without sounding generic" |
| outsource digital marketing to India | global | Comm | Low-Med | Med | `locations/global.html` | Time-zone and ownership sections |

### 3.2 Mid-tail by intent

**Informational**

| Keyword | Est. vol | Est. diff | Target |
|---|---|---|---|
| how to choose a digital marketing agency (India) | Med | Med | `/blog/how-to-choose-digital-marketing-agency-india.html` |
| how long does SEO take to show results | Med | Med | `/blog/how-long-does-seo-take.html` |
| Google Business Profile optimisation / rank on Google Maps | Med-High | Med | `/blog/google-business-profile-guide-india.html` |
| minimum budget for Facebook/Meta ads in India | Med | Low-Med | `/blog/meta-ads-budget-india.html` |
| Reels ideas for small/local business | High | Med | `/blog/reels-plan-local-business.html` |
| how to get more enquiries from Instagram | Med | Low-Med | blog → `digital-marketing.html` |
| organic vs paid social media | Med | Med | blog → `digital-marketing.html` |
| AI tools for small business marketing | Med-High | Med-High | blog → `ai-automation.html` |
| is AI content bad for SEO | Med | Med | blog → `seo.html`, `ai-automation.html` |

**Commercial**

| Keyword | Est. vol | Est. diff | Target |
|---|---|---|---|
| best digital marketing agency in India | High | Very high | Don't target directly; the flagship "how to choose" post captures it |
| digital marketing agency vs freelancer | Low-Med | Low-Med | `/blog/agency-vs-freelancer-vs-in-house.html` |
| social media management for small business | Med | Med-High | `digital-marketing.html` |
| affordable SEO services for small business | Med | High | `seo.html` |
| website design for small business India | Med | High | `web-development.html` |
| reels editing / short-form video editing services | Med | Med | `branding-design.html` |
| landing page design service | Low-Med | Med | `web-development.html` |
| white-label video editing / social media India | Low-Med | Med | `locations/global.html` section |
| digital marketing for doctors / coaching / real estate | Med each | Med | `/industries/*.html` |

**Transactional**

| Keyword | Est. vol | Est. diff | Target |
|---|---|---|---|
| hire social media manager / agency | Med | Med-High | `digital-marketing.html` → contact |
| Meta (Facebook/Instagram) ads management services | Med | Med | `digital-marketing.html#ads` |
| Google Ads management services India | Med | Med-High | `digital-marketing.html#ads` |
| social media management packages price | Med | Med-High | `pricing.html` + price post |
| website development cost / price | Med-High | High | `pricing.html` + `/blog/website-cost-india.html` |
| outsource video editing to India | Low-Med | Low-Med | `branding-design.html`, `locations/global.html` |
| online content creation course (live) | Med | Med | `content-creation.html` |

### 3.3 Long-tail, low-competition opportunities

**Rohtak, Haryana and NCR.** The current SERP is thin vendor pages, IndiaMART and directories, so it is winnable.

| Keyword | Intent | Est. vol | Est. diff | Target |
|---|---|---|---|---|
| digital marketing agency in Rohtak | Comm (local) | Low | Low-Med | `/` + rebuilt `locations/india.html` + GBP |
| social media marketing in Rohtak / Haryana | Comm (local) | Low | Low | `locations/india.html` |
| website design Rohtak | Comm/Trans (local) | Low | Low-Med | `locations/india.html` + mention on web-development |
| digital marketing agency Haryana / Delhi NCR | Comm (local) | Low-Med | Med | `locations/india.html` copy and FAQ |
| digital marketing cost in Rohtak | Comm/Trans | Low | Low | Price post with a Tier-2 section |

No separate Sonipat, Jhajjar or Panipat pages: that is doorway risk, and the owner has ruled out city pages.

**Hindi-belt and Hinglish** (Informational; Low vol / Low diff; few good answers exist):

- "digital marketing kya hai business ke liye"
- "instagram par customer kaise laaye"
- "reels se business kaise badhaye"
- "डिजिटल मार्केटिंग एजेंसी हरियाणा"

Phase 1: a Hinglish FAQ block on india plus Hinglish hooks in the Reels post. Build `/hi/` pages only if a person writes them (no machine translation).

**INR pricing** (Commercial/Transactional; all Med / Med; page 1 is mid-size agency blogs with ₹ tier tables):

| Keyword | Target |
|---|---|
| social media marketing packages price in India / charges per month | `/blog/social-media-marketing-packages-price-india.html` |
| website development cost in India for small business | `/blog/website-cost-india.html` |
| Meta ads management fees India / % of ad spend | `/blog/meta-ads-budget-india.html` |
| SEO packages India price / monthly SEO cost | `/blog/seo-cost-india.html` (reserve) |
| Reels editing price per video India | `branding-design.html` FAQ + price post |

**Industry long-tail** (Commercial for the industry page, Informational for the compliance blog; Low-Med / Low-Med):

| Cluster | Page | Blog |
|---|---|---|
| digital marketing for clinics/doctors/dentists; NMC advertising rules | `/industries/clinics.html` | NMC guidelines explainer |
| coaching institute marketing; NEET/JEE/SSC/HSSC CET admissions; CCPA coaching ad rules | `/industries/coaching-institutes.html` | CCPA coaching ads post |
| school admission marketing; school website design | `/industries/schools.html` | Admission-season calendar |
| real estate digital marketing Haryana; RERA ad rules | `/industries/real-estate.html` | — |
| D2C brand marketing India; UGC/influencer ASCI disclosure | `/industries/d2c-brands.html` | — |
| restaurant marketing India; Zomato/Swiggy listing photos | `/industries/restaurants.html` | — |
| marketing for CA firms (ICAI rules) | `/industries/ca-firms.html` | — |
| finance/trading educational content; SEBI finfluencer rules | `/industries/trading-finance.html` | — |

---

## 4. Competitor SEO analysis

**Verification limits.**

- Pages were fetched with `curl` and parsed on 2026-12-02. Items marked [snippet] come only from search results or directories.
- No rank tracker, traffic, backlink, GBP review-count or Core Web Vitals data was available, and WebSearch is US-located.
- "Appears for" means it appeared in search results for that query; it is not a measured position.
- Re-verify in an Indian-IP incognito SERP and with Ahrefs Webmaster Tools or the Semrush free tier.

### 4.1 The three competitors

| | **A. Web Aspiration** | **B. Smart Monki** | **C. Seospidy Web Solution** |
|---|---|---|---|
| URL | https://www.webaspiration.com/ | https://smartmonki.in/ | https://seospidy.com/ |
| Base | Rohtak (Model Town), plus Jaipur, Chandigarh, Gurugram | Rohtak and Bahadurgarh | South Delhi, plus Gurgaon and Noida |
| Why chosen | Most-cited Rohtak agency in directories | Rohtak-focused, similar size, active local content | Appeared for "website design in Rohtak" (old URL now 301s away); same "plain, honest" voice; already runs industry pages |
| Home title | "Best Digital Marketing Company in Rohtak - Web Aspiration" | "Best Digital Marketing & Web Design Company \| Smart Monki" | "SEO Company in South Delhi \| Seospidy Web Solution" |
| H1 pattern | Generic; homepage has 3 H1s (Hindi couplet) | 2 H1s on homepage | Keyword + honest hook ("SEO company in South Delhi that answers the phone") |
| Service-page targeting | Strong, but "Best…" stuffing; duplicate homepage/Rohtak titles | Strong, but city mislabelled (SEO page says Bahadurgarh) | Strong and clean |
| Industry pages | None | None (verticals only in blog) | About 12 plus `/industries.html` hub (CollectionPage) |
| Blog | None (26 sitemap URLs) | About 40 local posts, about 25 duplicated across two paths | About 10 deep guides |
| Case studies | None (logo wall) | About 10 local | About 15 with numeric headlines |
| Pricing | None; "100% results or money back" | Cost tables in posts; homepage template shows "$0/$10/$20" | "Websites from ₹4,999" |
| Schema | One LocalBusiness with a self-asserted aggregateRating (ineligible) | LocalBusiness, Org, FAQPage (no visible FAQ), Service, Article + Person | Person, Service, OfferCatalog, Speakable, areaServed City; `/llms.txt` |
| E-E-A-T | No names; NAP drift between schema and directories | Author name only; unnamed co-founder image | Founder bio, awards (vanity), GBP reviews linked |
| Hygiene problems | `robots nofollow` on homepage, no canonicals on service pages, mixed-case duplicate URLs | Template residue, duplicate URLs, uniform lastmod, FAQ schema with no visible FAQ | Minor; microsites split authority |
| International angle | One AU testimonial | None | None |
| **Consumeit today** | No keyword or location in titles. No industry pages, blog or case studies. Process-only pricing. FAQPage on faq and global. Clean schema but country-only address. No people. **Unique India + global angle; clean static build.** | | |

**Considered but not picked:**

- **Mayank Digital Labs** (Rohtak/Gurugram): every URL returned HTTP 402 `DEPLOYMENT_DISABLED` on 2026-12-02, so its rankings for "digital marketing Rohtak", "SEO agency Gurugram" and ₹ price guides should fade.
- **Apricorn Solutions** (Sonipat).
- **Owlclaw**: a template Rohtak location page, not Haryana-based.

### 4.2 Opportunities, ranked

1. **Put the location on the site.** Consumeit cannot rank for "Rohtak" queries today. The fixes are H4 and the india rebuild, with NAP kept identical to GBP (Web Aspiration's NAP drift is the counter-example).
2. **"Keyword + honest hook" titles and H1s** (Seospidy's pattern). Seospidy is absent from Rohtak, and the Rohtak competitors rely on "Best…".
3. **Industry pages with full-stack coverage.** Seospidy's industry pages are SEO-only. Consumeit can cover content, video, ads, website and SEO per vertical, with regulatory notes (NMC, CCPA, RERA, ICAI) that competitors ignore.
4. **Take over Mayank Digital Labs' vacated intents** (Rohtak, NCR, ₹ cost guides) inside india and the blog, not with city pages.
5. **An honest INR "what it costs" guide.** Smart Monki ranks with Rohtak cost tables, and Seospidy anchors "from ₹4,999".
6. **Guides only on topics the voice owns:**
   - SEO vs Google Ads
   - How long SEO takes
   - Red flags when hiring an agency, such as "money-back guaranteed" claims (Web Aspiration's offer)
   - GBP checklist
7. **AI-search readiness:** `llms.txt`, entity sentences and concise answer blocks. Only Seospidy has done this.
8. **Real people, not vanity awards.** Founder card, `Person` schema, bylines.
9. **Proof without fabrication.** Sample report, sample calendar, "how we'd approach X". Do not use a self-asserted `aggregateRating`.
10. **Own "India + global".** None of the three serve international clients.
11. **Content and video as the wedge.** Reels production, UGC-style video and content creation services have no dedicated competitor pages.
12. **Keep the technical-hygiene lead.** One H1 per page, self-canonicals, honest lastmod, visible content for every FAQPage.

---

## 5. Content gap discovery

### 5.1 Essential subtopics (missing or buried)

1. **Location and local coverage:** Rohtak, Haryana, NCR, India-wide remote work. Missing.
2. **INR price signals:** drivers, ranges (owner decision), 18% GST on fees, ad spend separate (already stated), payment methods (UPI, bank transfer, international).
3. **Contracts and exit:** minimum term, notice, handover. `terms.html:234` exists but is not surfaced.
4. **Account ownership:** ad accounts, Business Manager, domain, hosting, GA4 and social pages in the client's name. `terms.html:191-200` covers deliverables only.
5. **First 90 days:** week 1, month 1, month 3. Only the 4-step process exists.
6. **What we need from you:** access, shoots, approvals. Exists at `terms.html:168`; surface it.
7. **Sample monthly report and metrics tracked:** cost per enquiry, enquiry quality, not vanity metrics.
8. **Ad-spend guidance:** a test minimum, and when not to run ads.
9. **Industry compliance:** NMC, CCPA coaching, RERA, ICAI, ASCI, SEBI. Today this is only hinted at (`index.html:397`, `:407`) and uncited.
10. **Agency vs freelancer vs in-house.**
11. **Proof substitutes:** process artefacts and "how we'd approach X".
12. **AI-use policy:** disclosure, who checks the output, data handling.

### 5.2 Questions prospects ask

1. How much does social media management cost per month in India?
2. How much should I spend on Meta or Google ads to start? Is ₹10,000 a month enough?
3. Is your fee a percentage of ad spend or fixed?
4. Is GST extra?
5. Is there a lock-in? What is the notice period?
6. Who owns the page, ad account, website and domain if we stop?
7. How long before ads or SEO bring enquiries?
8. Can you guarantee leads, followers or page one? (No; keep the answer.)
9. What do I get each month: posts, Reels, reports?
10. Do you shoot videos, or do I send footage? Do you come on-site in Rohtak or NCR?
11. How many revisions, and what is the turnaround?
12. Who will I talk to, and how fast do you reply (WhatsApp)?
13. Agency, freelancer or in-house: which is cheaper for my size?
14. Which results should I track? How is ROI calculated?
15. Do you have experience in my industry?
16. Is it legal for my clinic, coaching centre or CA firm to advertise this way?
17. Do I need a website, or are Instagram plus GBP enough?
18. Can you take over an existing website, page or ad account?
19. How do I pay (UPI, bank transfer, international)? Advance or monthly?
20. Do you use AI? Will the content look generic?

**Placement:** Q2–Q7, Q9–Q12, Q17 and Q19 go into a new `faq.html` group, "Contracts, ownership and payments". Q1, Q2, Q7, Q13 and Q14 anchor blog posts.

### 5.3 Gaps competitors miss (differentiators that fit the honest voice)

- An exit and handover checklist ("what you get the day you leave").
- The account-ownership promise in writing.
- "When you should NOT hire us, or not run ads yet."
- A sample monthly report with dummy data, labelled as a sample.
- Compliance rules by industry, with source links and a "last checked" date.
- Ad spend vs. fee worked through with clearly hypothetical numbers.
- Tier-2 city realities: small audiences, WhatsApp-first enquiries.
- Response-time and approval SLAs.

### 5.4 Ten blog posts (hub `/blog.html` or `/blog/`; posts at `/blog/<slug>.html`)

Each post needs:

- the stamp markers
- `Article` (author `Person`, `datePublished`, `dateModified`) and `BreadcrumbList`
- a visible byline and date
- a sitemap entry and a `search.js` entry

| # | Title / URL | Target keyword | Intent | Key sections | Links to |
|---|---|---|---|---|---|
| 1 | **How to Choose the Right Digital Marketing Agency in India** `/blog/how-to-choose-digital-marketing-agency-india.html` | how to choose a digital marketing agency in India | Info→Comm | One metric to judge by; fee vs spend vs tools + GST; agency/freelancer/in-house table; 12 questions; red flags (guaranteed rankings, 12-month lock-ins, agency-owned ad accounts, bought followers); comparing quotes; first 90 days; ROI maths with labelled hypothetical numbers; industry rules; printable scorecard | service, pricing, faq, contact, industries |
| 2 | Social Media Marketing Packages Price in India (2027): What You Actually Pay For `/blog/social-media-marketing-packages-price-india.html` | social media marketing packages price India | Comm/Trans | Cost drivers; cited market ranges with caveats; what's excluded (ad spend, GST, travel); 3 sample scopes; how to read a quote | digital-marketing, pricing |
| 3 | Website Cost in India for Small Businesses `/blog/website-cost-india.html` | website development cost in India for small business | Comm | Template vs custom; domain, hosting, maintenance; recurring costs; red flag: agency-owned domain | web-development |
| 4 | How Much Should You Spend on Meta Ads in India? `/blog/meta-ads-budget-india.html` | minimum budget for Facebook ads India | Info/Comm | Daily-budget maths, learning phase, local radius, creative testing, fee vs spend, when not to advertise | digital-marketing |
| 5 | Agency vs Freelancer vs In-House: An Honest Cost Comparison `/blog/agency-vs-freelancer-vs-in-house.html` | digital marketing agency vs freelancer | Comm | Salary + tools + management time vs retainer; skill coverage; continuity risk; hybrid model | service, about |
| 6 | Google Business Profile Guide for Local Businesses in India `/blog/google-business-profile-guide-india.html` | GBP optimisation / rank on Google Maps | Info | Categories, photos, ethical review requests, posts, NAP consistency, local landing page | seo, web-development |
| 7 | Doctor and Clinic Marketing Under the NMC Advertising Guidelines `/blog/nmc-advertising-guidelines-doctors.html` | NMC advertising guidelines / can doctors advertise on Instagram | Info (timely) | What changed; what's out (testimonials, guarantees, bought likes, patient images); what's allowed; compliant content ideas; "not legal advice" + source link | industries/clinics, branding-design |
| 8 | Coaching Institute Ads After CCPA's 2024 Guidelines `/blog/coaching-institute-advertising-rules.html` | coaching institute advertising rules | Info | No 100% selection claims; topper consent; rank/course/duration disclosure; compliant formats | industries/coaching-institutes, digital-marketing |
| 9 | How Long Does SEO Take? An Honest Timeline `/blog/how-long-does-seo-take.html` | how long does SEO take | Info | Factors; milestones, not promises (indexing → impressions → clicks → enquiries); monthly GSC checks | seo |
| 10 | A 30-Day Instagram Reels Plan for Local Businesses (with Hinglish Hooks) `/blog/reels-plan-local-business.html` | Reels ideas for small business | Info (High vol) | Pillars, 30 prompts, phone filming, Hinglish hooks, cadence, measuring saves and DMs | branding-design, content-creation, digital-marketing |

**Reserve posts:**

- "Using AI for marketing without sounding generic"
- "SEO cost in India"
- "School admission-season content calendar"
- "Do I need a website if I'm on Instagram?"

**Regulatory content** (NMC, CCPA, RERA, ICAI, ASCI, SEBI, Legal Metrology, FSSAI): verify every rule against the official text before publishing, and show the source link plus a "last checked" date. The NMC October 2026 guidelines came from a news source in research; confirm them on nmc.org.in.

---

## 6. E-E-A-T optimization audit

### 6.1 Scorecard

| Pillar | Score /5 | Present | Missing |
|---|---|---|---|
| Experience | 0.5 | Process descriptions (`index.html:341-382`, `about.html:254-285`) | Work samples, case studies, testimonials, real photos, dates, "we did X for Y" |
| Expertise | 1.5 | Accurate service scopes (`services/seo.html:249`); caution notes for healthcare and finance (`index.html:397`, `:407`) | Named people, credentials, cited regulations, bylines, review dates. `meta author` is "Consumeit" everywhere (`index.html:9`). |
| Authoritativeness | 0.5 | Consistent org `@id`; Service `provider` | `sameAs` is Instagram only (`index.html:114-116`). No GBP, LinkedIn, Clutch, press, memberships or blog. |
| Trust | 3 | Pricing process (`pricing.html:195-310`), written scope (`terms.html:154-158`), no-guarantee policy (`faq.html:416-420`), handover clause (`terms.html:193-200`), consent-gated GA4, dated legal pages | Gmail address, no legal entity, no city in HTML, no phone/WhatsApp (`config.js:16,20` empty), no hours, GSTIN or governing law. Brand casing drift (`config.js:7,17`). |

### 6.2 Specific findings

1. The city is only in `config.js:22`, which nothing renders. Fix with H4.
2. **Founder hidden.** `search.js:32` indexes `founder,rohit`, but `about.html` names nobody.
3. **Gmail address.** `consumeit.services@gmail.com` appears in the footer, the drawer (`_partials/header.html:38`), `contact.html:220`, `privacy.html:134`, `config.js:11` and all 15 org blocks. Switch to `hello@consumeit.in`.
4. **No phone or WhatsApp.** GBP, Justdial and IndiaMART all need a phone number. The contact form only opens mailto. *Fixed 2026-12-20: see section 14.*
5. **Social config mismatch.** `config.js` has an empty `social.instagram`, while the footer hard-codes Instagram. There is no LinkedIn, although the starter plan sells LinkedIn setup (`business-owner-starter-plan.html:329`).
6. **Legal pages lack a legal identity.** No grievance or contact person (IT Rules 2011 r.5(9); DPDP Act 2023/Rules 2025, owner to confirm dates). No governing law (`terms.html:241`).
7. **No-guarantee claims are uncited.** Cite Google's "Do you need an SEO?" on `seo.html:272`. Cite NMC/ASCI for healthcare, SEBI/ASCI for finance and CCPA 2024 for coaching.
8. **Portfolio permission exists.** `terms.html:202-204` allows describing engagements in general terms. Logos, names, metrics and quotes still need explicit written consent.
9. **The CSP blocks embeds** (`render.yaml:47-66`: no `frame-src`, `img-src` limited). `privacy.html:172` also says "We do not embed Instagram content". All proof must be self-hosted images or MP4s plus plain links. To use widgets, update the CSP and the privacy page together.
10. **Never add self-serving `AggregateRating` or `Review` to the Organization.**

### 6.3 Components to build

These are static partials named `_partials/<name>.html`, stamped with `<!-- @stamp name -->`. Use the CSS prefix `tr-`. **Omit any field the owner has not supplied; ship no placeholders and no invented numbers.**

| # | Component | Fields | Placement | Schema |
|---|---|---|---|---|
| 1 | `tr-nap` (partial `nap`) | Trading name (one spelling); legal entity; street address or "Rohtak, Haryana [PIN], India: service-area business, meetings by appointment"; phone (E.164); WhatsApp; domain email; hours with IST; reply time; GSTIN/Udyam if registered; founded year; "Find us on Google" (a link, not an embed) | Full: contact (around L290), about (before the CTA), locations/india. Compact: footer under `.footer-mail`. | `address`, `telephone`, `openingHoursSpecification`, `areaServed`, `hasMap`, `taxID`, `foundingDate` |
| 2 | `tr-person` (founder/author card) | Photo (WebP, width/height), name, role, years in the work, "what I handle", bio, credentials, LinkedIn/Instagram, "Reviewed on [date]" | about (after L231); compact on services/* before the FAQ; byline on industries and blog | `Person` `@id …/about.html#founder`, `jobTitle`, `worksFor`, `sameAs`, `hasCredential`, `knowsAbout`. Org gets `founder`. |
| 3 | `tr-creds` (partial `cred-strip`) | Cert name, issuer (Google Skillshop, Meta, HubSpot, Semrush, GA4), holder, year, expiry, verify URL | about; digital-marketing (Ads, Meta); seo (GA4) | `hasCredential` |
| 4 | `tr-case` | Client or anonymised descriptor, permission flag, industry link, city, period, problem, 3 actions, deliverable counts, result with **metric, baseline, period and source**, "what didn't work", self-hosted media | `/work.html` + `/work/<slug>.html`; 3-card teaser on index between `#services` and `#how-it-works`; per service and industry | `CreativeWork`/`Article` with `provider` (no Review markup) |
| 5 | `tr-metrics` | 2–4 tiles. Each tile needs a number, label, period and source, or it does not render. | /work.html; industry pages | — |
| 6 | `tr-quote` | Verbatim quote (≤40 words), name, role, business, city, date, source link (Google/Clutch review), consent stored offline | index after How it works; contact aside; service pages | None |
| 7 | `tr-logos` | Self-hosted logos with permission; at least 4, otherwise omit | Under the home hero; /work.html | — |
| 8 | `tr-method` (partial `method`) | Talk/Plan/Make/Check: what happens, **artefact received** (1-page scope, sample report PDF), tools (GA4, GSC, PageSpeed, Meta Ads Manager, Google Ads), time. "Rules we follow" list with outbound sources, dated. | Replaces the duplicated blocks at `index.html:341-382`, `about.html:254-285`, `services/*:255-261` | — |
| 9 | `tr-pagemeta` | "Written by [person] · Last reviewed [date]" | Under the H1 on services, industries, pricing, faq, blog | `WebPage.author`, `dateModified` |
| 10 | `tr-found-on` | GBP, Clutch, GoodFirms, LinkedIn, Justdial links, with rating and count as dated text | Footer (small), contact | Org `sameAs` |

**Owner data to collect, in this order:**

1. Legal entity and GSTIN/Udyam
2. Address or service-area wording
3. Phone and WhatsApp
4. Domain email
5. Founder photo and bio
6. Google Skillshop, Meta and HubSpot certificates
7. GBP verification
8. 3 consented case studies
9. 5+ genuine Google reviews

---

## 7. Programmatic SEO opportunities

### 7.1 `/industries/` plan

**URL structure.** It mirrors `service.html` + `services/` and keeps `.html` canonicals.

- Hub: **`/industries.html`** (canonical `https://www.consumeit.in/industries.html`). Add a Render redirect so `/industries` and `/industries/` 301 to it.
- Pages: **`/industries/<slug>.html`**. Slugs are plural nouns with no city or year: `clinics`, `coaching-institutes`, `schools`, `real-estate`, `d2c-brands`, `restaurants`, `ca-firms`, `trading-finance`.
- The `/industries/[industry]` decision is kept. Render also serves the extensionless form, and M1 redirects it to `.html`.

**Build pipeline** (fits `tools/stamp.py`):

- Data: `_data/industries/<slug>.json`, one file per industry for clean diffs.
- Template: `_templates/industry.tmpl`. **Add `_templates` and `_data` to `SKIP_DIRS` (`stamp.py:31`).** `pages()` rglobs `*.html` (`stamp.py:60-64`) and `stamp()` exits on any `.html` without stamp markers (`stamp.py:56`), so the template must not be a stampable `.html` file.
- Generator: `tools/build_industries.py`. It renders each page with `<!-- @stamp head-common -->`, `<!-- @stamp header current=/industries.html -->` and `<!-- @stamp footer -->`, runs the anti-thin gates (7.4), rewrites the `/industries/*` block of `sitemap.xml` (live only), prints `search.js` rows, then calls `stamp.py`. The generated HTML is committed, as now.
- Wiring:
  - Header nav `/#industries` → `/industries.html` (`_partials/header.html:8,33`).
  - Link the home cards (`index.html:394-413`).
  - Repoint `search.js:17-20`.
  - Footer "Industries" column.
  - A "Who this works well for" block on each service page.

### 7.2 Template layout

| # | Section | Notes |
|---|---|---|
| 1 | Head | Title "Digital Marketing for {Industry} \| Consumeit" (≤60), hand-written meta. JSON-LD: `Service` (`serviceType`, `audience: BusinessAudience{audienceType}`, `provider #organization`, `areaServed`), `BreadcrumbList`, `FAQPage`, `WebPage` (`dateModified`, `author`). |
| 2 | Breadcrumb | Home › Industries › {Industry} |
| 3 | Hero | Plain-voice H1 containing the keyword, a one-line promise, a CTA to `/contact.html?industry=<slug>`, and a `tr-pagemeta` byline |
| 4 | Sound familiar? | 4 industry-specific pain points |
| 5 | What works here | Ranked channels with reasons, plus "what we'd skip and why" |
| 6 | Content formats | 5–8 formats, each with an example topic |
| 7 | Rules we follow | Regulation → plain meaning → source link → last-checked date. Includes "Not legal advice". |
| 8 | What we track | 3–5 KPIs with a note against vanity metrics |
| 9 | Sample 90-day plan | Weeks 1–2, 3–6, 7–12, labelled "a typical starting plan, not a promise" |
| 10 | Seasonality | Admission season, festive season, tax deadlines and so on |
| 11 | Services that fit | Links to 2–4 `services/*.html` with keyword anchors |
| 12 | FAQ | 5–7 Q&As (each answer ≥40 words), mirrored exactly in FAQPage |
| 13 | Related | 1–2 blog posts and 2 sibling industries |
| 14 | Proof (optional) | `tr-case` cards filtered by industry, only when real |
| 15 | CTA | Shared CTA band |

### 7.3 Data fields

| Field | Type | Rule |
|---|---|---|
| `slug`, `name`, `name_plural`, `audience_type` | str | required |
| `title`, `meta_description`, `h1`, `intro` | str | Hand-written. Title ≤60, description 140–160, intro ≥80 unique words. |
| `pain_points[]` | {title, body} | ≥4, industry-specific |
| `channels[]`, `skip[]` | {channel, why, priority} | 3–6 channels; skip items carry reasons |
| `formats[]` | {format, example_topic} | 5–8 |
| `kpis[]` | {metric, why} | 3–5 |
| `plan_90[]` | {phase, actions[]} | exactly 3 phases |
| `seasonality` | str | required |
| `compliance[]` | {rule, plain_meaning, source_url, last_checked} | ≥1 for regulated sectors |
| `faqs[]` | {q, a} | 5–7; answers ≥40 words |
| `services[]`, `related_posts[]`, `sibling_industries[]` | slugs | must resolve to existing files |
| `primary_kw`, `secondary_kws[]` | str | documentation only, not rendered |
| `status` | draft or live | draft renders with `noindex` and is left out of the sitemap |

### 7.4 Anti-thin rules (the build fails on violation)

- **Field minimums** as in 7.3. A page with unmet minimums is forced to `noindex`.
- **≥900 words of unique body text** per page, counted after stripping partials, the CTA, breadcrumb and template headings.
- **Similarity gate:** word 5-gram Jaccard <0.25 between any two industry pages. Print the worst pair.
- **No token-swap prose.** The template holds only headings and labels. All prose comes from the data files, and `{industry}` is never interpolated into a sentence.
- **No fabrication.** No invented stats, testimonials, logos or results. Any number requires a `source_url`.
- **Freshness:** warn when `last_checked` is more than 180 days old.
- **Waves:** ship 3–5 pages at a time, and only for industries the studio actually takes on.
- **Monitoring:** if more than 50% of a wave shows "Crawled – currently not indexed" after 8 weeks, improve those pages before adding more.

### 7.5 Five example industries

| Slug | Proposed title (chars) | Angle | Compliance block | Channels / formats | KPIs |
|---|---|---|---|---|---|
| `clinics` | "Digital Marketing for Clinics and Doctors \| Consumeit" (53) | Get found without breaking NMC rules | NMC RMP (Professional Conduct) Regulations 2023; NMC ethical advertising guidelines (2026, verify); Drugs and Magic Remedies Act; ASCI healthcare | GBP plus organic reviews (never paid), condition explainer pages, "doctor explains" Reels/YouTube, WhatsApp booking; Meta ads for awareness only | GBP calls and booking clicks, appointment-form submissions |
| `coaching-institutes` | "Digital Marketing for Coaching Institutes \| Consumeit" (53) | Admissions marketing that survives CCPA scrutiny; HTET and HSSC CET as the Haryana angle | CCPA coaching-sector advertising guidelines (Nov 2024): no 100% selection claims, topper consent, rank/course/duration disclosure | YouTube free lectures, doubt-solving Reels, WhatsApp broadcasts, "{exam} coaching in {city}" search, lead ads around result dates | Cost per demo booking, demo-to-admission rate |
| `real-estate` | "Digital Marketing for Real Estate in Haryana \| Consumeit" (56) | Lead quality over lead volume (Gurugram, Sonipat, Rohtak IMT, DDJAY) | RERA number and authority URL in every ad (HRERA Gurugram/Panchkula); agent registration; ASCI "assured returns" | Meta lead forms with qualifiers, project and locality search, site-visit walkthrough videos, WhatsApp follow-up | Cost per qualified lead, site visits |
| `d2c-brands` | "Digital Marketing for D2C Brands in India \| Consumeit" (53) | Creative volume and testing, not just posting | ASCI influencer disclosure; CCPA dark patterns (2023); Legal Metrology declarations; FSSAI for food | Meta creative testing, UGC seeding, marketplace listing content, WhatsApp/email retention | CAC, ROAS, repeat rate, creative hit-rate |
| `ca-firms` | "Marketing for CA Firms, Within ICAI Rules \| Consumeit" (53) | Marketing when you can't advertise much; the page says what we **won't** do | ICAI Code of Ethics (solicitation and advertising restrictions); ICAI website guidelines (no client names or fees) | Educational site, LinkedIn, GST/ITR explainer videos, deadline WhatsApp reminders | Consult requests, subscribers, watch time |

- **Hub title:** "Digital Marketing by Industry: Clinics, Coaching | Consumeit" (60).
- **Wave 2:** `schools` (Nov–Apr admissions, CBSE/HBSE affiliation number, child-photo consent), `restaurants` (FSSAI number, Zomato/Swiggy listings), `trading-finance` (SEBI finfluencer restrictions; educational only).

All rules in this table come from research and background knowledge. **Verify each against the official source before publishing.**

### 7.6 Other future pSEO ideas

| Idea | URL | Value | Doorway / duplication risk |
|---|---|---|---|
| Platform audit checklists (Instagram profile, GBP, Meta ad account, site speed) | `/checklists/<platform>.html` | Linkable; top of funnel | Low (each is distinct) |
| Free browser tools (WhatsApp link + QR generator, ad-budget calculator with GST, UTM builder) | `/free-tools/<x>.html`. Not `/tools/`, which is the build-script folder and is currently published. | High linkability; needs no backend; fits CSP `'self'` | Low |
| Industry content-calendar templates | `/templates/<industry>-content-calendar.html` | Med; reuses industry data | Med; needs unique monthly topics |
| Marketing glossary (English/Hinglish) | One page `/glossary.html` first | Low-Med | Med if split per term |
| Industry × service | `/industries/clinics/seo.html` | Med | **High duplication.** Defer; only with ≥600 unique words per pair. |
| Service × city (Sonipat, Hisar, Gurugram…) | `/locations/<city>.html` | Tempting | **High doorway risk** under Google's spam policies. The owner has ruled it out. The only exception is the real HQ (Rohtak, folded into `locations/india.html`). |

---

## 8. Digital PR and link building

Most directory links are `nofollow`. Their value is NAP citations, brand-SERP coverage, referrals and `sameAs` signals. Editorial links come from strategies #7–#14.

| # | Strategy | Targets | Angle / method |
|---|---|---|---|
| 1 | Google Business Profile first | GBP as a service-area business (Rohtak, Jhajjar, Sonipat, Delhi NCR); then Bing Places (import) and Apple Business Connect | Primary category "Marketing agency"; secondary "Website designer", "Video editing service", "Internet marketing service". Weekly posts reusing Reels. Review-request short link after each project. |
| 2 | Indian local directories | Justdial, Sulekha, IndiaMART, TradeIndia, any live Rohtak listing sites | Identical NAP and description everywhere. Keep a citation sheet (site, URL, login, date, NAP version). |
| 3 | B2B review platforms | Clutch (+ The Manifest, Visual Objects), GoodFirms, DesignRush, Sortlist | "Top agencies in Haryana/Rohtak" category pages are lightly contested; 3–5 verified reviews can place you. Link them from `tr-found-on`. |
| 4 | Government and startup profiles | Startup India (DPIIT, if eligible), Startup Haryana portal, Udyam registration | Listed service-provider or mentor for incubatees |
| 5 | Rohtak institutions | IIM Rohtak incubator and E-cell, MDU Rohtak incubation and placement cells, local engineering colleges and polytechnics | Free 60-minute "short video with a phone + free AI tools" workshop (template C). Event and partner pages link to speakers. |
| 6 | Clinic and coaching partnerships | Rohtak coaching cluster; clinics around PGIMS | Free "Is your ad compliant?" checklists (CCPA, NMC) that institutes link from their resources pages |
| 7 | Chambers and trade bodies | PHDCCI Haryana, CII Haryana, Rohtak traders' and industry associations, TiE Delhi-NCR, NASSCOM 10,000 Startups | Member directory, MSME "go digital" talks. Angle: "plain-English marketing, no ranking promises". |
| 8 | Data study → regional press (main PR play) | Dainik Bhaskar and Amar Ujala (Haryana editions), The Tribune, HT Chandigarh, local portals | Audit ~100 clinics or coaching institutes per district: GBP hours, review count, PageSpeed mobile score, WhatsApp/booking CTA, HTTPS. Publish the method and the sheet at `/research/<slug>.html`. Offer district cuts per outlet. Repeat yearly. |
| 9 | Expert-quote platforms | Qwoted, Featured.com (and the relaunched HARO brand), Source of Sources, Help a B2B Writer, #JournoRequest. Verify current status; Connectively shut down around Dec 2024. | Answer only within real experience (SMB social, Reels, Meta ads India, AI in content). The "what doesn't work" angle stands out. 20 minutes a day. |
| 10 | Free browser tools (linkable assets) | `/free-tools/whatsapp-link.html`, ad-budget + GST calculator, UTM builder, GBP checklist, caption-length checker | Pitch to resource pages, E-cells and SMB newsletters |
| 11 | Resource-page outreach | Searches such as `"rohtak" OR "haryana" "useful links" small business`, `site:ac.in entrepreneurship resources`, `site:gov.in startup resources marketing` | "Free, no sign-up, works on a phone" |
| 12 | Client credits + case studies | "Website by Consumeit" in client footers (with consent; plain mention or `nofollow`) | The real link is the client's own blog or news post about the project |
| 13 | Vendor customer stories and partner directories | AiSensy, Interakt, WATI, Zoho, Razorpay (if used); Semrush/HubSpot/Google Partners once eligible | An honest customer story (template B) |
| 14 | Guest posts and podcasts | Social Samosa, afaqs!, exchange4media, YourStory, Inc42, Entrepreneur India; Indian SMB, creator and Hindi business podcasts | "Why we refuse to promise rankings"; "Coaching ads after CCPA 2024"; "SEBI's finfluencer rules for trading educators". Founder byline every time. |
| 15 | Competitor backlink gap + unlinked mentions | Run Web Aspiration, Smart Monki and Seospidy through Ahrefs Webmaster Tools / free backlink checker, Semrush free, or Moz | Pitch the same directories, colleges and associations they're on. Set Google Alerts and Talkwalker for `"consumeit.in"` and `"Consumeit" Rohtak`, then ask for a link on unlinked mentions. |

**90-day sequence:**

- **Weeks 1–2:** NAP fixes, domain email, GBP, Bing and Apple listings, Justdial, Sulekha, IndiaMART.
- **Weeks 3–6:** certificates, founder card, Clutch and GoodFirms with 3 client reviews, WhatsApp-link tool.
- **Weeks 6–12:** data study and press pitches, college workshop, 2 guest posts, daily quote-platform answers, competitor gap list.

### Outreach emails (word counts measured with `wc -w`; all under 100)

**A. Data study → regional journalist** (90 words including the subject line; 81 in the body)

```
Subject: Data: how [N] Haryana clinics show up online

Hi [Name],

I read your piece on [topic/date]. We're a small marketing studio in Rohtak, and we just checked the public Google listings and websites of [N] clinics across [districts].

Three findings:
- [X] of [N] had no opening hours on Google
- [X] websites took over [Y] seconds to load on a phone
- [X] had no way to book or message

Method and full sheet: [link]. Happy to share district-level cuts or talk on record.

[Your name], Consumeit
[phone]
```

**B. Customer story → tool vendor** (82 words including the subject line; 76 in the body)

```
Subject: A customer story for [Tool]?

Hi [Name],

We're Consumeit, a small content and web studio in Rohtak, India. We've used [Tool] for [months] to [specific job, e.g. send WhatsApp follow-ups for coaching-class enquiries].

If you collect customer stories, I'd be glad to write a short, honest one: what we set up, what was fiddly, and what changed for the client. I can include screenshots and a quote.

Would that fit your customer stories or partner page?

Thanks,
[Your name]
Consumeit, consumeit.in
```

**C. College or incubator workshop** (83 words including the subject line; 76 in the body)

```
Subject: Free content workshop for [College] students

Hi [Name],

I run Consumeit, a content and marketing studio here in Rohtak. We'd like to offer [College]'s [E-cell/placement cell] a free 60-minute session: how to plan, shoot and edit short videos with a phone and free AI tools.

No sales pitch. Students leave with a one-page checklist they can keep.

If useful, we could run it in [month]. Would you be open to listing it on your events page?

Regards,
[Your name]
[phone] | consumeit.in
```

The [X], [N] and [Y] values in template A must come from the real study, never from estimates. The [phone] line is +91 90175 53287 (section 14).

---

## 9. Implementation log (Phase 2)

Phase 2 applied on 2026-12-02 on branch `rohit_branch`, committed as `243cc11` and auto-deployed by Render. On 2026-12-03 production still published the repo root (`.`), so the Render dashboard switch in section 10 was still pending. Every page still uses a `.html` URL with an absolute, self-referencing canonical. All facts on the site come from the owner fact sheet: no invented metrics, results, reviews, ratings, certifications, client names or logos.

### 9.1 Files created or modified

Source: `git status --porcelain`, with untracked folders expanded.

| File | Status | What changed |
|---|---|---|
| `.gitignore` | new | Ignores `dist/`, `.DS_Store` and Python caches. |
| `SEO_STRATEGY.md` | new | This document (Phase 1 audit plus this log). |
| `README.md` | modified | Documents the layout, the stylesheets, the stamp workflow (including `self=1`), the trust components, the industry build, the sitemap, validation and the `dist/` deployment. |
| `render.yaml` | modified | `buildCommand: python3 tools/build.py`, `staticPublishPath: ./dist`, 301 routes for `/industries`, `/blog`, `/services` and `/locations` (with and without a trailing slash). Headers are unchanged. |
| `robots.txt` | modified | `Disallow` guards for `/_partials/`, `/tools/`, `/_data/` and `/_templates/`. AI and answer-engine crawlers are named in explicit `Allow` groups. Sitemap line kept. |
| `sitemap.xml` | modified | Regenerated by `tools/build_sitemap.py`: 24 indexable URLs, each `lastmod` taken from git history. |
| `llms.txt` | new | Entity summary for answer engines (Rohtak, Haryana; service-area business; online meetings), plus link lists for services, industries, blog and company pages. |
| `preview.py` | modified | Brand spelling changed to "Consumeit". |
| `tools/stamp.py` | modified | Skips `_data/`, `_templates/`, `dist/` and `blog-drafts/`. Adds `--only`, section-parent `aria-current="true"` (M19) and the `self=1` flag (`{{ifnot:self}}…{{/ifnot}}`). |
| `tools/build.py` | new | Checks that stamps and the sitemap are up to date, then copies only public files into `dist/` for Render (H1). |
| `tools/build_industries.py` | new | Builds `industries.html` and `industries/*.html` from `_data/` and `_templates/`. Enforces anti-thin gates (word counts, 5-gram Jaccard < 0.25) and has a `--check` mode. |
| `tools/build_sitemap.py` | new | Writes `sitemap.xml` from every indexable page's canonical, with git-based `lastmod` (M4). |
| `tools/validate_seo.py` | new | Checks each page for title and description length, one H1, canonical, OG and Twitter tags, image attributes, links and fragments, duplicate ids and titles, JSON-LD parsing, FAQPage text matching the visible text, and CSP rules (no inline JS or handlers). |
| `_partials/head-common.html` | modified | `og:locale` `en_IN`, Instrument Serif preload (M6), `config.js` loaded with `defer` (M5). |
| `_partials/header.html` | modified | Nav changed to Services, Industries, Blog, Program, About, Contact (M12). |
| `_partials/footer.html` | modified | Keyword anchor labels (M11), Industries, Learn and "Where we work" groups (H3), a "How it works" link, `p.footer-title` instead of `<h2>` (M20), and a compact NAP line. |
| `_partials/ld-org.html` | new | One Organization/ProfessionalService, WebSite and founder Person graph (M8, H4). Rohtak/Haryana address and `areaServed`, `slogan`, `alternateName`, `foundingDate`, `founder`. `hasOfferCatalog` Service nodes link by `@id` to the service pages. `sameAs` lists Instagram only, and LinkedIn on the Person. |
| `_partials/author-card.html` | new | Founder card: "RM" initials avatar, a commented-out photo `<img>` with a `PLACEHOLDER` comment, role, 5+ years, bio and LinkedIn. The "More about the founder" link is left out on `about.html` (`self=1`). |
| `_partials/nap.html` | new | Name; Rohtak, Haryana service-area line ("we work online, with no shop front"); email; founded 2025; visible Google, Justdial and Instagram links. |
| `_partials/trust-strip.html` | new | 25+ clients (sourced "Consumeit client records, December 2026"), founded 2025, 5+ years founder experience, location. A note that client names are not published. |
| `_data/industries/*.json` (5) | new | Content for coaching institutes, schools, clinics, local retail and real estate: pains, channels, compliance rules with official sources and `last_checked` dates, KPIs, a 90-day plan and FAQs. |
| `_templates/industry.tmpl`, `_templates/industries-hub.tmpl` | new | Templates for the industry pages and the hub. |
| `industries.html`, `industries/*.html` (5) | new (generated) | Industries hub (CollectionPage + ItemList) and five industry pages (Service, FAQPage, BreadcrumbList). |
| `blog.html` | new | Blog hub (CollectionPage/Blog) with an author card. |
| `blog/how-to-choose-digital-marketing-agency-india.html` | new | Flagship post: Article schema, author Person `@id`, cited sources, FAQPage. |
| `index.html` | modified | Keyword title, description and H1. Rohtak, Haryana eyebrow. Industry cards linked to the industry pages. Trust strip. Anonymised project types. FAQ with a contextual link to `locations/india.html`; FAQPage `url` is the canonical. SVG `viewBox` fix (M17). |
| `service.html` | modified | CollectionPage + ItemList replaces the "Services" Service node (M9). Question H2s, more copy (M18), links to the guide and the blog hub. |
| `services/*.html` (5) | modified | Keyword titles and H1s, question H2s, expanded unique copy, `Service` schema (`serviceType`, `areaServed`, `audience`, `hasOfferCatalog`), FAQPage matching the visible FAQ (M10), author card, related-service links. FAQ entries that repeated an H2 were replaced with distinct questions. `seo.html` links to `locations/india.html`. |
| `about.html` | modified | Founder section (`#founder`), honest "why no client names" section, NAP, trust strip, "Where is Consumeit based?" with links to the location pages, FAQ and blog. Service label renamed to "Website design and development". Online-only meetings. |
| `contact.html` | modified | NAP, a contextual India link, an industry pre-fill hidden field, a FAQ (in-person question reworded: meetings are online). |
| `faq.html` | modified | Keyword title and H1, grouped FAQ, FAQPage matching the visible text, links to the guide and the blog hub. |
| `pricing.html` | modified | Keyword title; reconciled with the two starter plans (M13); links to both plans. |
| `locations/india.html` | modified | Rebuilt as the Rohtak/Haryana/India page (about 1,040 words in `<main>`): NAP, who we work with, how we meet (online), local FAQ (H3). |
| `locations/global.html` | modified | Keyword title and H1 for outsourcing from abroad; FAQPage. |
| `content-creation.html` | modified | Now stamped with `ld-org`. Course schema (no `hasCourseInstance` until the owner confirms the programme length), FAQPage. |
| `business-owner-starter-plan.html`, `content-creation-starter-plan.html` | modified | Stamped shell; still `noindex, follow`. The one-business-day quote promise and the non-existent "video editing package" were removed. |
| `privacy.html`, `terms.html` | modified | Clearer titles and descriptions, new stamps. |
| `404.html` | modified | New stamps, links to pricing, FAQ and blog, `viewBox` fix. Still `noindex`. |
| `assets/css/site.css` | modified | Trust and E-E-A-T component styles (`tr-*`), footer-title and compact NAP styles. |
| `assets/css/services.css` | modified | Service-page Q&A and table styles. `.sv-rail` now uses `grid-template-columns: minmax(0, 1fr)` below 900px, which stops sideways scrolling on phones (checked at 360px and 390px). |
| `assets/css/industries.css` | new | Industry page and hub styles (rules table, seasons, KPIs, plan). |
| `assets/css/blog.css` | new | Blog hub and article styles. `.bl-prose .faq__a { margin-top: 0 }` fixes the off-centre FAQ rows. |
| `assets/css/home.css`, `company.css`, `info.css` | modified | Styles for the new home, about/contact and location/FAQ sections. |
| `assets/js/config.js` | modified | Brand spelling (M14), Instagram URL, a note that contact details are also in the partials. |
| `assets/js/site.js` | modified | The contact form reads `?industry=<slug>` (allow-listed) into a hidden field. |
| `assets/js/search.js` | modified | New labels; rows for the industries, blog and location pages. |

### 9.2 Section 1 issues: fixed in code vs. needing manual ops

| Issue | Status | Notes |
|---|---|---|
| C1 Stale demo served with 200 | **Manual ops** (code helps) | The files are not in the repo. `tools/build.py` publishes only `dist/`, so a fresh build cannot contain them. Render must switch to the build command and `./dist`, then purge Cloudflare and re-test (section 10). |
| H1 Repo internals published | **Fixed in code**, manual switch | Fixed with `dist/` (instead of the proposed `public/` move) and `robots.txt` guards. The Render dashboard must use `python3 tools/build.py` and `./dist` unless the service is Blueprint-managed. |
| H2 Headers not applied | **Manual ops** | `render.yaml` holds the headers. Connect a Blueprint or copy them into the dashboard. Cache-busting (`?v=`) is **not** done yet, so keep `/assets/*` at `max-age=604800`. |
| H3 India page orphaned and thin | **Fixed** | Footer "Where we work", contextual links from home (FAQ), about, contact and `services/seo.html`; about 1,040 words. |
| H4 No locality | **Fixed** | `ld-org` address and `areaServed`, eyebrow, footer, about, NAP. |
| H5 Titles and H1s without target terms | **Fixed** | Section 2 titles, descriptions and H1s, mirrored into OG and Twitter tags. `validate_seo.py` enforces 50–60 / 140–160 characters. |
| M1 Duplicate URL variants | **Manual ops** | Cloudflare Single Redirects. |
| M2 Two-hop apex redirect | **Manual ops** | Cloudflare Single Redirect. |
| M3 Directory URLs 404 | **Fixed in code**, manual if not a Blueprint | `render.yaml` routes; copy them to the dashboard if the service is not a Blueprint. |
| M4 Hand-maintained sitemap | **Fixed** | `tools/build_sitemap.py`. |
| M5 Blocking `config.js` | **Fixed** | `defer`. |
| M6 Serif font not preloaded | **Fixed** | Preload in `head-common`. |
| M7 No `llms.txt` | **Fixed in code**; Cloudflare AI Crawl Control is manual | |
| M8 Org JSON-LD duplicated | **Fixed** | `ld-org` partial; WebPage nodes with `dateModified`. |
| M9 "Services" Service node | **Fixed** | CollectionPage + ItemList. |
| M10 Thin Service schema, no FAQPage | **Fixed** | |
| M11 Weak footer anchors | **Fixed** | |
| M12 Industries hash link | **Fixed** | `/industries.html` hub and pages. |
| M13 Pricing vs starter plans | **Fixed in copy**; owner decision pending | The plans stay `noindex` until the owner decides to index them. |
| M14 `ConsumeIT` casing | **Fixed** | |
| M15 Raster logo | **Owner** | A PNG logo is needed (placeholder below). |
| M16 One OG image, no `og:locale` | **Partly fixed** | `og:locale` and `twitter:image:alt` added. Per-page OG images are an owner or design task. |
| M17 Invalid `viewBox` | **Fixed** | |
| M18 Thin service hub | **Fixed** | About 830 words in `<main>`. |
| M19 `aria-current` on parents | **Fixed** | `aria-current="true"` for section parents. |
| M20 Footer `<h2>`s | **Fixed** | `p.footer-title`. |

### 9.3 How to run the tooling

Use `python3.13` for `stamp.py`, `build_industries.py` and `validate_seo.py` (the default `python3` 3.9 fails on `stamp.py`). `build.py`, `build_sitemap.py` and `preview.py` run on Python 3.9+.

```sh
python3 preview.py                            # local preview at http://localhost:8000
python3.13 tools/stamp.py                     # copy _partials/ into every page (never hand-edit inside markers)
python3.13 tools/stamp.py --check             # exit 1 if a page is out of date
python3.13 tools/build_industries.py          # rebuild industries.html + industries/*.html from _data/ + _templates/
python3.13 tools/build_industries.py --check  # gates only
python3 tools/build_sitemap.py                # regenerate sitemap.xml after adding or removing pages
python3.13 tools/validate_seo.py              # SEO, links, schema and CSP checks (must report 0 errors)
python3 tools/build.py                        # what Render runs: checks, then copies public files to dist/
```

The final run on 2026-12-02 gave: `validate_seo.py` 27 pages checked, 24 indexable, **0 errors**, 2 warnings (the expected 404 page has no canonical and no `og:url`). `stamp.py --check`: 0 pages out of date. `build.py`: 50 files in `dist/`.

### 9.4 Placeholders the owner must fill

- [ ] **Founder photo:** add `/assets/img/team/rohit-mudgil.jpg` (square, at least 320×320). Then uncomment the `<img>` in `_partials/author-card.html` (marked `<!-- PLACEHOLDER: add founder photo -->`), add `"image"` to the Person node in `_partials/ld-org.html`, and restamp.
- [ ] **Case studies:** the templates on home, about, the service pages and the industry pages are HTML comments marked `<!-- PLACEHOLDER: enable when client consent + real data exist -->`. Enable one only with written client consent and real numbers.
- [ ] **Testimonials and reviews:** same placeholder rule. Never add self-asserted ratings or `AggregateRating`.
- [ ] **Certifications:** the commented-out credentials strip on about. Add only real, verifiable certificates (name, issuer, year, verify link).
- [ ] **Company LinkedIn page:** create it, then add it to `sameAs` in `_partials/ld-org.html`, to `social.linkedin` in `config.js` and to the footer.
- [ ] **Canonical Google Business Profile and Justdial URLs for schema `sameAs`:** the current links are search and redirect URLs, so they appear only as visible links. Once you have the canonical GBP URL (a `maps.google.com/?cid=…` or `g.page` link) and the canonical Justdial listing URL, add them to `sameAs` (and GBP to `hasMap`).
- [ ] **Domain email** (for example `hello@consumeit.in`), replacing `consumeit.services@gmail.com` in `_partials/nap.html`, `_partials/ld-org.html`, `_partials/header.html`, `_partials/footer.html`, `assets/js/config.js`, `assets/js/site.js`, `contact.html` and `llms.txt`. Then restamp.
- [x] **PNG logo:** `/assets/img/logo/logo-512.png` (square, 512×512). Then point `"logo"` in `ld-org.html` at it (M15). Done in wave 2 (section 11).
- [x] **Per-page OG images** (1200×630) for the services, industries, blog post and location pages. Done in wave 2 with `tools/make_og.py` (section 11).
- [ ] **Content Creation Program length:** once the owner confirms it, add it to the visible page and restore `hasCourseInstance` with `courseWorkload` or `courseSchedule`.
- [x] Phone and WhatsApp: done 2026-12-20 (section 14). They are plain links in `_partials/footer.html` and `_partials/nap.html`, plus `telephone` in `_partials/ld-org.html`; `config.js` no longer has `phone` or `whatsapp` keys.

---

## 10. Manual tasks checklist (owner / ops)

**Hosting, CDN and security**

- [ ] **Render: switch to the build step.** Dashboard → Settings: Build Command `python3 tools/build.py`, Publish Directory `./dist` (as in `render.yaml`). Or connect the service as a **Blueprint** so `render.yaml` applies. Either way, confirm the Blueprint headers and the `/industries`, `/blog`, `/services` and `/locations` redirect routes are live (`curl -sI`). Confirm that `/_partials/header.html`, `/README.md`, `/render.yaml` and `/tools/stamp.py` return 404 after the deploy.
- [ ] **Purge the stale demo pages (C1):** after the first `./dist` deploy, Cloudflare → Purge Everything, then re-test the C1 URLs below for 404. Use GSC Removals for any that are indexed.
- [ ] **Cloudflare redirects (M1/M2):** a single-hop `http://consumeit.in` → `https://www.consumeit.in` 301; `/index.html` and `/index` → `/`; trailing-slash and extensionless paths → `.html`, excluding `/industries/` and `/blog/`.
- [ ] Render: **Clear build cache & deploy**. Confirm the deploy branch and publish directory. Then **Cloudflare → Purge Everything**.
- [ ] Re-test that these return 404: `/xxxxxxx/`, `/xxxxxxx/index.html`, `/xxxxxxx/team.html`, `/removedthings.html`, `/assets/css/bootstrap.min.css`, `/assets/img/about/01.jpg`. If they don't, add the Cloudflare WAF rule in C1.
- [ ] Until the `./dist` build is live: add a Cloudflare WAF block on `/_partials/`, `/tools/`, `/.vscode/`, `*.md`, `*.py`, `*.yaml`. Remove it once those paths return 404 from the origin.
- [ ] Render: apply the `render.yaml` headers (connect as a **Blueprint**, or Dashboard → Settings → Headers). Verify with `curl -sI` that HSTS, CSP, X-Frame-Options, Referrer-Policy, Permissions-Policy and the `/assets/*` Cache-Control are present. Raise the asset TTL only after cache-busting ships.
- [ ] Cloudflare Single Redirects: the apex `http` → `https://www` single hop (M2); `/index.html` and `/index` → `/`; trailing-slash and extensionless → `.html` (M1).
- [ ] Render Redirects (only if the service is not a Blueprint; `render.yaml` already declares them): `/services`, `/services/` → `/service.html`; `/locations`, `/locations/` → `/locations/india.html`; `/industries`, `/industries/` → `/industries.html`; `/blog`, `/blog/` → `/blog.html`.
- [ ] Cloudflare → Security → Bots / AI Crawl Control: AI crawlers set to Allow, "Managed robots.txt" off.

**Search engines**

- [ ] **Submit `https://www.consumeit.in/sitemap.xml`** in Google Search Console **and** Bing Webmaster Tools after the Phase 2 deploy (24 URLs).
- [ ] **Request indexing** (GSC URL Inspection) for the new and rebuilt pages: `/industries.html`, the five `/industries/*.html` pages, `/blog.html`, `/blog/how-to-choose-digital-marketing-agency-india.html`, `/locations/india.html`, `/` and `/service.html`.
- [ ] **Google Search Console:** verify the domain property (DNS TXT via Cloudflare), submit `sitemap.xml`, inspect the home and india URLs, run `site:consumeit.in/xxxxxxx` and `site:consumeit.in/_partials`, and request Removals as needed. Monitor "Crawled – currently not indexed" per industry wave.
- [ ] **Bing Webmaster Tools:** import from GSC, submit the sitemap, enable IndexNow (optional).
- [ ] Baseline today: record GSC queries and impressions for the brand, "Rohtak" and the service terms before Phase 2, for later comparison.

**Local and entity**

- [ ] **GBP and Justdial consistency:** the name ("Consumeit"), the location ("Rohtak, Haryana"), the service-area setting (no street address), the phone (+91 90175 53287), the email, the website URL and the categories must match `_partials/nap.html` exactly. Then send the canonical GBP and Justdial listing URLs so they can go into schema `sameAs` (see 9.4).
- [ ] **Google Business Profile:** create or claim it as a service-area business in Rohtak (hide the address if home-based). Use the categories in §8 #1, the NAP **exactly** as on the site, and add the GBP URL to schema `sameAs` and `hasMap`.
- [ ] **Bing Places** (import from GBP) and **Apple Business Connect**.
- [ ] **Directories:** Justdial, Sulekha, IndiaMART, TradeIndia, Clutch, GoodFirms, DesignRush, Sortlist. Keep a citation sheet.
- [ ] **LinkedIn company page** and the founder's LinkedIn. Add both to `sameAs`.
- [ ] Decide on the brand spelling, **"Consumeit"**, and use it on every profile and invoice.

**Owner decisions and data (they block parts of Phase 2)**

- [ ] Confirm that "Rohtak, Haryana" can be public, and choose service-area wording or a street address and PIN.
- [x] Business phone and WhatsApp number: +91 90175 53287, live 2026-12-20 (section 14).
- [ ] Domain email (`hello@consumeit.in`) via Cloudflare Email Routing, Zoho or Google Workspace. Set up SPF, DKIM and DMARC.
- [ ] Legal entity name, GSTIN/Udyam (if any), and a grievance or contact person for privacy. Default governing law for terms.
- [ ] Founder name, photo, bio and founding year. Free certificates (Google Skillshop Ads and GA4, Meta, HubSpot).
- [ ] Pricing stance: publish INR "typical starting point" ranges or not. Reconcile `pricing.html:197` with the two starter plans. Decide whether to index the starter plans.
- [ ] Confirm which platforms you post on, the AI use cases, whether local SEO and GBP management are offered, and the reply-time promise.
- [ ] Choose the first wave of industries (recommended: clinics, coaching-institutes, real-estate) and confirm the studio actually takes on that work.
- [ ] Collect 3 consented case studies and ask real clients for Google reviews. **Never** add self-asserted ratings.
- [ ] Verify every regulatory rule cited on industry and blog pages against the official source (NMC, CCPA, RERA/HRERA, ICAI, ASCI, SEBI, FSSAI, Legal Metrology, DPDP).

**Ongoing**

- [ ] Monthly: GSC performance and coverage, GBP insights, new reviews, citation-sheet audit.
- [ ] Quarterly: re-run the competitor checks (titles, new industry pages, Mayank Digital Labs status) and backlink-gap tools.
- [ ] Every 180 days: refresh the `last_checked` dates on compliance blocks.
- [ ] **Check compliance sources on the industry pages periodically** (at least every 180 days, and whenever a regulator issues new rules): open every `source_url` in `_data/industries/*.json` (CCPA coaching guidelines, BSEH/CBSE, NMC, Drugs and Magic Remedies Act, RERA/HRERA, Legal Metrology, ASCI, DPDP). Confirm each rule is still current, update `last_checked`, then run `python3.13 tools/build_industries.py`.

---

## 11. Wave 2 implementation log (2026-12-03)

Wave 2 added 17 indexable pages (41 in total, up from 24), per-page Open Graph images, a raster logo, cache busting, and a cross-linking pass. It was committed on branch `rohit_branch` as `6332547`, pushed, and is live (re-tested with `curl` on 2026-12-03; see section 12.1). The same rules apply as in Phase 2: every fact about Consumeit comes from the owner fact sheet. Market rules, prices and statistics appear only with an outbound source checked on 3 Dec 2026, and any example number is labelled as hypothetical or made up.

### 11.1 New pages

| Page | What it is | Schema |
|---|---|---|
| `blog/how-long-does-seo-take.html` | Honest SEO timeline: what Google says, the milestones (indexed → impressions → clicks → enquiries), monthly checks | BlogPosting, BreadcrumbList, FAQPage |
| `blog/agency-vs-freelancer-vs-in-house.html` | Full cost, skills, continuity and account control compared, plus hybrid setups. No salary figures, because no reliable source was found. | same |
| `blog/google-business-profile-guide-india.html` | Service-area setup, categories, photo specs, review rules, NAP | same |
| `blog/meta-ads-budget-india.html` | Learning phase, daily budget maths with hypothetical examples, fee vs ad spend | same |
| `blog/website-cost-india.html` | Cost drivers, one-time vs yearly costs, domain ownership (ICANN) | same |
| `blog/social-media-marketing-cost-india.html` | What sets the price, what is extra, sample scopes labelled as illustrations | same |
| `blog/reels-plan-local-business.html` | 30-day Reels plan, Hinglish hooks, measuring saves, shares and DMs | same |
| `blog/advertising-rules-coaching-clinics-india.html` | CCPA 2024 coaching guidelines and NMC 2026 advertising rules, marked "Not legal advice" | same, plus `about` Legislation |
| `industries/restaurants.html`, `industries/d2c-brands.html`, `industries/ca-firms.html` | Generated from `_data/industries/*.json`, about 2,750 words each, worst 5-gram Jaccard 0.056 | WebPage (lastReviewed, reviewedBy, citation, primaryImageOfPage), Service, BreadcrumbList, FAQPage |
| `free-tools.html` + `free-tools/{whatsapp-link-generator,ad-budget-gst-calculator,utm-builder}.html` | Three browser-only tools. No network calls, no storage, inputs have no `name`. | CollectionPage + ItemList, WebApplication, BreadcrumbList, FAQPage |
| `glossary.html` | 78 terms, each with its own `#anchor` | WebPage, DefinedTermSet, BreadcrumbList, FAQPage |
| `how-we-work.html` | Talk, plan, make, check. Ownership and handover. A SAMPLE scope, calendar and report, each labelled "made-up numbers". | WebPage, BreadcrumbList, FAQPage |

### 11.2 Changed files

| File(s) | Change |
|---|---|
| `blog.html` | Featured flagship card, then all 9 posts in five topic groups (SEO and Google, Ads and budgets, Social and content, Choosing help, Rules and compliance) with a topic jump list. "Coming next" now lists only unwritten reserve posts. JSON-LD `@graph`: Blog with 9 `blogPost` items, plus CollectionPage → ItemList of 9. Links to the glossary, how we work and the free tools. |
| `blog/*.html` (all 9) | A "Related guides" list (`#related`, `.bl-related`) of three sibling posts before the author card. Own OG image. The flagship also gained contextual links to the cost, SEO-timeline, GBP, rules and agency-vs-freelancer posts, the ad budget calculator, `locations/india.html` and `how-we-work.html#sample-report`, and `dateModified` is now 2026-12-03. |
| `services/*.html` | The "Who this works well for" lists add the new industries: schools, restaurants and D2C on digital-marketing and branding-design; CA firms and restaurants on seo and web-development; D2C on ai-automation. Each page now links `locations/india.html` in body text. |
| `index.html`, `service.html`, `services/*.html`, `about.html`, `contact.html`, `faq.html`, `pricing.html`, `locations/*.html`, `content-creation.html`, `privacy.html`, `terms.html` | Wave 2 content by the page builders (question H2s with direct answers, bylines dated 3 Dec 2026, new FAQs and tables, citations, links to the new pages). Own OG image, image alt text and `primaryImageOfPage`. |
| `_partials/footer.html` | Columns: Services (6), Industries (hub + 6), Resources (blog, free tools, glossary, how we work, program), Company (4), Where we work (2). "How it works" now points at `/how-we-work.html`. |
| `_partials/ld-org.html` | Organization `logo` is an ImageObject: `assets/img/logo/logo-512.png`, 512×512. |
| `_partials/head-common.html`, every page | CSS and JS URLs carry `?v=<hash>` (from `version_assets.py`). |
| `_data/industries/*.json`, `_templates/*.tmpl`, `tools/build_industries.py` | New required answer fields, `compare`, `related_links` with `kind`, hub FAQ and comparison table. Per-industry `og:image`, `primaryImageOfPage` and new alt text. Clinics NMC row now states what the notice says (read in full), including para 8.1(ii), with a link to the rules guide. Coaching rows cite the official CCPA PDF instead of PIB, and the disclaimer wording is now "same font as the claim". |
| `assets/js/search.js` | 23 new rows appended (POP indexes unchanged): 8 posts, 3 industries, 4 tool pages, glossary, how we work and its samples, `service#compare`, `#which-service`, `about#editorial-policy`, `l/india#hinglish`. The industries row and the keywords on about, faq and india are updated. |
| `llms.txt` | New industries, 8 posts, glossary, a "Free tools" section, how we work, editorial policy and the Hinglish FAQ. |
| `sitemap.xml` | Regenerated: 41 URLs. |
| `tools/make_og.py` (new) | Renders OG images. `--apply` writes each page's own image into `og:image`, `twitter:image`, the alt text and its JSON-LD, and `--check` also fails on stale page tags. |
| `tools/version_assets.py` (new) | `?v=` cache busting for CSS and JS. |
| `tools/build.py` | `free-tools` added to `DIRS`. The build fails when a CSS or JS reference is stale (the `version_assets` check), and `assets/img/og/manifest.json` is no longer published. Still runs on Python 3.9. |
| `tools/validate_seo.py` | New checks: `og:image` and `twitter:image` must be the page's own image when one exists in the manifest, and every site image named in JSON-LD (image, logo, primaryImageOfPage, contentUrl) must exist. |
| `render.yaml` | `/assets/css/*` and `/assets/js/*` get `public, max-age=31536000, immutable`. `/assets/img/*` and `/assets/fonts/*` stay at 7 days, because they are not versioned. |
| `preview.py` | Threaded server with a larger listen backlog. The single-threaded server reset some of a browser's parallel CSS and JS requests. |
| `assets/css/blog.css` | Hub topic groups, featured card, `bl-topics`, `bl-more`, `bl-related`. |
| `assets/css/tools.css` (new), `info.css`, `company.css`, `content-creation.css`, `home.css`, `services.css` | Styles for the new sections. |
| `README.md` | New pages, stylesheets, industry data fields, the OG and cache-busting workflow, the updated build checks and the "Before you push" order. |

### 11.3 How to maintain it

```sh
python3.13 tools/stamp.py                 # after editing _partials/
python3.13 tools/build_industries.py      # after editing _data/ or _templates/
python3.13 tools/make_og.py --apply       # after adding a page or changing an H1
python3.13 tools/version_assets.py        # after editing any CSS or JS file
python3 tools/build_sitemap.py            # after adding or removing a page
python3.13 tools/validate_seo.py          # must end with 0 error(s)
python3 tools/build.py                    # what Render runs
```

- **New blog post:** copy a post, add a card to the right topic group and to both JSON-LD lists in `blog.html`, add a "Related guides" block, link the post from two or three existing posts or service pages in running text, add a `search.js` row and an `llms.txt` line, then run the commands above.
- **Rules content:** every 180 days, re-check each `source_url` in `_data/industries/*.json` and the Sources lists on the blog posts, then update the `last_checked` and "Last checked" dates.
- **Inbound links:** the smallest number of contextual inbound links (body text only, hubs excluded) to a new page is now 8, for the advertising-rules post. Every new page is linked from at least 3 non-hub pages.

### 11.4 Checks run on 2026-12-03

- `validate_seo.py`: 44 pages checked, 41 indexable, **0 errors**, 2 warnings (the expected 404 page has no canonical and no `og:url`).
- `stamp.py --check`: 0 pages out of date. `build_industries.py --check`: 0 out of date. `version_assets.py --check`: 0 stale. `make_og.py --check`: 41 pages checked, 0 problems.
- `build.py`: passed, with 114 files in `dist/`.
- **Smoke test** (`preview.py` with `curl`): every sitemap URL, the tool pages, every CSS and JS file (including `?v=` URLs), `llms.txt`, `robots.txt`, the logo and all 41 OG images returned 200.
- **Headless Chrome (via the DevTools protocol):**
  - All 41 sitemap pages loaded with 0 console errors or exceptions.
  - No page scrolls sideways at a 390px viewport.
  - Each tool gave the correct output for a test input:
    - WhatsApp link: `098765 43210` became `wa.me/919876543210`, with the message URL-encoded.
    - UTM builder: the `utm_` tags went in before the `#fragment`, and `x=1` was kept.
    - Ad budget calculator: ₹30,000 spend plus a ₹15,000 fee plus 18% GST on the fee came to ₹47,700.

### 11.5 Updated on-page scorecard (self-assessed against the section 2 rubric)

These scores are our own estimate. They cover on-page and technical factors only: titles, H1s, question headings with direct answers, depth, internal links, schema, bylines and citations.

| Page group | Section 2 score | Now |
|---|---|---|
| index, service, services/* | 4–5 | 8–8.5 |
| about, contact, faq, pricing | 4–6 | 8–8.5 |
| locations/india, locations/global | 2–5 | 8 |
| content-creation | 5 | 8 |
| industries hub and pages | new in Phase 2 | 8.5–9 |
| blog posts, glossary, how we work, free tools | new | 8.5–9 |

**What still caps the score (section 6 E-E-A-T):** the site has no consented case studies, reviews, founder photo, company LinkedIn page or canonical GBP and Justdial URLs, and almost no off-site authority (section 8). Only the owner can supply these. The site will not invent them, so the Experience and Authoritativeness pillars stay low until they exist.

### 11.6 Open items

- **Meta learning phase: resolved 2026-12-03 (wave 3).** Read in a browser: the page says ad sets usually exit learning after about 50 results in the week after the last significant edit, with a separate figure for Shops ads. `blog/meta-ads-budget-india.html` now states Meta's figure directly; the "tested lower thresholds" hedge is gone (section 12). Original note: confirm in a browser that Meta's "About the learning phase" page (facebook.com/business/help/112167992830700) still says an ad set leaves learning after about 50 optimisation events in the 7 days after its last significant edit. The page renders with JavaScript and could not be read by script. Third-party reports (2024–2025) say Meta has tested lower thresholds (about 10 or 25 events) for some objectives such as purchases and app installs. Until the owner checks, `blog/meta-ads-budget-india.html` hedges the figure ("Meta has long described…; Meta has tested lower thresholds…") in the takeaway, body and FAQ 1 and FAQ 3 (visible and JSON-LD), and presents "daily budget ≈ 7 × cost per result" as our own rule of thumb, not Meta guidance.
- **Owner confirmations (before deploy).** Until each item is confirmed, the pages use the softened wording shown:
  - **Bylines and reviews.** Every editorial page says "Written by Rohit Mudgil, Founder & CEO", and the JSON-LD on many pages has `reviewedBy` the founder. These pages were drafted for Consumeit, not by the founder. He should read and approve each page before deploy. If he doesn't, change the byline to "Published by Consumeit" and remove `reviewedBy`. The industry pages no longer say he "checks the sources before each review date". They now say the guide is published by Consumeit, and that each rule links to its source with the date it was last checked. The industries hub no longer says he "wrote and reviews every industry page".
  - **Clinics and doctors.** The NMC notice of 6 Oct 2026 (para 8.1(ii)) says a doctor shall not engage any third party for marketing medical services. The rules post, the clinics page and the industries hub FAQ (visible text and JSON-LD) now state this neutrally and first. They tell doctors to get written advice from a lawyer or their State Medical Council before hiring any agency. They also say Consumeit takes on clinic work only after that is confirmed. **The owner should decide whether to keep offering clinic marketing at all.** The NMC paragraph numbers were checked against the scanned PDF on 2026-12-03 (wave 3): 8.1(ii) is correct, and the agency-payment rule is 8.1(viii), now cited by number in the rules post. 8.1(viii) says agency engagements must not tie payment to patient referrals, which suggests agencies are not banned outright, but it sits beside 8.1(ii)'s third-party bar. The site keeps the conservative wording (written advice first). The clinic-offer decision is still the owner's.
  - **Google Business Profile eligibility.** Google's guidelines allow a profile only for a business that customers visit or that travels to customers. An online-only agency may not qualify. The GBP guide no longer says "we follow this ourselves". The India page no longer cites Google's guidelines as the reason there is no address; it says Consumeit works online and has no public office. The owner should review whether the Consumeit listing fits Google's guidelines.
  - **Operational claims, softened until confirmed:**
    - Hindi as a meeting language: the table row and the Hinglish line are removed.
    - "Your message is read by Rohit Mudgil": now "Messages are answered by the Consumeit team" on contact, pricing, `locations/india` and `locations/global`.
    - "calls are set at a time that suits your time zone": now "call times are agreed with you".
    - "the program is led by its founder": now "run by Consumeit, whose founder…".
    - "small team": removed from index and service.
    - The named Canva, Adobe and CapCut row on `how-we-work`: now "Design and video-editing apps".
    - The `terms.html` "Terms in short" bullets now match the clauses below them.
    - "Either side can end the work in writing" and the deletion promise in `privacy.html` are unchanged, because they match the existing terms and privacy text.
  - **Privacy:** a named Grievance Officer (IT Rules 2011, rule 5(9)), the legal entity name, the governing law, and a domain email for the data contact are still missing.
  - **GST:** the calculator defaults to 18% and labels it as an assumption ("a rate commonly charged on these services; check your invoice"). No CBIC rate source is cited. (An earlier note here said the rate was left unstated. That was wrong.)
- **WebApplication schema:** `free-tools.html` and the three `free-tools/*.html` pages carry WebApplication JSON-LD for entity clarity only. Google's Software App rich result needs `aggregateRating` or `review`. None exist, and the site will not invent them. So Search Console or the Rich Results Test may list these as invalid or ineligible Software App items. This is expected and is not counted in the scorecard. Add `aggregateRating` only if real user ratings are collected later.
- **Deploy:** the section 10 Render, Cloudflare and Search Console tasks still apply. After deploy, submit the sitemap (44 URLs after wave 3) and request indexing for the 17 wave 2 URLs and the 3 wave 3 posts (section 12).
- **Year-long cache:** the one-year rule applies only once Render serves the `render.yaml` headers (Blueprint or dashboard, section 10).

### 11.7 Scorecard after wave 2

Self-assessed with the section 2 rubric (title and description, one H1 and its outline, question headings with a direct answer first, depth, internal links in and out, schema, byline and citations), re-estimated after the honesty and technical fixes on 3 Dec 2026. "Baseline" is the Phase 2 score where one exists; "new" means the page did not exist then. Some honesty fixes cost a little on-page score: hedged claims, removed first-hand lines and less specific author text. That is deliberate.

| Page | Baseline score | New score | Remaining owner-blocked items |
|---|---|---|---|
| `index.html` | 8 | 9.15 | founder sign-off on byline; consented case studies, reviews, founder photo |
| `service.html` | 8 | 9.15 | founder sign-off on byline; consented case studies, reviews, founder photo |
| `services/seo.html` | 8.5 | 9.25 | founder sign-off on byline; consented case studies |
| `services/digital-marketing.html` | 8.3 | 9.2 | founder sign-off on byline; consented case studies |
| `services/web-development.html` | 8.4 | 9.25 | founder sign-off on byline; consented case studies |
| `services/branding-design.html` | 8.2 | 9.3 | founder sign-off on byline; consented portfolio |
| `services/ai-automation.html` | 8.2 | 9.25 | founder sign-off on byline; consented case studies |
| `industries.html` | 7.6 | 9.75 | founder sign-off on byline; decide whether to keep offering clinic marketing (NMC 8.1(ii)) |
| `industries/clinics.html` | 8.6 | 9.55 | founder sign-off on byline; decide whether to keep offering clinic marketing |
| `industries/coaching-institutes.html` | 8.5 | 9.5 | founder sign-off on byline; consented results posts |
| `industries/schools.html` | 8.5 | 9.6 | founder sign-off on byline |
| `industries/local-retail.html` | 8.5 | 9.6 | founder sign-off on byline |
| `industries/real-estate.html` | 8.5 | 9.6 | founder sign-off on byline |
| `industries/restaurants.html` | new | 9.55 | founder sign-off on byline |
| `industries/d2c-brands.html` | new | 9.55 | founder sign-off on byline |
| `industries/ca-firms.html` | new | 9.6 | founder sign-off on byline |
| `blog.html` | 7 | 9.33 | none beyond site-wide E-E-A-T |
| `blog/how-to-choose-digital-marketing-agency-india.html` | 9 | 9.27 | founder sign-off on byline |
| `blog/how-long-does-seo-take.html` | new | 9.4 | founder sign-off on byline |
| `blog/agency-vs-freelancer-vs-in-house.html` | new | 9.6 | founder sign-off on byline |
| `blog/google-business-profile-guide-india.html` | new | 9.4 | founder sign-off on byline; review Consumeit GBP eligibility (online-only) |
| `blog/reels-plan-local-business.html` | new | 9.4 | founder sign-off on byline |
| `blog/meta-ads-budget-india.html` | new | 9.35 | founder sign-off on byline (Meta figure confirmed 2026-12-03) |
| `blog/website-cost-india.html` | new | 9.35 | founder sign-off on byline |
| `blog/social-media-marketing-cost-india.html` | new | 9.37 | founder sign-off on byline |
| `blog/advertising-rules-coaching-clinics-india.html` | new | 9.2 | founder sign-off on byline; clinic-offer decision (NMC paras checked 2026-12-03) |
| `free-tools.html` | new | 9.07 | none (WebApplication is not eligible for rich results without real ratings) |
| `free-tools/whatsapp-link-generator.html` | new | 9.15 | founder sign-off on byline |
| `free-tools/ad-budget-gst-calculator.html` | new | 9.15 | founder sign-off on byline; optional CBIC source for the GST rate |
| `free-tools/utm-builder.html` | new | 9.25 | founder sign-off on byline |
| `glossary.html` | new | 8.87 | founder sign-off on byline |
| `how-we-work.html` | new | 9.25 | founder sign-off on byline; confirm the tools list |
| `about.html` | 8.3 | 9.37 | founder photo, company LinkedIn page, consented case studies |
| `contact.html` | 7.5 | 9.3 | confirm who answers messages; canonical GBP and Justdial URLs |
| `faq.html` | 7.8 | 9.05 | founder sign-off on byline |
| `pricing.html` | 7.8 | 9.7 | confirm who answers quote requests |
| `locations/india.html` | 8.3 | 9.5 | review GBP eligibility; confirm Hindi meetings before restoring that line |
| `locations/global.html` | 8 | 9.5 | confirm who answers messages |
| `content-creation.html` | 6.7 | 9.65 | confirm the founder's role in the program |
| `privacy.html` | 6.2 | 9.0 | named Grievance Officer, legal entity name, governing law, domain email for the data contact; founder sign-off |
| `terms.html` | 6.4 | 8.8 | legal entity name, governing law |

All 41 indexable pages now score 8.8 or higher (lowest: `terms.html`, 8.8). The ceiling is set by the owner-blocked items above, mainly the section 6 Experience and Authoritativeness signals, not by code.

---

## 12. Wave 3 implementation log (2026-12-03)

Wave 3 publishes the three posts the blog hub listed under "Coming next", settles two open items from 11.6 by reading the sources, and re-tests production. Nothing is committed yet. The rules are the same as in waves 1 and 2: facts about Consumeit come only from pages already on the site, and every market rule or platform claim links to a source opened on 3 Dec 2026.

### 12.1 Production re-test (`curl`, 2026-12-03)

- **Wave 2 is live.** Commit `6332547` is pushed, and the new pages (for example `/free-tools.html`, `/glossary.html`, `/industries/restaurants.html`) return 200.
- **The Critical and High hosting issues are still open.** Production still publishes the repo root:
  - `/xxxxxxx/`, `/removedthings.html`, `/_partials/header.html`, `/README.md`, `/render.yaml` and `/tools/stamp.py` all return 200.
  - There is no HSTS, CSP or X-Frame-Options header.
  - `/` and `/assets/css/site.css` are served with `cache-control: public, max-age=0, s-maxage=300`.
  - `http://consumeit.in/` still redirects to `https://consumeit.in/` first, so reaching www takes two hops (M2).
- **Render settings are the top task.** The section 10 switch (Build Command `python3 tools/build.py`, Publish Directory `./dist`, or a Blueprint connection) is still the most important task on the whole list. Until it is done, the `render.yaml` headers, redirects and one-year asset cache do nothing.
- **Section URLs.** `/blog/` and `/industries` return the hub page with 200 rather than a 301. The canonical tag points to the `.html` URL, so this is harmless; the `render.yaml` routes will turn them into 301s once applied. `/services/` serves the 404 page.

### 12.2 New pages

| Page | Target terms (section 3) | Notes |
|---|---|---|
| `blog/seo-cost-india.html` | SEO cost in India, SEO packages price, monthly SEO cost | No price range: the only survey found (Ahrefs, global, small India sample) is cited to explain why. The hours split is labelled hypothetical, with ₹X as a placeholder. Red flags cite Google's "Do you need an SEO?" and spam policies. 7 sources. |
| `blog/do-you-need-a-website-instagram.html` | do I need a website if I have Instagram, website vs Instagram | Instagram help pages on disabled and hacked accounts (read in a browser), the Terms of Use, Google Business Profile eligibility and links rules, and ICANN on registrants. Says plainly when a profile is enough for now. Makes no claim that Consumeit has a GBP listing. 10 sources. |
| `blog/ai-marketing-without-sounding-generic.html` | AI tools for small business marketing, is AI content bad for SEO | Google's AI-content guidance and scaled-content policy, Meta's AI labelling (Transparency Center page updated 2 Dec 2026), ASCI's synthetic-content labelling guidelines (17 Sep 2026), NMC para 7.2, and the PIB summary of the DPDP Rules. Marked "Not legal advice". 8 sources. |

Each page has BlogPosting, BreadcrumbList and FAQPage markup (the JSON-LD text matches the visible FAQ), a byline, Sources with a last-checked date, Related guides, the author card and its own OG image.

### 12.3 Changed files

| File(s) | Change |
|---|---|
| `blog.html` | Three cards: SEO cost under "Ads and budgets" (heading now "what should ads, SEO and a website cost you?"), and website-or-Instagram and AI under "Social and content". `Blog.blogPost` and the ItemList now list 12 posts. "Coming next" now lists only the school admission-season calendar. |
| Inbound body links | SEO cost ← `services/seo.html`, `pricing.html` (prose and the SEO row), `blog/how-long-does-seo-take.html`. Website or Instagram ← `services/web-development.html`, `blog/website-cost-india.html#essentials`, `blog/google-business-profile-guide-india.html`. AI ← `services/ai-automation.html`, `blog/reels-plan-local-business.html`, `glossary.html#eeat`. |
| `blog/meta-ads-budget-india.html` | The learning-phase figure now comes from Meta's page (12.4), in the takeaway, the body and FAQ 1 and FAQ 3 (visible text and JSON-LD). The third-party "tested lower thresholds" hedge is removed. The 7 × cost-per-result rule is still labelled as our rule of thumb. |
| `blog/advertising-rules-coaching-clinics-india.html` | The agency-payment rule is now cited as para 8.1(viii). |
| `blog/website-cost-india.html` | Stray `</script></script>` after the FAQPage JSON-LD removed. |
| `assets/js/search.js` | 3 rows appended (POP indexes unchanged). |
| `llms.txt` | 3 blog lines. |
| `sitemap.xml` | Regenerated: 44 URLs. |
| `assets/img/og/` | 3 new PNGs and manifest entries. |
| Every page | `?v=` hash for `search.js` refreshed by `version_assets.py`. |

### 12.4 Sources checked by hand

- **Meta, "About the learning phase"** (read in a browser): ad sets usually exit learning after about 50 results in the week after the last significant edit. Shops ads have their own minimum: 17 website purchases and 5 through Meta.
- **NMC public notice R-13014/01/2024-Ethics, 6 Oct 2026** (scanned PDF, rendered locally):
  - 8.1(ii) bars engaging any third party for marketing medical services.
  - 8.1(viii) says agency, influencer or platform engagements must not tie payment to procuring or referring individual patients.
  - 8.1(ix) bars unverifiable "best" or "No.1" claims.
  - 8.1(xii) bars fake followers, reviews and manipulated rankings.
  - 7.2 bans AI-generated promotional campaigns for commercial gain and requires an AI source mark on any AI promotional content.
  - Read together, 8.1(ii) and 8.1(viii) are not clear on whether a doctor may hire an agency at all. The site keeps the conservative wording ("get written advice first").
- **Meta Transparency Center, "Transparency for AI-generated media"** (updated 2 Dec 2026) and Meta's newsroom post on AI labels: every claim in the AI post matched, including the "AI content" label, the disclosure rules for photorealistic content, loss of recommendations (account-wide for repeated misses), and the 2 Dec 2026 update.

### 12.5 Checks run on 2026-12-03

- **Validator:** `validate_seo.py` checked 47 pages, 44 of them indexable: **0 errors** and the 2 known 404 warnings.
- **Build and asset checks:**
  - `stamp.py --check`: 0 pages out of date.
  - `build_industries.py --check`: 0 out of date; the worst 5-gram Jaccard is 0.0565.
  - `version_assets.py --check`: 0 stale references.
  - `make_og.py --check`: 44 pages checked, 0 problems.
  - `build.py`: 120 files in `dist/`.
- **Browser** (local `preview.py`, 390px viewport), on the three new posts and `blog.html`:
  - Each page has one H1, and every JSON-LD block parses.
  - The FAQ opens, nothing scrolls sideways, and the console shows 0 errors.
  - Tables scroll inside their wrapper.
  - The only image that doesn't load is the lazy logo in the closed menu drawer. Every page has it, and it loads when the drawer opens.

The three new posts are not in the 11.7 scorecard. They have not been re-scored against the section 2 rubric.

### 12.6 What is left

**Owner and ops (code cannot do these):**

1. The Render settings switch, Cloudflare purge and redirects, and headers (section 10; still Critical after the 12.1 re-test).
2. After deploy:
   - Submit the 44-URL sitemap in GSC and Bing.
   - Request indexing for the 17 wave 2 URLs and the 3 new posts.
3. Founder sign-off on bylines. The 3 wave 3 posts now say "Published by Consumeit" (author meta and BlogPosting `author` point to the organisation, 2026-12-20). On 2026-12-20 the same change went to every page: bylines say "Published by Consumeit", `meta author` is Consumeit, JSON-LD `author` and `reviewedBy` point at `#organization` (including `tools/build_industries.py`), and the "About the author" headings read "Who publishes this guide?". Restore "Written by" per page only after the founder reads it.
4. The clinic-offer decision. 12.4 gives the owner both NMC paragraphs.
5. The owner data in 9.4 and section 10:
   - founder photo
   - domain email
   - legal entity name and governing law
   - Grievance Officer
   - canonical GBP and Justdial URLs
   - company LinkedIn page
   - consented case studies and genuine reviews
6. Section 8 outreach and listings.

**Code backlog still unbuilt:**

- the school admission-season calendar post, already announced on the hub
- `industries/trading-finance.html` (7.5 wave 2). It needs the owner to confirm the studio takes this work, plus a SEBI finfluencer-rules check.
- the 7.6 platform checklists, a WhatsApp QR code generator and industry content calendars

## 13. Location positioning: Delhi NCR, then India, then worldwide (2026-12-20)

**Owner decision:** the site no longer names Rohtak. Consumeit is presented as based in **Delhi NCR**, serving Delhi NCR first, then all of India, then clients worldwide. Earlier sections that mention Rohtak describe the site as it was.

**Why "Delhi NCR" is accurate:** Rohtak is one of the 14 Haryana districts in the National Capital Region (NCR Planning Board, [suo-motu disclosure updated 30.12.2024](https://ncrpb.nic.in/pdf_files/suo-motu-updated-30.12.2024.pdf)), so no office or address was invented.

**What changed:**

- Titles: home "Digital Marketing Agency in Delhi NCR, India"; `locations/india.html` "Digital Marketing in Delhi NCR and Across India"; about "Founder and Story, Delhi NCR, India"; real estate "Digital Marketing for Real Estate in Gurugram".
- Home H1 keyword line: "A digital marketing agency in Delhi NCR for businesses across India and the world."
- Organization JSON-LD: no locality or region in `address` (country only); `areaServed` is Delhi NCR (in India), India, Worldwide. Service and industry pages use Delhi NCR in place of Rohtak/Haryana.
- `locations/india.html` is now the Delhi NCR + India page: names Delhi, Gurugram, Noida, Faridabad and Ghaziabad, and its FAQ (including the Hinglish one) says Delhi NCR.
- Example searches in guides, glossary and industry pages use NCR places (Gurugram, Noida, Sonipat). Facts about Haryana regulators stay as they are, because they apply to clients there: Haryana RERA (real estate), BSEH (schools), HSSC (coaching).
- All 44 share images re-rendered: the footer reads "Delhi NCR, India" (`make_og.py` TEMPLATE_VERSION 2).
- No city doorway pages were added (spam-policy risk, as in 2.14 and 7.x).

**Trade-off:** "digital marketing agency Rohtak" was the easiest query to win (3.x). Delhi NCR and India head terms are far more competitive; directories and large agencies hold most of page one. Content alone will not move the site to the top. Reviews, links and the Google Business Profile carry most of the weight.

**Owner actions this needs:**

1. Google Business Profile: hide the street address (service-area business) and set service areas to Delhi, Gurugram, Noida, Faridabad, Ghaziabad and the rest of NCR. The profile still shows Rohtak until this is done.
2. Justdial, IndiaMART and any other listing: same change, so the name and area match the site.
3. Ask happy clients in NCR for Google reviews, and get listed in NCR directories and chambers (TiE Delhi-NCR, PHDCCI).

## 14. Phone and WhatsApp (2026-12-20)

**Number:** +91 90175 53287, for calls and WhatsApp. This closes gap 6.2 #4 and the phone part of P1 #7: Google, Justdial and IndiaMART all expect a phone number, and it should match the site exactly.

**How it is written:**

| Where | Form |
|---|---|
| Visible text | `+91 90175 53287` |
| Call link | `tel:+919017553287` |
| WhatsApp link | `https://wa.me/919017553287`, with the pre-filled message "Hi Consumeit, I'd like to discuss a project." |
| Organization JSON-LD | `"telephone": "+91-90175-53287"`, on the organisation and its `contactPoint` |

**Where it shows (commits `b4d166f` phone, `f5ea1ae` WhatsApp):**

- Footer on every page: "+91 90175 53287 · WhatsApp".
- The `nap` contact block on contact, about and `locations/india.html`: a "Phone and WhatsApp" row.
- Contact FAQ, visible and in FAQPage schema: "Do you have a phone number or WhatsApp?" now answers yes.
- `llms.txt`: summary and Contact line. It no longer says there is no phone number.
- Privacy policy (last updated 20 Dec 2026): calls and WhatsApp messages listed as data people send us, and WhatsApp (Meta) added to "Which other companies are involved?".

**Tracking:** taps send GA4 events `phone_click` and `whatsapp_click`, with `location` = `footer`, `nap` or `faq`. They fire only for visitors who accept analytics cookies.

**Not added:** WhatsApp in schema (schema.org has no WhatsApp property, and `telephone` already carries the number); a floating WhatsApp button.

**Owner actions:**

1. Use the same number, written `+91 90175 53287`, as the primary phone on the Google Business Profile, Justdial, IndiaMART and the Instagram contact button.
2. In GA4 → Admin → Events, mark `phone_click` and `whatsapp_click` as key events, so calls and chats count as leads next to the contact form.
3. Use WhatsApp Business on this number, with the business name "Consumeit", the website link and an away message.
4. Tap the WhatsApp link once on a phone to confirm it opens a chat with the right account.
