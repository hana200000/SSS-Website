# Bilingual site release checks

Run `python3 build_site.py` from this directory with Python 3.10 or later. The build uses only the standard library. It expands the three original archives into a temporary directory, applies the source changes, and replaces the generated `ss-public` directory only after assembly succeeds. Do not edit the generated output or commit it.

- `experience.py` updates shared navigation, page copy, search and the homepage example. It generates fingerprinted CSS for the home and comparison pages, and one deferred script for the comparison.
- `delivery.py` prepares local media, filters page styles and bundles the homepage scripts. `after-fold.js` starts the ship, globe and bookshelf features as they approach the viewport. Homepages embed their CSS with exact content hashes in the generated security policy. Publish the HTML and headers together and verify the styles load with no policy errors. When adding a dynamic CSS class, retain its full name in the source or add its prefix to the keep list in `page_rules`.
- `arabic-faces.css` and `latin-faces.css` pair five versioned font subsets with the original faces for remaining characters. Keep the original licenses and font files in the site. Use new versioned filenames if replacing a subset and check joining, punctuation, diacritics and mixed Arabic and English text against the originals.
- `guide.py`, `guide.js` and `guide.css` define the role-based paths and local question matching. `common.css` contains shared adjustments.
- `decision_upgrade.py` updates the existing browser calculator, rounding, language behavior and editable memo. When refreshing archives, check each insertion point against the new sources and rerun tests.

## Test on loopback

The optional checks require lxml, Playwright with installed Chromium, WebKit and Firefox, and a local copy of axe-core. Keep dependencies and reports outside the published directory. Use synthetic examples only.

```sh
python3 check_site.py ss-public --out /tmp/ss-check --widths 320 390 1280 --axe /path/to/axe.min.js
python3 check_journeys.py ss-public
python3 check_contact.py ss-public
python3 check_studio.py ss-public
python3 -m http.server 8080 --bind 127.0.0.1 --directory ss-public
```

While the local server is running, use a second terminal.

```sh
python3 check_memo.py http://127.0.0.1:8080 --output /tmp/ss-memos
```

Open the six editable documents and review the recommendation, Arabic reading direction and amounts. The public one-shipment scenario uses SAR 40 per unit plus SAR 900 delivery versus SAR 43 delivered.

| Quantity | Offer A | Offer B | Expected cost result |
| --- | --- | --- | --- |
| 200 | 8,900 | 8,600 | B saves 300 |
| 300 | 12,900 | 12,900 | Equal |
| 400 | 16,900 | 17,200 | A saves 300 |

## Before and after publication

Run three cold Lighthouse mobile tests per homepage in alternating language order. Compare median performance, largest contentful paint and bytes transferred under matching conditions. Confirm the mobile harbor image decodes, the original WebP remains available and the bookshelf still works after scrolling with reduced motion enabled.

Verify keyboard focus, zoom, reduced motion, contrast over imagery and a screen reader on a real device. Check that switching languages keeps the decision intact and only synthetic public examples appear in navigation. Review Lighthouse lab results in both languages and distinguish them from 75th-percentile field measurements. Have new users try the comparison, templates and advisory inquiry unaided.

Run `check_contact.py` on the local build. It intercepts submissions in the browser, blocks external requests and simulates a lost connection, a rejected submission and a successful response. Both languages are tested in narrow portrait, landscape and desktop layouts. Check that validation and language switching send nothing, double submission is blocked, failures preserve input and success clears it.

Verify actual delivery separately with authorization. Send one synthetic message per language with distinct references. Check each reference in the destination mailbox and confirm the text, topic and reply address. If delivery is uncertain, inspect the inbox and spam folder before retrying. Keep visitor data and activation links out of GitHub.

After deployment check both homepages, the finder at `/hub/#guide`, the comparison at `/decision/` and their Arabic equivalents. Verify the live page assets match the build. If rollback is needed, revert the release commit through GitHub and rebuild. Keep the older single-page directory and original archives unchanged.


## Bilingual procurement tools

The six modules under `features/` are content and behavior for the prompt builder, application practice, audit, development plans, charts and reference desk. `studio_site.py` adds the bilingual routes, search records, saved entries, canonical URLs and sitemap. `frontdoor.py` links them to the homepage, lifecycle and resource pages. No AI or third-party API runs on these pages. Product guides use synthetic records. Check vendor instructions and licensing again before distributing new tutorials.

Use `check_studio.py` to exercise complete visitor paths. It checks task selection, saving and language changes, prompt export, negotiation branches, KPI calculations, evidence handling, CSV escaping, local register restoration, career paths, the roadmap, chart tables, printable downloads and unexpected requests. The standard build has no source PDFs from the private review. Confirm bylines, rights, linked resources and any required distribution terms separately before adding original publications.

For release review, keep automated test results separate from a real phone test, assistive technology, independent first-time users and live provider checks. Exercise a real chart download, the Arabic prompt task picker, the audit register restore, navigation at text zoom, and tap targets in Safari. Verify how localized examples look in actual approved ChatGPT and Microsoft accounts with fictional inputs only.
