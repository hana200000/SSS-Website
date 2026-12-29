# Bilingual site release checks

Run `python3 build_site.py` from this directory with Python 3.10 or later. The build uses only the standard library. It expands the three original archives into a temporary directory, applies the source changes, and replaces the generated `ss-public` directory only after assembly succeeds. Do not edit the generated output or commit it.

- `experience.py` updates shared navigation, page copy, search and the homepage example. It generates fingerprinted CSS for the home and comparison pages, and one deferred script for the comparison.
- `delivery.py` prepares local media, filters page styles and bundles the homepage scripts. `after-fold.js` starts the ship, globe and bookshelf features as they approach the viewport. Homepages embed their CSS with exact content hashes in the generated security policy. Publish the HTML and headers together and verify the styles load with no policy errors. When adding a dynamic CSS class, retain its full name in the source or add its prefix to the keep list in `page_rules`.
- `arabic-faces.css` and `latin-faces.css` pair five versioned font subsets with the original faces for remaining characters. Keep the original licenses and font files in the site. Use new versioned filenames if replacing a subset and check joining, punctuation, diacritics and mixed Arabic and English text against the originals.
- `guide.py`, `guide.js` and `guide.css` define the role-based paths and local question matching. `common.css` contains shared adjustments.
- `decision_upgrade.py` updates the existing browser calculator, rounding, language behavior and editable memo. When refreshing archives, check each insertion point against the new sources and rerun tests.
- `catalog.py` generates search records from the workbook cards, their bilingual titles and their actual file formats. The library and the workbook filter share these terms. Include the format and type in test queries, such as “RFI template”, “risk register Excel” and “نموذج خطة التفاوض وورد”. Check that “risk register docx” excludes the spreadsheet. Test calculator names and abbreviations with “calculator” and “حاسبة”. The page marker, script and both catalogs share the same version. Update the editorial date in `catalog.index` when adding entries. A missing shared script or an HTML version mismatch must preserve the title directory and explain how to reload. If only the JSON request fails, retry it in place.
- `contact.py`, `contact.js` and `contact.css` build the bilingual contact form. Open a publication inquiry, switch languages and verify that the default prompt changes language and disappears when changing the subject. Repeat with an edited or explicitly cleared message to check that the visitor’s input stays intact. `decision_feedback.js` connects the comparison errors to their fields. `resources.py` keeps downloads, worksheets and public references aligned. `metadata.py` updates titles, descriptions and sharing cards together.
- `loading.css` holds space for deferred controls on archive pages. `static_assets.py` is the final assembly step. It combines adjacent scripts in their original order, updates CSS resource paths and generates content-addressed URLs under `/assets/v/`. Never replace files at those URLs with different bytes. Keep the unfingerprinted archive assets available for older links. Publish the HTML, assets, `_headers`, `404.html` and `_redirects` together.

## Search performance

`search_build.py` generates the searchable text, aliases and spelling dictionary before deployment. The readable, unversioned JSON is retained as a reference. The versioned files are optimized for the browser. The catalog revision includes both formats and the supplemental article text. Entering a query in the library can fetch article summaries in parallel with the primary results. The same summary file can serve both languages. Pagination alone, template-only filters and site-wide search do not need that file.

When updating the tokenizer or the source archives, run `check_search_index.py` in all three engines. This compares the generated fields with the original browser algorithm in `ss-pages.zip`, including vocabulary order. It exercises a query typed while text is loading, a reset, a saved second page, retry after an unavailable or incomplete download and rejection of a catalog in the wrong language. If the archive changes editorially, review the example queries and their expected results.

## Link previews

The publication build reads the pre-rendered JPEGs under `cards/`. It does not run a browser. When adding a public page or changing a page title, build once, run `python3 sharing.py ss-public` with Playwright Chromium installed, review the cards, then rebuild. The renderer uses the site's own imagery and fonts with `share_card.html` and has no external requests. Check long titles and right-to-left text. Commit the refreshed images and index together. An unrecognized title keeps its original logo so a stale image cannot mislabel the page. The release checks flag any such fallback.

## Test on loopback

The optional checks require Node.js for the model tests, lxml, Playwright with installed Chromium, WebKit and Firefox, and a local copy of axe-core. Keep dependencies and reports outside the published directory. Use synthetic examples only. A browser test must intercept inquiries and block external requests.

These POSIX shell commands assume a fresh output directory and the assembled local build. Replace the axe-core path with the installed file. Run all 15 JavaScript checks and the spreadsheet and model checks first. The memo check below completes the 18 non-matrix checks. The loop discovers 57 browser checks per engine in this revision. Keep the browser binaries matched to the installed Playwright version.

```sh
set -eu
proof=$(mktemp -d)
printf 'Review directory %s\n' "$proof"
python3 check_site.py ss-public --out "$proof/site" --widths 320 390 768 1280 --axe /path/to/axe.min.js
for test in check_*.cjs
do
    case "$test" in
        check_lines.cjs) node "$test" 25000 ;;
        *) node "$test" ;;
    esac
done
python3 check_sheets.py ss-public
python3 check_models.py ss-public --out "$proof/models.json" --count 1000
for engine in chromium webkit firefox
do
    for test in check_*.py
    do
        case "$test" in
            check_site.py|check_sheets.py|check_models.py|check_memo.py) continue ;;
        esac
        python3 "$test" ss-public --engines "$engine"
    done
done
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

For a quick check, run three cold Lighthouse mobile tests per homepage in alternating language order. For a full comparison, pair both builds on mobile and desktop, repeat five times on the homepages and three times on other pages, and keep browser version, extensions, cache, network and CPU settings constant. Compare median performance, largest contentful paint and bytes transferred under matching conditions. Confirm the mobile harbor image decodes, the original WebP remains available and the bookshelf still works after scrolling with reduced motion enabled.

When checking the photographs, include widths of 767, 784, 844, 864, 865, 900 and 1,024 CSS pixels. Repeat with text enlarged to 200% in both languages. Check the assessment introduction, renewal label, both service links and the book counter. Test the first, previous, next and wrapped book positions. Confirm the spoken status includes both the position and title. Screenshots at three standard widths can miss these intermediate cases.

Verify keyboard focus, zoom, reduced motion, contrast over imagery and a screen reader on a real device. Check that switching languages keeps the decision intact and only synthetic public examples appear in navigation. Review Lighthouse lab results in both languages and distinguish them from 75th-percentile field measurements. Have new users try the comparison, templates and advisory inquiry unaided.

Run `check_contact.py` on the local build. It intercepts submissions in the browser, blocks external requests and simulates a lost connection, a rejected submission, an unconfirmed activation and a successful response. A virtual clock tests a 105-second delay. Both languages are tested in narrow portrait, landscape and desktop layouts. Check that validation and language switching send nothing, double submission is blocked, failures preserve input and success clears it.

Test loading with scripts both delayed and disabled. Check that the visible page stays in place as scripts load on the contact, staffing, workbench, hub, library and academy pages. With scripting disabled the archive, direct email and calculator alternatives should remain available. Use `check_resilience.py` for the fallback and mixed-language search checks. Use `check_navigation.py` for 100% and 200% root text sizing, hit targets, keyboard menus and focus restoration. The latter is a simulation of enlarged type. Also test browser zoom on a real device.

Inspect the search data and Office bundles with `python3 check_site.py ss-public --out /tmp/ss-static --static-only`. For a manual check, search for RFP in both languages. Open a template, a playbook and a worked example and confirm that the selected card is visible. Test a missing catalog response, restore it and use the retry control. Repeat in a fresh tab after deployment to check cache behavior.

Verify actual delivery separately with authorization. Send one synthetic message per language with distinct references. Check each reference in the destination mailbox and confirm the text, topic and reply address. If delivery is uncertain, inspect the inbox and spam folder before retrying. Keep visitor data and activation links out of GitHub.

After an approved deployment check both homepages, the finder at `/hub/#guide`, the comparison at `/decision/` and their Arabic equivalents. Verify the live page assets match the build. If rollback is needed, revert the release commit through GitHub and rebuild. Keep the older single-page directory and original archives unchanged.


## Bilingual procurement tools

The original six sections under `features/` cover the prompt builder, application practice, audit, development plans, charts and reference desk. `studio_site.py` adds the bilingual routes, search records, saved entries, canonical URLs and sitemap. `frontdoor.py` links them to the homepage, lifecycle and resource pages. No AI or third-party API runs on these pages. Product guides use synthetic records. Check vendor instructions and licensing again before distributing new tutorials.

Use `check_studio.py` to exercise complete visitor paths. It checks task selection, saving and language changes, prompt export, negotiation branches, KPI calculations, evidence handling, CSV escaping, local register restoration, career paths, the roadmap, chart tables, printable downloads and unexpected requests. Run `check_startup.py` to withhold each component script, then verify that the restored plan is ready for editing. Static links remain available while data-entry controls wait for the script. The standard build has no source PDFs from the private review. Confirm bylines, rights, linked resources and any required distribution terms separately before adding original publications.

For release review, keep automated test results separate from a real phone test, assistive technology, independent first-time users and live provider checks. Exercise a real chart download, the Arabic prompt task picker, the audit register restore, navigation at text zoom, and tap targets in Safari. Verify how localized examples look in actual approved ChatGPT and Microsoft accounts with fictional inputs only.

## Interactive procurement methods

Use Python 3.10 or newer to build the site, then run the following checks from the repository root. The Node test calls the local Python executable named by PYTHON, defaulting to python. The build itself has no Node dependency.

```text
python -B build_site.py
python -B check_methods.py
node check_methods.cjs
python -B check_research.py
```

The examples and field definitions are in methods_data.py. The formulas, limits and CSV parser are in analysis_math.js. Run method_cards.py with Playwright after changing titles or artwork. The two corresponding Excel workbooks in models are prebuilt and contain six editable sheets plus a summary. If a fixture or formula changes, update both language versions of the workbook and compare their edited and default results with the web tool. The HTML generator copies only the two workbooks, their sample files, the cards and the required site assets.

Test the analysis filter, finder, empty and filled imports, duplicate rows, invalid denominators, keyboard input, comparison, reset, result export and printing in English and Arabic. Check that imports remain local and that the alternative case can be reversed. On the principles page test zero and eight hours without cover. Review 320 px layouts, both directions of language switching, reduced motion and the no-script experience. Do not submit contact requests during these checks.

The calculation and continuity pages share method_locale.js, bundled at build time. Change the interface language from both header and footer and check that rows, assumptions, pins, invalid data, undo and continuity settings survive. A failed language request must leave the original page usable. Check that edited data stays out of requests, URLs, browser storage and history state.

Run `python -B check_playback.py ss-public --engines chromium firefox webkit` with Playwright installed to verify first-tap pause, pointer and keyboard controls, and reduced motion in both directions.

## Profile film and keyboard paths

After running `python3 build_site.py`, run `python3 check_profile_film.py`, `python3 check_methods.py` and `node check_methods.cjs`. The profile check covers the nine language routes, two silent cuts, transcripts, seven subtitle files, local assets, calculator links and the person and video metadata. The keyboard checks cover the skip links on both editions of all six analysis tools.

Use a fresh browser context on `/about/#film`, `/ar/about/#film` and each translated profile. Confirm there is no movie request before play. Check both play links, pause, the keyboard slider, replay, full screen and, where present, the subtitle switch. At 8 seconds the SAR 60,000 amount should be clear of the controls and captions. Try a 320-pixel viewport, landscape and enlarged text. On a local test server, block the first video file, then both files. Check the alternate format and the transcript fallback. With scripting disabled, check the direct MP4 and transcript. The calculator link should open the same downtime example.

Verify the CV download and leadership inquiry path without sending a form. Use only sample data to test the jump to results before and after an import. For a production check, verify the video MIME types, byte ranges and the exact built files. Keep raw footage, masters, and review evidence outside the deployment directory.

## Procurement journey and maturity reviews

Use a fresh build and the same Python environment as the other Playwright checks. Run `python check_operating.py ss-public`, then repeat with `--engine firefox` and `--engine webkit` when their matching browser binaries are available. The checks use a loopback server, block outside requests and use fictional data. Keep browser reports and user files out of the deploy folder.

* Follow the 17 stages in both languages. Check the stakeholder assignments, one accountable role per activity, three sector variants, return routes and service calendar. Compare the due date with an independent working-day calculation starting the day after the trigger. Test a weekend, excluded days, a duplicate, a completion before start and a late item. A recorded review does not authorise spend.
* Compare both handover workbooks with the stage and role definitions. Recheck the four worksheets, the Arabic reading direction, editable cells, validation rules and the formulas for service dates and incompatible assignments when editing the templates. Check all 24 Word resources in both languages.
* Test each of the two assessment tracks with all zeroes, all fours, one unknown and a low essential control. A missing rating must withhold the total. Check that verification and escalation are distinct and that the sample, first assessment and reassessment remain separate. Download the 90-day plan and compare it to the visible priorities.
* Check the eight dashboard links at desktop and narrow widths. Compare the 9-column and 20-column imports, including a blank baseline, missing evidence, a documented zero, more than one order for the same event and missing effort. Unknown values must stay unknown. Confirm the view, filters and selected orders after changing language. Try an invalid replacement and confirm the previous data remains available.
* Try print preview, keyboard navigation, no scripting, reduced motion, a failed language change and recovery. Export, clear, cancel and restore a local progress file. Verify the printed journey, one-stage handover, score report, CSV downloads and safe treatment of spreadsheet formulas. Never test with actual bids or identifying records.

### Check the public release

Once the production build reports success, run `python check_published.py` from the same checkout after building locally. It makes read-only requests to ss-sphere.com and stops at the first mismatch. It compares the sitemap, both homepages, the journey, dashboard, maturity review and both handover workbooks byte for byte. The smoke test complements a full link audit and browser checks.

If the test fails, check the published revision and deployment log against the tip of the production branch. A successful Git push alone does not confirm publication. If a build was skipped, look for a newer queued or running deployment before deciding whether to retry. Preserve the last working release and avoid repeated pushes.
