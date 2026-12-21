#!/usr/bin/env python3
"""Build the README dashboard from authoritative story and project files."""
from __future__ import annotations

import argparse
import html
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
START = "<!-- NOVEL_DASHBOARD:START -->"
END = "<!-- NOVEL_DASHBOARD:END -->"
FOLDERS = [
    ("人物", "story/characters"), ("地點", "story/locations"),
    ("關係", "story/relationships"), ("組織", "story/organizations"),
    ("事件", "story/events"), ("故事弧", "story/arcs"),
    ("伏筆", "story/threads"), ("章節", "story/chapters"),
    ("研究來源", "research/sources"),
]
ENTITY_INDEXES = [
    ("人物", "story/characters"),
    ("地點", "story/locations"),
    ("關係", "story/relationships"),
    ("組織", "story/organizations"),
    ("事件", "story/events"),
    ("故事弧", "story/arcs"),
    ("伏筆", "story/threads"),
    ("研究來源", "research/sources"),
]
STATUSES = {
    "NOT_STARTED": "尚未開始", "DISCUSSION": "討論中",
    "PLANNED": "已規劃", "DRAFT": "草稿", "IN_PROGRESS": "創作中",
    "AWAITING_REVIEW": "等待內容審閱", "CHANGES_REQUESTED": "等待修訂",
    "MERGED": "已合併", "COMPLETE": "已完成", "ON_HOLD": "暫停",
    "OPEN": "待確認", "PROPOSED": "提案", "CONFIRMED": "已確認",
    "SUPERSEDED": "已取代", "REJECTED": "已否決", "REVIEW": "待核實",
}


def front_matter(text: str) -> dict[str, str]:
    match = re.match(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.DOTALL)
    if not match:
        return {}
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        field_match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if field_match:
            result[field_match.group(1)] = field_match.group(2).strip().strip("'\"")
    return result


def field(path: Path, name: str) -> str:
    if not path.exists():
        return ""
    pattern = rf"^- \*\*{re.escape(name)}\*\*：(.+)$"
    match = re.search(pattern, path.read_text(encoding="utf-8"), re.MULTILINE)
    return match.group(1).strip() if match else ""


def synopsis(text: str) -> str:
    match = re.search(r"(?ms)^##\s+章節簡介\s*\n(.*?)(?=^##\s+|\Z)", text)
    if not match:
        return "尚未填寫章節簡介"
    value = re.sub(r"\s+", " ", " ".join(x.strip() for x in match.group(1).splitlines())).strip()
    if not value or (value.startswith("（") and ("待填" in value or "簡介本章" in value)):
        return "尚未填寫章節簡介"
    return value


def cell(value: str) -> str:
    return html.escape(value.replace("|", "／").replace("\r", " ").replace("\n", " ").strip())


def relative_link(path: Path) -> str:
    return quote(path.relative_to(ROOT).as_posix(), safe="/-._")


def records(relative_dir: str) -> list[tuple[str, str, str, str]]:
    directory = ROOT / relative_dir
    result = []
    if not directory.exists():
        return result
    for path in directory.rglob("*.md"):
        if path.name == "README.md":
            continue
        content = path.read_text(encoding="utf-8")
        meta = front_matter(content)
        entity_id = meta.get("id", "")
        if not re.fullmatch(r"[A-Z]{2,6}-\d{3,}", entity_id):
            continue
        display_name = meta.get("name") or meta.get("title") or entity_id
        raw_status = meta.get("status", "OPEN").upper()
        status = STATUSES.get(raw_status, raw_status)
        result.append((entity_id, display_name, status, relative_link(path)))
    result.sort(key=lambda item: (item[0], item[1]))
    return result


def entity_count(relative_dir: str) -> int:
    return len(records(relative_dir))


def render_entity_indexes() -> list[str]:
    lines = ["", "### 故事資料索引", ""]
    for label, relative_dir in ENTITY_INDEXES:
        items = records(relative_dir)
        lines += [
            "<details>",
            f"<summary>{html.escape(label)}（{len(items)}）</summary>",
            "",
        ]
        if items:
            lines += ["| ID | 名稱 | 狀態 |", "|---|---|---|"]
            for entity_id, name, status, link in items:
                lines.append(
                    f"| [{cell(entity_id)}]({link}) | {cell(name)} | {cell(status)} |"
                )
        else:
            lines.append("目前沒有已收錄資料。")
        lines += ["", "</details>", ""]
    return lines


def has_meaningful_premise() -> bool:
    premise_path = ROOT / "story/bible/premise.md"
    if not premise_path.exists():
        return False
    content = premise_path.read_text(encoding="utf-8")
    match = re.search(r"^-\s*一句話概念：\s*(.*?)\s*$", content, re.MULTILINE)
    if not match:
        return False
    value = match.group(1).strip()
    return bool(value) and not any(
        placeholder in value for placeholder in ("待討論", "待確認", "尚未設定")
    )


def render_development_guidance(active_status: str, task: str, task_goal: str) -> list[str]:
    """Render a non-binding next-step suggestion based on canonical repository state."""
    counts = {
        relative_dir: len(records(relative_dir))
        for relative_dir in (
            "story/characters", "story/locations", "story/relationships",
            "story/organizations", "story/events", "story/arcs",
            "story/threads", "story/chapters", "research/sources",
        )
    }
    chapter_count = counts["story/chapters"]
    story_asset_count = sum(
        count for key, count in counts.items() if key != "research/sources"
    )

    if active_status.upper() not in {"IDLE", "NONE", "UNKNOWN"}:
        stage = "先續接現有任務"
        next_step = "優先恢復 ACTIVE_WORK、未完成分支和開放 PR 中的工作；不要另開一條不相關的創作流程。"
        alternative = "如想暫停目前任務或改做其他事情，以使用者當前指示為準。"
        if task and task != "無":
            next_step = f"優先續接任務 {task}：{next_step}"
        if task_goal and task_goal != "無":
            alternative = f"目前任務目標：{task_goal}。{alternative}"
    elif chapter_count:
        stage = "章節創作／修訂"
        next_step = "根據已收錄章節，先判斷要續寫下一章、修訂既有章節，或檢查人物、時間線與伏筆連續性。"
        alternative = "也可以回頭調整故事架構，或暫時只討論一個新場景；不必按章節順序以外的固定關卡進行。"
    elif counts["story/arcs"]:
        stage = "故事架構"
        next_step = "檢視已有故事弧，按需要補足主要人物、關鍵事件和第一章入口，再決定要不要細化大綱。"
        alternative = "可以跳過完整架構，直接挑一個最有張力的場景試寫。"
    elif counts["story/characters"] or counts["story/relationships"]:
        stage = "人物／關係發展"
        next_step = "從已有角色出發，整理人物目標、阻力、秘密、關係變化和彼此衝突；只補足會推動故事的資料。"
        alternative = "可以讓人物關係帶出主線，也可以挑一個人物選擇直接試寫場景。"
    elif has_meaningful_premise():
        stage = "故事核心"
        next_step = "把已有的一句話概念延伸成故事引擎、核心衝突和情感主線；只確定會影響方向的部分。"
        alternative = "也可以先發展主角，或直接寫一段試讀，讓故事在實作中成形。"
    elif counts["story/locations"] or counts["story/organizations"] or counts["story/events"] or counts["story/threads"]:
        stage = "世界／場景／事件"
        next_step = "從已有的地點、組織、事件或線索中選出最重要的一項，確認它如何影響人物與衝突。"
        alternative = "可以補上相關人物與關係，也可以直接用這項素材寫一個場景。"
    elif story_asset_count:
        stage = "故事素材整理"
        next_step = "從現有素材挑一個最有吸引力的入口，連接主要衝突，或用它作為第一章起點。"
        alternative = "可以整理故事弧，也可以不再增加設定而直接開始寫場景。"
    else:
        stage = "空白起步／尋找靈感"
        next_step = "先找一個你有感覺的入口：一個畫面、一個人物、一段關係、一個矛盾、一個問題或一個結局。不必先決定完整題材、世界觀或大綱。"
        alternative = "可以請 AI 提出 3 個方向不同的故事種子；也可以從你手上的零散靈感開始，或直接試寫一個場景。"

    return [
        "",
        "### 創作引導（可跳過）",
        "",
        f"- **目前階段**：{cell(stage)}",
        f"- **建議下一步**：{cell(next_step)}",
        f"- **其他入口**：{cell(alternative)}",
        "- [查看完整引導指南](docs/workflows/creative-development-guide.md) · 可以跳過、換方向，或直接提出當下想做的事。",
    ]


def render() -> str:
    status = field(ROOT / "ops/PROJECT_STATUS.md", "狀態") or "未設定"
    profile_file = ROOT / "ops/NOVEL_PROFILE.md"
    novel_name = field(profile_file, "小說名稱") or "尚未命名"
    repository = field(profile_file, "GitHub 倉庫") or "chiikutori/xiaoshuo1"
    repository_url = "https://github.com/" + quote(repository, safe="/-._")
    active_file = ROOT / "ops/ACTIVE_WORK.md"
    active_status = field(active_file, "狀態") or "UNKNOWN"
    task = field(active_file, "任務 ID")
    task_goal = field(active_file, "目標") or field(active_file, "當前創作任務")
    branch = field(active_file, "分支")
    pr = field(active_file, "PR")

    lines = [
        "## 專案儀表板", "",
        "> 以下內容由權威專案文件自動產生。請修改原始章節／狀態文件，不要手動編輯本區。",
        "", "### 專案狀態", "",
        "| 項目 | 目前狀態 |", "|---|---|",
        f"| 專案 | {cell(status)} |",
        f"| 小說名稱 | {cell(novel_name)} |",
        f"| GitHub 倉庫 | [{cell(repository)}]({repository_url}) |",
    ]
    if active_status.upper() == "IDLE":
        lines.append("| 活躍工作 | 目前沒有進行中的任務 |")
    else:
        description = active_status
        if task and task != "無":
            description += " · " + task
        if task_goal:
            description += " · " + task_goal
        lines.append(f"| 活躍工作 | {cell(description)} |")
    if branch and branch != "無":
        url = repository_url + "/tree/" + quote(branch, safe="/-._")
        lines.append(f"| 工作分支 | [查看分支]({url}) |")
    match = re.search(r"#?(\d+)", pr) if pr and pr != "無" else None
    if match:
        number = match.group(1)
        lines.append(f"| 目前 PR | [PR #{number}]({repository_url}/pull/{number}) |")
    lines += [
        f"| PR 列表 | [查看未完成 PR]({repository_url}/pulls?q=is%3Aopen) |",
        "", "### 創作資料概況", "",
        "| 資料類型 | 數量 | 權威資料夾 |", "|---|---:|---|",
    ]
    for label, relative_dir in FOLDERS:
        lines.append(
            f"| {label} | {entity_count(relative_dir)} | "
            f"[開啟資料夾索引]({relative_dir}/README.md) |"
        )

    lines += render_entity_indexes()

    chapter_root = ROOT / "story/chapters"
    chapters = []
    if chapter_root.exists():
        for path in chapter_root.rglob("*.md"):
            if path.name == "README.md":
                continue
            text = path.read_text(encoding="utf-8")
            meta = front_matter(text)
            chapter_id = meta.get("id", "")
            if not re.fullmatch(r"CH-\d{3,}", chapter_id):
                continue
            number = int(chapter_id.split("-")[1])
            title = cell(meta.get("title") or chapter_id)
            raw_status = meta.get("status", "OPEN").upper()
            state = STATUSES.get(raw_status, raw_status)
            summary = cell(synopsis(text))
            relative = relative_link(path)
            chapters.append((number, chapter_id, title, summary, state, relative, raw_status))
    chapters.sort(key=lambda item: item[0])

    lines += ["", "### 章節進度", "", "| 狀態 | 章數 |", "|---|---:|"]
    if chapters:
        counts = Counter(item[6] for item in chapters)
        for raw_status, count in sorted(
            counts.items(), key=lambda item: STATUSES.get(item[0], item[0])
        ):
            lines.append(f"| {STATUSES.get(raw_status, raw_status)} | {count} |")
    else:
        lines.append("| 尚無章節 | 0 |")

    lines += [
        "", "### 已收錄章節", "",
        "> 本目錄顯示目前版本中存在的正式章節檔。簡介取自各章唯一的「章節簡介」區塊；點擊章節名稱即可閱讀正文。",
        "",
    ]
    if chapters:
        lines += ["| 章節 | 簡介 | 創作狀態 |", "|---|---|---|"]
        for _, chapter_id, title, summary, state, link, _ in chapters:
            lines.append(f"| [{cell(chapter_id)}｜{title}]({link}) | {summary} | {state} |")
    else:
        lines.append("目前尚無已收錄章節。")

    lines += render_development_guidance(active_status, task, task_goal)

    lines += [
        "", "### 專案入口", "",
        "- [故事 Bible](story/bible/README.md) · [人物資料](story/characters/README.md) · [地點資料](story/locations/README.md)",
        "- [關係資料](story/relationships/README.md) · [事件資料](story/events/README.md) · [伏筆資料](story/threads/README.md)",
        "- [研究來源](research/sources/README.md) · [創作路線圖](planning/ROADMAP.md) · [決策紀錄](planning/DECISIONS.md)",
        "- [目前工作快照](ops/ACTIVE_WORK.md) · [AI 協作規則](AGENTS.md) · [新工作階段自動接手說明](START_HERE.md) · [創作引導指南](docs/workflows/creative-development-guide.md)",
        "- [多小說管理與操作指南](docs/workflows/multi-novel-usage.md) · [小說工作區識別](ops/NOVEL_PROFILE.md)",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check for stale generated README content")
    args = parser.parse_args()
    original = README.read_text(encoding="utf-8")
    if original.count(START) != 1 or original.count(END) != 1:
        print("README must contain exactly one dashboard START and END marker.")
        return 2
    left = original.index(START) + len(START)
    right = original.index(END)
    if right < left:
        print("README dashboard markers are out of order.")
        return 2
    expected = original[:left] + "\n\n" + render() + "\n\n" + original[right:]
    if args.check:
        if original != expected:
            print("README dashboard is stale. Run: python scripts/generate_readme.py")
            return 1
        print("README dashboard is synchronized with canonical files.")
        return 0
    README.write_text(expected, encoding="utf-8")
    print("README dashboard regenerated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
