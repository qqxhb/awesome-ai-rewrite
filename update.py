#!/usr/bin/env python3
"""
update.py — AI 逆向工程开源索引 · 自动更新脚本

功能：
  1. 读取 config.json 中的仓库清单与分类
  2. 调用 GitHub API 拉取每个仓库的最新元数据（star / 语言 / 更新时间 / license 等）
  3. 生成 projects.json（机器可读数据源）
  4. 重写 README.md（产品化展示页）
  5. 搜索候选仓库，可按配置规则自动收录符合条件的项目

用法：
  python3 update.py                    # 更新已有仓库 + 重写 README
  python3 update.py --discover         # 额外搜索新的候选仓库，写入 candidates.json
  python3 update.py --auto-add         # 搜索并收录符合规则的新项目，同步更新 config
  GITHUB_TOKEN=xxx python3 update.py   # 提高 GitHub API 速率限制

设计原则：只用 Python 标准库，零依赖，可在 GitHub Actions 中直接运行。
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
PROJECTS_PATH = BASE_DIR / "projects.json"
CANDIDATES_PATH = BASE_DIR / "candidates.json"
README_PATH = BASE_DIR / "README.md"

GITHUB_API_BASE = "https://api.github.com"
REQUEST_TIMEOUT = 20
# 未认证 60 次/小时，认证 5000 次/小时。这里设一个保守间隔。
SLEEP_BETWEEN_REQUESTS = 0.5


class UpdateError(RuntimeError):
    """更新无法完整执行，保留上一版索引。"""


def write_text(path: Path, content: str) -> None:
    """先写临时文件再替换，避免中断后留下半份文件。"""
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def write_json(path: Path, payload: Any) -> None:
    write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def validate_config(config: dict[str, Any]) -> None:
    categories = config.get("categories", {})
    seen = set()
    for entry in config.get("repos", []):
        name = entry.get("full_name", "")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", name) or name.lower() in seen:
            raise UpdateError(f"无效或重复的仓库名：{name}")
        if entry.get("category") not in categories:
            raise UpdateError(f"{name} 的分类不存在：{entry.get('category')}")
        seen.add(name.lower())
    settings = config.get("settings", {})
    if settings.get("sort_by", "stars") not in {"stars", "forks", "pushed_at", "updated_at"}:
        raise UpdateError("settings.sort_by 不受支持")
    if int(settings.get("readme_max_desc_length", 140)) < 1:
        raise UpdateError("readme_max_desc_length 必须大于 0")
    discovery = config.get("discovery", {})
    if int(discovery.get("min_stars", 100)) < 0:
        raise UpdateError("min_stars 不能小于 0")
    if not 1 <= int(discovery.get("max_results_per_keyword", 20)) <= 100:
        raise UpdateError("max_results_per_keyword 必须在 1 到 100 之间")
    if int(discovery.get("max_auto_add", 10)) < 0:
        raise UpdateError("max_auto_add 不能小于 0")
    sort_orders = discovery.get("sort_orders", ["stars", "updated"])
    if not sort_orders or not set(sort_orders) <= {"stars", "updated"}:
        raise UpdateError("discovery.sort_orders 只支持 stars / updated")
    for rule in discovery.get("auto_add_rules", []):
        if rule.get("category") not in categories or not rule.get("target") or not isinstance(rule.get("all_of"), list) or not rule["all_of"]:
            raise UpdateError("自动收录规则必须包含有效的 category、target 和 all_of")
        for pattern in rule["all_of"]:
            re.compile(pattern, re.IGNORECASE)
    for pattern in discovery.get("auto_exclude_patterns", []):
        re.compile(pattern, re.IGNORECASE)


def load_config() -> dict[str, Any]:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    validate_config(config)
    return config


def github_headers() -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ai-reverse-engineering-index-updater",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def request_json(path: str, *, search: bool = False) -> dict[str, Any]:
    url = f"{GITHUB_API_BASE.rstrip('/')}/{path.lstrip('/')}"
    for attempt in range(3):
        # Search API 有独立限额：认证 30 次/分钟，未认证 10 次/分钟。
        if search:
            time.sleep(2.1 if "Authorization" in github_headers() else 6.1)
        req = urllib.request.Request(url, headers=github_headers())
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if not isinstance(data, dict):
                raise UpdateError(f"GitHub 返回了无效数据：{path}")
            return data
        except urllib.error.HTTPError as exc:
            headers = exc.headers or {}
            retry = exc.code == 429 or exc.code >= 500 or (
                exc.code == 403 and (headers.get("Retry-After") or headers.get("X-RateLimit-Remaining") == "0")
            )
            try:
                delay = max(2 ** attempt, float(headers.get("Retry-After", "0")))
            except ValueError:
                delay = 2 ** attempt
            if not retry or attempt == 2 or delay > 10:
                raise UpdateError(f"GitHub HTTP {exc.code}：{path}（检查权限或 API 限额）") from exc
        except OSError as exc:
            if attempt == 2:
                raise UpdateError(f"GitHub 请求失败：{path}（{exc.reason if isinstance(exc, urllib.error.URLError) else exc}）") from exc
            delay = 2 ** attempt
        except (ValueError, UnicodeError) as exc:
            raise UpdateError(f"GitHub 返回了无效 JSON：{path}") from exc
        time.sleep(delay)
    raise UpdateError(f"GitHub 请求失败：{path}")


def fetch_repo(full_name: str) -> dict[str, Any] | None:
    """拉取单个仓库元数据，失败返回 None。"""
    try:
        data = request_json(f"repos/{full_name}")
        if not data.get("full_name") or "stargazers_count" not in data:
            raise UpdateError(f"{full_name} 的仓库元数据不完整")
        return {
            "full_name": data.get("full_name", full_name),
            "name": data.get("name", ""),
            "owner": data.get("owner", {}).get("login", ""),
            "description": data.get("description") or "",
            "html_url": data.get("html_url", ""),
            "homepage": data.get("homepage") or "",
            "stars": data.get("stargazers_count", 0),
            "forks": data.get("forks_count", 0),
            "watchers": data.get("subscribers_count", 0),
            "open_issues": data.get("open_issues_count", 0),
            "language": data.get("language") or "",
            "topics": data.get("topics") or [],
            "license": (data.get("license") or {}).get("spdx_id") or "",
            "created_at": data.get("created_at", ""),
            "updated_at": data.get("updated_at", ""),
            "pushed_at": data.get("pushed_at", ""),
            "archived": data.get("archived", False),
            "disabled": data.get("disabled", False),
            "fork": data.get("fork", False),
            "private": data.get("private", False),
            "fetch_status": "fresh",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
    except UpdateError as e:
        print(f"  ✗ {full_name} → {e}")
        return None


def load_cached_projects() -> dict[str, dict[str, Any]]:
    """加载已有的 projects.json 作为缓存，key 为 full_name。"""
    if not PROJECTS_PATH.exists():
        return {}
    try:
        with open(PROJECTS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {p["full_name"].lower(): p for p in data.get("projects", [])}
    except (ValueError, KeyError, TypeError) as exc:
        raise UpdateError("projects.json 缓存损坏，请修复后重试") from exc


def fetch_all_repos(
    repo_entries: list[dict[str, str]], cache: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    """拉取所有仓库元数据。失败时回退到缓存中的旧数据。"""
    results: list[dict[str, Any]] = []
    fresh_count = 0
    total = len(repo_entries)
    for idx, entry in enumerate(repo_entries, 1):
        full_name = entry["full_name"]
        print(f"[{idx}/{total}] 拉取 {full_name} ...")
        meta = fetch_repo(full_name)
        if meta is not None:
            fresh_count += 1
            entry["full_name"] = meta["full_name"]
            meta["category"] = entry.get("category", "")
            meta["target"] = entry.get("target", "")
            results.append(meta)
        elif full_name.lower() in cache:
            # 回退到缓存
            cached = dict(cache[full_name.lower()])
            cached["fetch_status"] = "cached"
            cached["category"] = entry.get("category", cached.get("category", ""))
            cached["target"] = entry.get("target", cached.get("target", ""))
            print(f"  ↻ {full_name} → 使用缓存数据")
            results.append(cached)
        else:
            raise UpdateError(f"{full_name} 拉取失败且没有缓存，停止更新以避免项目消失")
        time.sleep(SLEEP_BETWEEN_REQUESTS)
    if repo_entries and fresh_count == 0:
        raise UpdateError("所有仓库请求都失败，保留上一版索引")
    # 转移、改名后的仓库可能与另一个配置项指向同一项目。
    results = list({p["full_name"].lower(): p for p in results}.values())
    return results


def sort_projects(projects: list[dict[str, Any]], key: str = "stars") -> list[dict[str, Any]]:
    default = "" if key.endswith("_at") else 0
    return sorted(projects, key=lambda p: (p.get(key) or default, p["full_name"].lower()), reverse=True)


# ---------------------------------------------------------------------------
# 自动发现候选仓库
# ---------------------------------------------------------------------------

def search_repos(query: str, per_page: int = 30, sort: str = "stars") -> list[dict[str, Any]]:
    """搜索失败或结果不完整时抛错，避免把失败当成没有候选。"""
    params = urllib.parse.urlencode({"q": query, "per_page": per_page, "sort": sort, "order": "desc"})
    data = request_json(f"search/repositories?{params}", search=True)
    if data.get("incomplete_results") or not isinstance(data.get("items"), list):
        raise UpdateError(f"搜索结果不完整，保留上一次候选列表：{query}")
    return data["items"]


def candidate_allowed(item: dict[str, Any], config: dict[str, Any]) -> bool:
    discovery = config.get("discovery", {})
    name = item.get("full_name", "").lower()
    owner = name.split("/")[0]
    excluded = {n.lower() for n in discovery.get("exclude_repos", [])}
    excluded.add(config.get("project", {}).get("github_repo", "").lower())
    excluded_owners = {n.lower() for n in discovery.get("exclude_owners", [])}
    topics = {t.lower() for t in item.get("topics", [])}
    return bool(
        re.fullmatch(r"[\w.-]+/[\w.-]+", name)
        and len(item.get("description") or "") <= 1000
        and name not in excluded and owner not in excluded_owners
        and not any(item.get(flag) for flag in ("fork", "archived", "disabled", "private"))
        and item.get("stars", item.get("stargazers_count", 0)) >= int(discovery.get("min_stars", 100))
        and not topics.intersection({"awesome", "awesome-list", "awesome-lists"})
        and not name.split("/")[-1].startswith("awesome-")
    )


def classify_candidate(item: dict[str, Any], config: dict[str, Any]) -> dict[str, str] | None:
    """要求简介自身明确匹配规则，防止 Topics 堆词或跨字段拼接导致误判。"""
    if not candidate_allowed(item, config):
        return None
    license_id = item.get("license") or ""
    if isinstance(license_id, dict):
        license_id = license_id.get("spdx_id") or ""
    if license_id in {"", "NOASSERTION"}:
        return None
    text = item.get("description") or ""
    if any(re.search(pattern, text, re.IGNORECASE) for pattern in config.get("discovery", {}).get("auto_exclude_patterns", [])):
        return None
    for rule in config.get("discovery", {}).get("auto_add_rules", []):
        if all(re.search(pattern, text, re.IGNORECASE) for pattern in rule["all_of"]):
            return {"full_name": item["full_name"], "category": rule["category"], "target": rule["target"]}
    return None


def discover_candidates(config: dict[str, Any]) -> list[dict[str, Any]]:
    """合并历史待审候选；搜索失败不覆盖文件；移除已收录、被排除的项目。"""
    discovery = config.get("discovery", {})
    known = {entry["full_name"].lower() for entry in config.get("repos", [])}
    candidates: dict[str, dict[str, Any]] = {}
    if CANDIDATES_PATH.exists():
        previous = json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
        for item in previous.get("candidates", []):
            key = item["full_name"].lower()
            if key not in known and candidate_allowed(item, config):
                candidates[key] = dict(item, discovery_status="cached")
    now = datetime.now(timezone.utc).isoformat()
    for keyword in discovery.get("keywords", []):
        query = f"{keyword} stars:>={int(discovery.get('min_stars', 100))} fork:false archived:false"
        # 同时看热门和最近更新，防止已有热门项目长期占据所有搜索名额。
        for sort in discovery.get("sort_orders", ["stars", "updated"]):
            print(f"🔍 搜索关键词: {keyword}（{sort}）")
            for item in search_repos(query, per_page=int(discovery.get("max_results_per_keyword", 20)), sort=sort):
                key = item.get("full_name", "").lower()
                if key in known:
                    continue
                if not candidate_allowed(item, config):
                    candidates.pop(key, None)
                    continue
                old = candidates.get(key, {})
                candidates[key] = {
                    "full_name": item["full_name"],
                    "description": item.get("description") or "",
                    "stars": item.get("stargazers_count", 0),
                    "language": item.get("language") or "",
                    "html_url": item.get("html_url", ""),
                    "updated_at": item.get("updated_at", ""),
                    "pushed_at": item.get("pushed_at", ""),
                    "topics": item.get("topics") or [],
                    "license": (item.get("license") or {}).get("spdx_id") or "",
                    "first_seen_at": old.get("first_seen_at", now),
                    "last_seen_at": now,
                    "discovery_status": "fresh",
                    "matched_queries": sorted(set(old.get("matched_queries", [])) | {keyword}),
                }
    return sort_projects(list(candidates.values()))


def promote_candidates(
    candidates: list[dict[str, Any]], config: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """验证当前元数据后收录，返回已验证的新项目及剩余候选。"""
    added = []
    remaining = []
    known = {entry["full_name"].lower() for entry in config["repos"]}
    limit = int(config.get("discovery", {}).get("max_auto_add", 10))
    for item in candidates:
        rule = classify_candidate(item, config) if item.get("discovery_status") == "fresh" else None
        if rule is None or len(added) >= limit:
            remaining.append(item)
            continue
        meta = fetch_repo(item["full_name"])
        time.sleep(SLEEP_BETWEEN_REQUESTS)
        entry = classify_candidate(meta, config) if meta is not None else None
        if entry is None:
            remaining.append(item)
            continue
        key = meta["full_name"].lower()
        if key in known:
            continue
        known.add(key)
        config["repos"].append(entry)
        meta.update(category=entry["category"], target=entry["target"])
        added.append(meta)
        print(f"  ＋ 收录 {meta['full_name']} → {entry['category']}")
    return added, remaining


def write_candidates(candidates: list[dict[str, Any]]) -> None:
    write_json(CANDIDATES_PATH, {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(candidates),
        "note": "未自动收录的候选。审核后可加入 config.json；拒绝的项目加入 discovery.exclude_repos。cached 表示本轮未重新搜索到，不能视为最新数据。",
        "candidates": candidates,
    })
    print(f"✓ 已写入 {CANDIDATES_PATH.name}（{len(candidates)} 个待审核候选）")


def write_projects_json(projects: list[dict[str, Any]], config: dict[str, Any]) -> None:
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "project": config.get("project", {}),
        "total": len(projects),
        "total_stars": sum(p.get("stars", 0) for p in projects),
        "projects": projects,
    }
    payload["fresh_count"] = sum(p.get("fetch_status") == "fresh" for p in projects)
    payload["cached_count"] = sum(p.get("fetch_status") == "cached" for p in projects)
    write_json(PROJECTS_PATH, payload)
    print(f"✓ 已写入 {PROJECTS_PATH.name}（{len(projects)} 个项目）")


# ---------------------------------------------------------------------------
# README 渲染
# ---------------------------------------------------------------------------

def fmt_stars(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1000:
        return f"{n / 1000:.1f}k"
    return str(n)


def fmt_date(iso: str) -> str:
    """把 ISO 时间转成 'YYYY-MM-DD'。"""
    if not iso:
        return "-"
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except ValueError:
        return iso[:10]


def truncate(text: str, max_len: int) -> str:
    text = (text or "").replace("\n", " ").strip()
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def table_text(value: str) -> str:
    return " ".join(str(value).split()).replace("&", "&amp;").replace("<", "&lt;").replace(
        ">", "&gt;"
    ).replace("|", "&#124;").replace("[", "&#91;").replace(
        "]", "&#93;"
    ).replace("`", "&#96;").replace("*", "&#42;").replace("_", "&#95;")


def render_category_section(
    cat_key: str, cat_meta: dict[str, Any], projects: list[dict[str, Any]], max_desc: int
) -> str:
    cat_projects = [p for p in projects if p.get("category") == cat_key]
    if not cat_projects:
        return ""
    lines: list[str] = []
    lines.append(f'<a id="category-{cat_key}"></a>')
    lines.append("")
    lines.append(f"## {cat_meta.get('name', cat_key)}")
    lines.append("")
    if cat_meta.get("description"):
        lines.append(f"> {cat_meta['description']}")
        lines.append("")
    lines.append(f"共 **{len(cat_projects)}** 个项目。")
    lines.append("")
    lines.append("| 项目 | 对标 | 简介 | ⭐ | 语言 | License | 最近代码推送 |")
    lines.append("| --- | --- | --- | ---: | --- | --- | --- |")
    for p in cat_projects:
        name = p["full_name"]
        link = f"https://github.com/{name}"
        target = table_text(p.get("target") or "-")
        desc = table_text(truncate(p.get("description", ""), max_desc) or "-")
        stars = fmt_stars(p.get("stars", 0))
        lang = table_text(p.get("language") or "-")
        lic = table_text(p.get("license") or "-")
        updated = fmt_date(p.get("pushed_at") or "")
        status = (" · 已归档" if p.get("archived") else "") + (" · 缓存" if p.get("fetch_status") == "cached" else "")
        lines.append(
            f"| [`{name}`]({link}){status} | {target} | {desc} | {stars} | {lang} | {lic} | {updated} |"
        )
    lines.append("")
    return "\n".join(lines)


def render_readme(config: dict[str, Any], projects: list[dict[str, Any]], generated_at: str | None = None) -> str:
    proj = config.get("project", {})
    settings = config.get("settings", {})
    max_desc = int(settings.get("readme_max_desc_length", 140))
    categories = config.get("categories", {})
    total = len(projects)
    total_stars = sum(p.get("stars", 0) for p in projects)
    generated_at = generated_at or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # 统计语言分布 top 5
    lang_count: dict[str, int] = {}
    for p in projects:
        lang = p.get("language") or "Unknown"
        lang_count[lang] = lang_count.get(lang, 0) + 1
    top_langs = sorted(lang_count.items(), key=lambda x: x[1], reverse=True)[:5]

    # 按 star 排序的前 10
    top10 = sort_projects(projects, "stars")[:10]

    out: list[str] = []

    # Hero
    out.append(f"# {proj.get('name', 'AI 逆向工程开源索引')}")
    out.append("")
    out.append(f"> {proj.get('tagline', '')}")
    out.append("")
    out.append(proj.get("description", ""))
    out.append("")

    # 徽标
    gh_repo = proj.get("github_repo", "")
    out.append(
        f"![项目数](https://img.shields.io/badge/项目数-{total}-brightgreen) "
        f"![总 Stars](https://img.shields.io/badge/总_Stars-{fmt_stars(total_stars)}-yellow) "
        f"![更新时间](https://img.shields.io/badge/更新-{generated_at.replace(' ', '%20')}-blue)"
    )
    if gh_repo:
        workflow_url = f"https://github.com/{gh_repo}/actions/workflows/update.yml"
        out[-1] += f" [![自动更新]({workflow_url}/badge.svg)]({workflow_url})"
    out.append("")

    if gh_repo:
        out.append(f"**GitHub 仓库**：[{gh_repo}](https://github.com/{gh_repo})")
        out.append("")

    # 数据概览
    out.append("## 📊 数据概览")
    out.append("")
    out.append(f"- 📦 收录项目：**{total}**")
    out.append(f"- ⭐ 累计 Stars：**{fmt_stars(total_stars)}**")
    out.append(f"- 🔠 主流语言：{', '.join(f'{l} ({c})' for l, c in top_langs)}")
    cached_count = sum(p.get("fetch_status") == "cached" for p in projects)
    if cached_count:
        out.append(f"- ⚠️ 本轮有 **{cached_count}** 个项目请求失败，保留旧数据并标注「缓存」；数据抓取时间见 projects.json 的 fetched_at。")
    out.append("- 🕒 表格时间为最近代码推送时间（UTC）；已归档项目单独标注。")
    out.append("")

    # 🔥 热门 TOP 10
    out.append("## 🔥 热门 TOP 10（按 Stars）")
    out.append("")
    out.append("| # | 项目 | ⭐ | 语言 | 对标 |")
    out.append("| ---: | --- | ---: | --- | --- |")
    for i, p in enumerate(top10, 1):
        name = p["full_name"]
        link = f"https://github.com/{name}"
        stars = fmt_stars(p.get("stars", 0))
        lang = table_text(p.get("language") or "-")
        target = table_text(p.get("target") or "-")
        out.append(f"| {i} | [`{name}`]({link}) | {stars} | {lang} | {target} |")
    out.append("")

    # 分类索引
    out.append("## 📚 分类索引")
    out.append("")
    toc = []
    for cat_key, cat_meta in categories.items():
        cnt = sum(1 for p in projects if p.get("category") == cat_key)
        if cnt == 0:
            continue
        anchor = f"category-{cat_key}"
        toc.append(f"- [{cat_meta.get('name', cat_key)}](#{anchor})（{cnt}）")
    out.extend(toc)
    out.append("")

    # 各分类详情
    for cat_key, cat_meta in categories.items():
        section = render_category_section(cat_key, cat_meta, projects, max_desc)
        if section:
            out.append(section)

    # 工作原理
    out.append("## ⚙️ 工作原理")
    out.append("")
    out.append(
        "本仓库**不部署任何服务**，一切基于 GitHub 原生能力：\n"
        "\n"
        "1. **`config.json`** — 仓库清单、分类、搜索关键词与自动收录规则；人工收录和自动收录共用这份清单。\n"
        "2. **`update.py`** — 纯 Python 标准库脚本，搜索新项目、按规则收录，并拉取仓库元数据。\n"
        "3. **`projects.json`** — 机器可读的数据源（脚本自动生成）。\n"
        "4. **`candidates.json`** — 待审核候选；保留历史候选、搜索来源和发现时间，已收录项目自动移出。\n"
        "5. **`README.md`** — 由脚本根据数据自动重写，呈现给人看。\n"
        "6. **`.github/workflows/update.yml`** — 每日 UTC 00:00（北京时间 08:00）搜索并自动收录项目、提交索引；修改脚本或配置时先运行检查，也支持手动触发。"
    )
    out.append("")

    # 手动更新
    out.append("## 🔄 手动更新")
    out.append("")
    out.append("```bash")
    out.append("# 可选：设置 token 提高速率限制（未认证 60 次/小时，认证 5000 次/小时）")
    out.append("# export GITHUB_TOKEN=ghp_xxx")
    out.append("")
    out.append("python3 update.py                 # 更新已有仓库 + 重写 README")
    out.append("python3 update.py --discover      # 搜索候选，暂不自动收录")
    out.append("python3 update.py --auto-add      # 搜索并收录符合规则的新项目，更新 config 与索引")
    out.append("python3 update.py --check         # 离线检查配置与已生成的数据")
    out.append("python3 -m unittest discover -s tests -v")
    out.append("```")
    out.append("")

    out.append("## 🔎 自动收录与候选审核")
    out.append("")
    out.append(
        "定时任务运行 `python3 update.py --auto-add`，同时按 Stars 和最近更新时间搜索。"
        "只有简介本身明确匹配 `discovery.auto_add_rules`、达到 `min_stars`、"
        "有可识别开源 License 的非 Fork、非归档项目才会自动收录；每轮最多 `max_auto_add` 个。"
        "规则匹配是启发式筛选，不能保证项目质量或 clean-room 声明的真实性。\n\n"
        "异常超长简介、资源合集会被过滤；`auto_exclude_patterns` 可阻止教程、反逆向防护等用途不符的项目自动收录。\n\n"
        "未满足规则的项目保留在 [`candidates.json`](./candidates.json) 中，人工确认分类和对标后加入 `repos`；"
        "不想再次看到的项目加入 `discovery.exclude_repos`，也可通过 `exclude_owners` 排除作者。"
        "候选的 `discovery_status: cached` 表示本轮搜索未重新命中；自动收录仅处理本轮命中且重新验证成功的项目。\n\n"
        "搜索失败或所有仓库拉取失败时，脚本返回非零状态并保留原索引；部分仓库失败时使用缓存并明确标注。"
        "GitHub Search 有独立速率限制，脚本会控制请求间隔并有限重试。"
    )
    out.append("")

    # 贡献
    out.append("## 🙋 贡献")
    out.append("")
    out.append(
        "想新增一个项目？只需两步：\n"
        "\n"
        "1. 在 [`config.json`](./config.json) 的 `repos` 数组里追加一项：\n"
        "   ```json\n"
        '   { "full_name": "owner/repo", "category": "creative", "target": "对标产品" }\n'
        "   ```\n"
        "   `category` 取值见 `categories` 字段；`target` 写它逆向/重写的对象。\n"
        "2. 运行 `python3 update.py` 重新生成 `projects.json` 与 `README.md`，然后提交 PR。\n"
        "\n"
        "收录标准：AI 辅助软件逆向工具、clean-room 软件重写、应用复制框架及闭源 AI API 逆向实现。不收录通用安全资源合集、纯模型权重仓库或无关传统克隆项目。"
    )
    out.append("")

    # 免责声明
    out.append("## ⚠️ 免责声明")
    out.append("")
    out.append(
        "本仓库仅做**信息聚合索引**，不托管任何被逆向项目的源码或二进制。"
        "所列项目均为其作者的开源成果，请遵守各项目自身的 License 与适用法律。"
        "clean-room 重写不等于侵权，但使用者应自行评估法律风险。"
    )
    out.append("")

    return "\n".join(out)


def write_readme(content: str) -> None:
    write_text(README_PATH, content)
    print(f"✓ 已重写 {README_PATH.name}")


def check_local_data(config: dict[str, Any]) -> None:
    """离线校验用于 PR / CI，不因网络故障误报。"""
    if not config.get("repos"):
        raise UpdateError("config.json 中没有 repos")
    if PROJECTS_PATH.exists():
        payload = json.loads(PROJECTS_PATH.read_text(encoding="utf-8"))
        projects = payload["projects"]
        if payload["total"] != len(projects) or payload["total_stars"] != sum(p["stars"] for p in projects):
            raise UpdateError("projects.json 汇总与项目数据不一致")
        seen = set()
        for project in projects:
            name = project["full_name"].lower()
            if name in seen or project.get("category") not in config["categories"]:
                raise UpdateError(f"projects.json 存在重复项目或无效分类：{name}")
            seen.add(name)
    if CANDIDATES_PATH.exists():
        payload = json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
        if payload["total"] != len(payload["candidates"]):
            raise UpdateError("candidates.json 汇总与候选数据不一致")


def main() -> int:
    global GITHUB_API_BASE
    parser = argparse.ArgumentParser(description="AI 逆向工程开源索引 · 自动更新脚本")
    parser.add_argument("--discover", action="store_true", help="搜索新候选仓库，不自动收录")
    parser.add_argument("--auto-add", action="store_true", help="搜索并按规则自动收录新项目")
    parser.add_argument("--check", action="store_true", help="仅离线校验配置与数据，不请求 API、不写文件")
    args = parser.parse_args()
    try:
        config = load_config()
        check_local_data(config)
        if args.check:
            print("✓ 配置与数据校验通过")
            return 0
        GITHUB_API_BASE = config.get("settings", {}).get("github_api_base", GITHUB_API_BASE)
        original_config = copy.deepcopy(config)
        repo_entries = config["repos"]
        print(f"▶ 开始更新，共 {len(repo_entries)} 个已有仓库...")
        if not (os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")):
            print("  ℹ 未设置 GITHUB_TOKEN，核心 API 60 次/小时，搜索 API 10 次/分钟")

        # 所有网络步骤完成后再写文件，失败时不产生空索引或清空候选。
        candidates = None
        if args.discover or args.auto_add:
            candidates = discover_candidates(config)
        projects = fetch_all_repos(repo_entries, load_cached_projects())
        # 同步仓库改名 / 转移后的 canonical name，并清理重定向导致的重复项。
        config["repos"] = list({entry["full_name"].lower(): entry for entry in repo_entries}.values())
        added = []
        if args.auto_add:
            # 原名称在搜索结果中出现时，也不能重复收录。
            known = {entry["full_name"].lower() for entry in original_config["repos"] + config["repos"]}
            candidates = [c for c in candidates if c["full_name"].lower() not in known]
            added, candidates = promote_candidates(candidates, config)
            projects.extend(added)
        projects = sort_projects(projects, config.get("settings", {}).get("sort_by", "stars"))
        validate_config(config)
        readme = render_readme(config, projects)

        if config != original_config:
            write_json(CONFIG_PATH, config)
        write_projects_json(projects, config)
        write_readme(readme)
        if candidates is not None:
            known = {entry["full_name"].lower() for entry in config["repos"]}
            write_candidates([c for c in candidates if c["full_name"].lower() not in known])
        fresh_count = sum(p.get("fetch_status") == "fresh" for p in projects)
        cached_count = sum(p.get("fetch_status") == "cached" for p in projects)
        print(f"\n✅ 完成：新增 {len(added)}，最新数据 {fresh_count}，缓存回退 {cached_count}，共 {len(projects)} 个项目")
        return 0
    except (UpdateError, OSError, ValueError, KeyError, TypeError, re.error) as exc:
        print(f"✗ 更新失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
