import copy
import io
import json
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import update


def candidate(name="new/tool", **overrides):
    item = {
        "full_name": name,
        "description": "AI-powered reverse engineering assistant for Ghidra binaries",
        "stars": 500,
        "license": "MIT",
        "topics": ["reverse-engineering", "mcp"],
        "discovery_status": "fresh",
        "fetch_status": "fresh",
        "fetched_at": "2026-12-01T00:00:00Z",
        "pushed_at": "2026-11-01T00:00:00Z",
        "updated_at": "2026-12-01T00:00:00Z",
    }
    item.update(overrides)
    return item


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        for key in ("CONFIG_PATH", "PROJECTS_PATH", "CANDIDATES_PATH", "README_PATH"):
            patcher = patch.object(update, key, Path(self.temp.name) / getattr(update, key).name)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.config = json.loads((update.BASE_DIR / "config.json").read_text())
        self.config["repos"] = [{"full_name": "old/tool", "category": "re-tooling", "target": "Ghidra"}]
        self.config["discovery"]["keywords"] = ['"reverse engineering" AI']
        update.write_json(update.CONFIG_PATH, self.config)
        for target in ("stdout", "stderr"):
            patcher = redirect_stdout(io.StringIO()) if target == "stdout" else redirect_stderr(io.StringIO())
            patcher.__enter__()
            self.addCleanup(patcher.__exit__, None, None, None)
        sleeper = patch.object(update.time, "sleep")
        self.sleep = sleeper.start()
        self.addCleanup(sleeper.stop)

    def run_main(self, *args):
        with patch("sys.argv", ["update.py", *args]):
            return update.main()

    def search_item(self, name="new/tool", **overrides):
        item = candidate(name)
        item["stargazers_count"] = item.pop("stars")
        item["license"] = {"spdx_id": "MIT"}
        item.update(overrides)
        return item

    def test_auto_add_updates_config_projects_readme_and_removes_candidate(self):
        def fetch(name):
            return candidate(name)

        with patch.object(update, "search_repos", return_value=[self.search_item()]), patch.object(update, "fetch_repo", side_effect=fetch):
            self.assertEqual(self.run_main("--auto-add"), 0)
        config = json.loads(update.CONFIG_PATH.read_text())
        self.assertEqual([e["full_name"] for e in config["repos"]], ["old/tool", "new/tool"])
        self.assertEqual(config["repos"][-1]["category"], "re-tooling")
        projects = json.loads(update.PROJECTS_PATH.read_text())
        self.assertEqual(projects["total"], 2)
        self.assertEqual(projects["fresh_count"], 2)
        self.assertIn("new/tool", update.README_PATH.read_text())
        self.assertEqual(json.loads(update.CANDIDATES_PATH.read_text())["total"], 0)
        # 第二次执行不会重复收录，也不会为已知项目浪费额外验证请求。
        with patch.object(update, "search_repos", return_value=[self.search_item()]), patch.object(update, "fetch_repo", side_effect=fetch) as fetch_mock:
            self.assertEqual(self.run_main("--auto-add"), 0)
        self.assertEqual(fetch_mock.call_count, 2)
        self.assertEqual(len(json.loads(update.CONFIG_PATH.read_text())["repos"]), 2)

    def test_discover_only_preserves_history_and_does_not_promote(self):
        update.write_json(update.CANDIDATES_PATH, {"total": 2, "candidates": [candidate("older/tool"), candidate("OLD/TOOL")]})
        with patch.object(update, "search_repos", return_value=[self.search_item()]), patch.object(update, "fetch_repo", return_value=candidate("old/tool")):
            self.assertEqual(self.run_main("--discover"), 0)
        self.assertEqual(len(json.loads(update.CONFIG_PATH.read_text())["repos"]), 1)
        candidates = json.loads(update.CANDIDATES_PATH.read_text())["candidates"]
        self.assertEqual({c["full_name"] for c in candidates}, {"older/tool", "new/tool"})
        old = next(c for c in candidates if c["full_name"] == "older/tool")
        self.assertEqual(old["discovery_status"], "cached")

    def test_discovery_queries_include_filters_and_both_sorts(self):
        with patch.object(update, "search_repos", return_value=[]) as search:
            update.discover_candidates(self.config)
        self.assertEqual({c.kwargs["sort"] for c in search.call_args_list}, {"stars", "updated"})
        for call in search.call_args_list:
            self.assertIn("stars:>=100 fork:false archived:false", call.args[0])

    def test_search_failure_preserves_all_files_and_fails(self):
        update.write_json(update.CANDIDATES_PATH, {"total": 1, "candidates": [candidate()]})
        update.README_PATH.write_text("original README")
        before = {p.name: p.read_bytes() for p in Path(self.temp.name).iterdir()}
        with patch.object(update, "search_repos", side_effect=update.UpdateError("rate limit")):
            self.assertEqual(self.run_main("--auto-add"), 1)
        self.assertEqual(before, {p.name: p.read_bytes() for p in Path(self.temp.name).iterdir()})

    def test_uncached_failure_preserves_index(self):
        update.README_PATH.write_text("original")
        with patch.object(update, "fetch_repo", return_value=None):
            self.assertEqual(self.run_main(), 1)
        self.assertEqual(update.README_PATH.read_text(), "original")
        self.assertFalse(update.PROJECTS_PATH.exists())

    def test_cache_fallback_case_insensitive_and_all_failed_is_error(self):
        old = candidate("OLD/TOOL", category="re-tooling", target="Ghidra")
        cache = {"old/tool": old}
        with patch.object(update, "fetch_repo", return_value=None):
            with self.assertRaises(update.UpdateError):
                update.fetch_all_repos(self.config["repos"], cache)
        entries = self.config["repos"] + [{"full_name": "fresh/tool", "category": "re-tooling"}]
        with patch.object(update, "fetch_repo", side_effect=[None, candidate("fresh/tool")]):
            result = update.fetch_all_repos(entries, cache)
        self.assertEqual(result[0]["fetch_status"], "cached")
        self.assertEqual(result[0]["fetched_at"], old["fetched_at"])
        self.assertEqual(old["fetch_status"], "fresh")

    def test_filters_and_classification_do_not_accept_irrelevant_clones(self):
        self.assertEqual(update.classify_candidate(candidate(), self.config)["category"], "re-tooling")
        for changes in (
            {"fork": True}, {"archived": True}, {"disabled": True}, {"private": True},
            {"stars": 99}, {"license": ""}, {"license": "NOASSERTION"},
            {"topics": ["awesome-list"]}, {"full_name": "other/awesome-tools"},
            {"description": "Clean-room reimplementation of Half-Life", "topics": []},
            {"description": "AI security resource collection for Claude Code with reverse engineering exercises", "topics": []},
        ):
            with self.subTest(changes=changes):
                self.assertIsNone(update.classify_candidate(candidate(**changes), self.config))
        self.config["discovery"]["exclude_owners"] = ["NEW"]
        self.assertFalse(update.candidate_allowed(candidate(), self.config))
        self.config["discovery"]["exclude_owners"] = []
        self.config["discovery"]["exclude_repos"] = ["NEW/TOOL"]
        self.assertFalse(update.candidate_allowed(candidate(), self.config))

    def test_category_rules(self):
        for description, category in (
            ("An open-source clean-room reimplementation of Photoshop", "creative"),
            ("Reverse engineered API for Suno music", "audio-gen"),
            ("Reverse engineered Midjourney API", "image-gen"),
            ("Reverse engineered Sora API", "video-gen"),
            ("Reverse-engineered Gemini API", "api-reverse"),
            ("Reverse-engineered Claude Code runtime", "agent"),
            ("AI agents that reverse engineer any app", "replication"),
        ):
            with self.subTest(description=description):
                result = update.classify_candidate(candidate(description=description, topics=[]), self.config)
                self.assertEqual(result["category"], category)

    def test_real_world_keyword_noise_stays_out_of_index(self):
        for description, topics in (
            ("Unrelated resource text " * 100 + "AI reverse engineering Ghidra", []),
            ("Blue Defense MCP server protecting binaries against AI reverse-engineering agents", ["ghidra"]),
            ("36章AI Agent全栈课程：从ReAct循环到Claude Code逆向、MCP协议", []),
            ("兼容 Claude Code 的中文技能，用于重写、润色或审阅中文博客", []),
            ("AI reverse engineering workspace", ["reverse-engineering-agent", "claude-code"]),
            ("Professional AI workspace for reverse engineering and binary analysis with Claude Code, DeepSeek and Web/API security assessment", []),
        ):
            with self.subTest(description=description[:80]):
                result = update.classify_candidate(candidate(description=description, topics=topics), self.config)
                # 正常逆向工作台可以收录，但不能因为标签拼接被分到 Claude Code 重写。
                if description == "AI reverse engineering workspace":
                    self.assertEqual(result["category"], "re-tooling")
                elif "binary analysis" in description:
                    self.assertEqual(result["category"], "re-tooling")
                else:
                    self.assertIsNone(result)

    def test_auto_add_limit_and_failed_revalidation_keep_candidates(self):
        self.config["discovery"]["max_auto_add"] = 1
        items = [candidate("bad/tool"), candidate("good/tool"), candidate("next/tool")]
        with patch.object(update, "fetch_repo", side_effect=[candidate("bad/tool", archived=True), candidate("good/tool")]):
            added, remaining = update.promote_candidates(items, self.config)
        self.assertEqual([p["full_name"] for p in added], ["good/tool"])
        self.assertEqual([p["full_name"] for p in remaining], ["bad/tool", "next/tool"])

    def test_cached_candidates_are_never_automatically_promoted(self):
        with patch.object(update, "fetch_repo") as fetch:
            added, remaining = update.promote_candidates([candidate(discovery_status="cached")], self.config)
        self.assertEqual(added, [])
        self.assertEqual(len(remaining), 1)
        fetch.assert_not_called()

    def test_redirect_aliases_are_deduplicated_and_saved(self):
        self.config["repos"].append({"full_name": "renamed/tool", "category": "re-tooling", "target": "Ghidra"})
        update.write_json(update.CONFIG_PATH, self.config)
        with patch.object(update, "fetch_repo", return_value=candidate("renamed/tool")):
            self.assertEqual(self.run_main(), 0)
        self.assertEqual(json.loads(update.PROJECTS_PATH.read_text())["total"], 1)
        self.assertEqual(len(json.loads(update.CONFIG_PATH.read_text())["repos"]), 1)

    def test_render_escapes_tables_and_uses_pushed_at(self):
        item = candidate(category="re-tooling", target="IDA | Ghidra", description="x | y\n<script>bad</script> [link](https://bad) `code`", archived=True, fetch_status="cached")
        readme = update.render_readme(self.config, [item])
        row = next(line for line in readme.splitlines() if line.startswith("| [`new/tool`"))
        self.assertEqual(row.count("|"), 8)
        self.assertIn("&#124;", row)
        self.assertNotIn("<script>", row)
        self.assertIn("2026-11-01", row)
        self.assertNotIn("2026-12-01", row)
        self.assertIn("已归档", row)
        self.assertIn("缓存", row)
        self.assertIn('id="category-re-tooling"', readme)
        self.assertIn("(#category-re-tooling)", readme)
        self.assertEqual(update.fmt_stars(1_234_567), "1.2M")

    def test_invalid_config_fails_before_network_or_writes(self):
        for change in ("duplicate", "category", "pattern", "page", "sort"):
            config = copy.deepcopy(self.config)
            if change == "duplicate":
                config["repos"].append(dict(config["repos"][0], full_name="OLD/TOOL"))
            elif change == "category":
                config["repos"][0]["category"] = "unknown"
            elif change == "pattern":
                config["discovery"]["auto_add_rules"][0]["all_of"] = ["["]
            elif change == "page":
                config["discovery"]["max_results_per_keyword"] = 101
            else:
                config["settings"]["sort_by"] = "unknown"
            update.write_json(update.CONFIG_PATH, config)
            with patch.object(update, "fetch_repo") as fetch:
                self.assertEqual(self.run_main(), 1)
                fetch.assert_not_called()

    def test_check_is_read_only_and_offline(self):
        before = update.CONFIG_PATH.read_bytes()
        with patch.object(update, "request_json") as request:
            self.assertEqual(self.run_main("--check"), 0)
            request.assert_not_called()
        self.assertEqual(update.CONFIG_PATH.read_bytes(), before)
        self.assertFalse(update.PROJECTS_PATH.exists())

    def test_search_rejects_incomplete_or_invalid_results(self):
        for payload in ({"incomplete_results": True, "items": []}, {}):
            with patch.object(update, "request_json", return_value=payload):
                with self.assertRaises(update.UpdateError):
                    update.search_repos("example")
        with patch.object(update, "request_json", return_value={"items": []}) as request:
            self.assertEqual(update.search_repos("AI reverse", 30, "updated"), [])
        query = parse_qs(urlparse(request.call_args.args[0]).query)
        self.assertEqual(query["sort"], ["updated"])
        self.assertEqual(query["q"], ["AI reverse"])

    def test_http_retries_are_bounded_and_permission_errors_are_not_retried(self):
        response = io.BytesIO(b'{"items": []}')
        server_error = urllib.error.HTTPError("url", 503, "unavailable", {}, None)
        with patch.object(update.urllib.request, "urlopen", side_effect=[server_error, response]) as request:
            self.assertEqual(update.request_json("search/repositories"), {"items": []})
            self.assertEqual(request.call_count, 2)
        for code, headers, calls in ((401, {}, 1), (403, {}, 1), (429, {}, 3), (403, {"Retry-After": "60"}, 1)):
            with patch.object(update.urllib.request, "urlopen", side_effect=urllib.error.HTTPError("url", code, "error", headers, None)) as request:
                with self.assertRaises(update.UpdateError):
                    update.request_json("repos/test/test")
                self.assertEqual(request.call_count, calls)


if __name__ == "__main__":
    unittest.main()
