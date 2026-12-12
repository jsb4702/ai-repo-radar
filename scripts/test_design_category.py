#!/usr/bin/env python3
"""
CAD·3D-Modeling 분류와 가짜 설치 repo 거름 회귀 테스트 — 표준 라이브러리만
(실행: python3 scripts/test_design_category.py)

입력값은 2026-12-12 깃허브 실제 응답의 별·fork·언어·경과일을 옮긴 것이다.
걸러야 하는 쪽은 저장소 이름을 가명으로 바꿨다.
"""
import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from unittest import mock

import fetch_repos
from categories import CATEGORIES, DESIGN_CATEGORIES, SEED_TOPICS, classify, looks_fake


def repo(name, stars=100, forks=20, lang="Python", topics=(), desc="", age=400):
    created = (datetime.now(timezone.utc) - timedelta(days=age)).strftime("%Y-%m-%dT00:00:00Z")
    return {
        "full_name": name, "html_url": f"https://github.com/{name}", "description": desc,
        "stargazers_count": stars, "forks_count": forks, "language": lang,
        "topics": list(topics), "license": {"spdx_id": "MIT"}, "created_at": created,
        "pushed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00Z"),
        "archived": False, "open_issues_count": 0,
    }


class ClassifyTest(unittest.TestCase):
    def test_cad_and_3d_topics(self):
        self.assertEqual(classify(["cad", "opencascade"], ""), "CAD")
        self.assertEqual(classify(["gaussian-splatting", "computer-vision"], ""), "3D-Modeling")

    def test_cad_mcp_goes_to_cad_not_mcp(self):
        self.assertEqual(classify(["mcp", "solidworks"], ""), "CAD")
        self.assertEqual(classify(["mcp-server", "blender"], ""), "3D-Modeling")

    def test_security_still_first(self):
        self.assertEqual(classify(["ai-security", "cad"], ""), "Security")

    def test_untagged_repo_by_description(self):
        self.assertEqual(classify([], "This MCP server integrates with SolidWorks API"), "CAD")
        self.assertEqual(classify([], "Open-source parametric 3D CAD for makers"), "CAD")
        self.assertEqual(classify([], "Fast mesh to 3D gaussian splat conversion"), "3D-Modeling")

    def test_short_word_needs_word_boundary(self):
        for desc in ("An academic search tool", "Caddy as a reverse proxy for Docker",
                     "KiCAD boards", "Brevity in writing", "A decade of data", "BlenderBot chat"):
            self.assertNotIn(classify([], desc), DESIGN_CATEGORIES, desc)

    def test_loose_3d_words_do_not_steal(self):
        self.assertEqual(classify(["point-cloud", "robotics"], ""), "Robotics")
        self.assertEqual(classify(["nerf", "computer-vision"], ""), "Vision")
        self.assertEqual(classify(["3d-printing", "robotics"], ""), "Robotics")
        self.assertEqual(classify(["point-cloud"], ""), "3D-Modeling")
        self.assertEqual(classify(["3d-printing"], ""), "3D-Modeling")

    def test_every_design_seed_lands_in_design(self):
        start = SEED_TOPICS.index("cad")
        for t in SEED_TOPICS[start:]:
            self.assertIn(classify([t], ""), DESIGN_CATEGORIES, t)

    def test_design_names_exist(self):
        self.assertTrue(DESIGN_CATEGORIES <= {c for c, _, _ in CATEGORIES})


class LooksFakeTest(unittest.TestCase):
    def test_fake_install_pages(self):
        self.assertTrue(looks_fake(repo("x/cad-3d-engineering-suite", 108, 0, "HTML"), 3))
        self.assertTrue(looks_fake(repo("x/sketchup-pro", 70, 0, "C++",
                                        ["how-to-install-sketchup"]), 29))
        self.assertTrue(looks_fake(repo("x/solidworks-crack", 333, 24, None, ["crack"]), 900))
        self.assertTrue(looks_fake(repo("x/zbrush", 166, 30, "C", ["zbrush-crack-2026"]), 15))

    def test_sourceless_addon_from_throwaway_owner(self):
        self.assertTrue(looks_fake(repo("somerandomname1974/blender-addon", 685, 31, None), 31))

    def test_real_repos_pass(self):
        self.assertFalse(looks_fake(repo("Sandflow-ai/sand3d", 2586, 278, "HTML"), 39))
        self.assertFalse(looks_fake(repo("Halley-Lab/Awesome-3D-Coding", 201, 17, None), 22))
        self.assertFalse(looks_fake(repo("FreeCAD/FreeCAD", 30000, 5000, "C++"), 5000))
        self.assertFalse(looks_fake(repo("matnoel/easyfea", 151, 1, "Python",
                                         ["crack-propagation"]), 1900))


class FetchMainTest(unittest.TestCase):
    """문구 검색 결과는 CAD·3D 로 분류된 것만, 가짜는 빼고 저장한다."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.out = f"{self.tmp}/repos.json"
        for p, v in [("OUT_PATH", self.out), ("SEED_TOPICS", ["cad"]), ("SEED_PHRASES", ["CAD"])]:
            patcher = mock.patch.object(fetch_repos, p, v)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = mock.patch.object(fetch_repos.time, "sleep")
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_main(self):
        by_topic = [repo("a/good-cad", topics=["cad"]),
                    repo("b/fake-cad", 108, 0, "HTML", ["cad"], age=3)]
        by_phrase = [repo("c/untagged", desc="Parametric CAD in Rust"),
                     repo("caddyserver/caddy", 80000, 5000, "Go", desc="HTTP web server")]
        log = io.StringIO()
        with mock.patch.object(fetch_repos, "search_topic", return_value=by_topic), \
             mock.patch.object(fetch_repos, "search_phrase", return_value=by_phrase), \
             redirect_stdout(log):
            fetch_repos.main()
        with open(self.out, encoding="utf-8") as f:
            saved = {r["name"]: r["category"] for r in json.load(f)["repos"]}
        self.assertEqual(saved, {"a/good-cad": "CAD", "c/untagged": "CAD"})
        self.assertIn("b/fake-cad", log.getvalue(), "뺀 repo 는 로그에 남아야 한다")


if __name__ == "__main__":
    unittest.main(verbosity=2)
