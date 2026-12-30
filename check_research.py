"""Run after build_site.py. Offline, standard-library research regression checks."""
import csv
import io
import json
import re
import statistics
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import research

ROOT = Path(__file__).parent / "ss-public"
BASE = "https://ss-sphere.com"


def published_csv(stem):
    path, = (ROOT / "assets/v").glob(stem + "-*.csv")
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))


class PublishedResearch(unittest.TestCase):
    def test_matched_pairs(self):
        rates = published_csv("saudi-rentals-pairs")
        self.assertEqual([int(r["with_row"]) for r in rates], list(range(64, 69)))
        deltas = []
        for row in rates:
            self.assertEqual(int(row["without_row"]) - int(row["with_row"]), 6)
            self.assertEqual(row["source_workbook"], research.WORKBOOK)
            growth = []
            for group in ("with", "without"):
                ratio = float(row[group+"_nov26"])/float(row[group+"_nov25"])
                change = (ratio - 1)*100
                self.assertAlmostEqual(change, float(row[group+"_yoy_pct"]))
                growth.append(change)
            delta = growth[0] - growth[1]
            self.assertAlmostEqual(delta, float(row["difference_pp"]))
            self.assertGreater(delta, 0)
            deltas.append(delta)
        self.assertEqual(sorted(round(d, 2) for d in deltas), [1.26, 3.14, 4.86, 6.34, 8.38])
        self.assertEqual(round(statistics.median(deltas), 2), 4.86)
        trend = published_csv("saudi-rentals-trend")
        self.assertEqual([int(r["year"]) for r in trend], [2024, 2025, 2026])
        self.assertEqual([round(float(r["with_yoy_pct"])-float(r["without_yoy_pct"]), 2)
                          for r in trend], [-0.47, 0.76, 4.93])

    def test_volume(self):
        rows = published_csv("volume-scenarios")
        expected = {(q, m) for q in range(500, 1001, 10) for m in range(500, 1001, 10)}
        self.assertEqual(len(rows), 2601)
        ties = []
        for row in rows:
            q, m, flex, fixed, saving = map(int, row.values())
            expected.remove((q, m))
            self.assertEqual(flex, 100*q)
            self.assertEqual(fixed, q*92 + max(0, m-q)*92)
            self.assertEqual(saving, flex-fixed)
            if not saving:
                ties.append((q,m))
        self.assertFalse(expected)
        self.assertEqual(ties, [(690, 750), (920, 1000)])

    def test_cases(self):
        ik = published_csv("iktva-time-series")
        self.assertEqual([(int(x["year"]),int(x["iktva_procurement_spend_pct"]),int(x["active_suppliers"]))
                          for x in ik], [(2023,65,3472),(2024,67,3512),(2025,70,3582)])
        self.assertEqual(round((3582/3472-1)*100, 2), 3.17)
        self.assertEqual(8000*100-(3000*100+5000*94+12000), 18000)
        self.assertEqual(240//12*468+720 - 240*41, 240)
        for lang in ["ar","en"]:
            file, = (ROOT/"assets/v").glob("synthetic-tender-"+lang+"-*.txt")
            sample = file.read_text("utf8")
            self.assertEqual(sample, research.sample(lang))
            self.assertEqual(re.findall(r"^([RAB]\d) \|",sample,re.M),["R1","A1","A2","B1","B2","B3"])

    def test_bilingual_routes(self):
        urls = [tag.text for tag in ET.parse(ROOT/"sitemap.xml").iterfind("./{*}url/{*}loc")]
        for lang, prefix in (("en","/"),("ar","/ar/")):
            for key in research.KEYS:
                url = BASE+prefix+key+"/"
                self.assertEqual(urls.count(url), 1)
                html = (ROOT/prefix[1:]/key/"index.html").read_text("utf8")
                # JSON-LD graphs are unordered and may also include the publisher and breadcrumbs.
                entities = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)[1])["@graph"]
                pages = [obj for obj in entities if obj.get("@id") == url+"#page"]
                self.assertEqual(len(pages), 1, url)
                graph = pages[0]
                self.assertEqual(graph["@type"], "CollectionPage" if key == research.HUB else "Article")
                self.assertEqual(graph["url"], url)
                self.assertEqual(graph["inLanguage"], lang)
                self.assertEqual(graph["author"]["@id"], BASE+"/#person")
                self.assertEqual(graph.get("citation",[]), [u for _,u in research.sources(lang,key.split("/")[-1])])
                self.assertIn('<a rel="author"', html)
                self.assertNotIn('style="',html.split('<main ',1)[1].split('</main>',1)[0])
                if key.endswith(research.AI):
                    for name in ("mark-chatgpt-", "mark-claude-", "Microsoft 365 Copilot", "Gemini for Google Workspace"):
                        self.assertIn(name,html)
                if key.endswith(research.RENT):
                    self.assertEqual(html.count('class="rs-ink"'),5)


if __name__ == "__main__":
    unittest.main()
