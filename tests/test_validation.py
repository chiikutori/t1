from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts.validate_novel import validate
from scripts import generate_readme


def make_workspace(root: Path) -> None:
    required_files = [
        "README.md", "START_HERE.md", "AGENTS.md",
        "ops/PROJECT_STATUS.md", "ops/ACTIVE_WORK.md", "ops/SESSION_LOG.md", "ops/NOVEL_PROFILE.md",
        "story/README.md", "planning/CHAPTER_TRACKER.md",
        "research/sources/README.md", ".github/workflows/validate-novel.yml",
        "scripts/generate_readme.py", "docs/workflows/creative-development-guide.md",
        "docs/workflows/multi-novel-usage.md",
    ]
    for name in required_files:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("placeholder\n", encoding="utf-8")

    folders = [
        "story/characters", "story/locations", "story/events",
        "story/organizations", "story/relationships", "story/arcs",
        "story/threads", "story/chapters", "research/sources",
    ]
    for folder in folders:
        (root / folder).mkdir(parents=True, exist_ok=True)


def write_valid_records(root: Path) -> None:
    character = root / "story/characters/nested/CHAR-001-protagonist.md"
    character.parent.mkdir(parents=True, exist_ok=True)
    character.write_text(
        "---\nid: CHAR-001\nname: 主角\nstatus: PROPOSED\n---\nUses research source SRC-001.\n",
        encoding="utf-8",
    )
    source = root / "research/sources/SRC-001-reference.md"
    source.write_text(
        "---\nid: SRC-001\ntitle: 參考資料\nstatus: REVIEW\n---\nSource record.\n",
        encoding="utf-8",
    )
    chapter = root / "story/chapters/volume-1/CH-001-opening.md"
    chapter.parent.mkdir(parents=True, exist_ok=True)
    chapter.write_text(
        "---\nid: CH-001\ntitle: 開場\nstatus: DRAFT\n---\n"
        "# 第一章\n## 章節簡介\n開場簡介。\n## 正文\n正文內容。\n",
        encoding="utf-8",
    )


class ValidatorTests(unittest.TestCase):
    def run_validator(self, root: Path) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = validate(root)
        return code, output.getvalue()

    def test_nested_records_and_research_references_are_registered(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            code, output = self.run_validator(root)
            self.assertEqual(code, 0, output)
            self.assertIn("3 canonical story/research IDs", output)

    def test_unresolved_research_reference_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            character = root / "story/characters/nested/CHAR-001-protagonist.md"
            character.write_text(
                character.read_text(encoding="utf-8") + "Missing source SRC-999.\n",
                encoding="utf-8",
            )
            code, output = self.run_validator(root)
            self.assertEqual(code, 1)
            self.assertIn("Unresolved story/research ID SRC-999", output)

    def test_unresolved_reference_in_outline_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            outline = root / "planning/OUTLINE.md"
            outline.write_text("A planned event references EVT-999.\n", encoding="utf-8")
            code, output = self.run_validator(root)
            self.assertEqual(code, 1)
            self.assertIn(
                "Unresolved story/research ID EVT-999 in planning/OUTLINE.md",
                output,
            )

    def test_invalid_utf8_is_reported_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            bad_file = root / "story/characters/bad.md"
            bad_file.write_bytes(b"\xff\xfe")
            code, output = self.run_validator(root)
            self.assertEqual(code, 1)
            self.assertIn("Not valid UTF-8", output)

    def test_chapter_requires_one_synopsis_and_body_section(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            chapter = root / "story/chapters/volume-1/CH-001-opening.md"
            chapter.write_text(
                "---\nid: CH-001\nstatus: DRAFT\n---\n"
                "# 第一章\n## 章節簡介\n開場簡介。\n",
                encoding="utf-8",
            )
            code, output = self.run_validator(root)
            self.assertEqual(code, 1)
            self.assertIn("exactly one '## 正文' section", output)

    def test_duplicate_ids_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            duplicate = root / "story/characters/CHAR-001-duplicate.md"
            duplicate.write_text(
                "---\nid: CHAR-001\nstatus: PROPOSED\n---\nDuplicate.\n",
                encoding="utf-8",
            )
            code, output = self.run_validator(root)
            self.assertEqual(code, 1)
            self.assertIn("Duplicate ID CHAR-001", output)


class ReadmeGeneratorTests(unittest.TestCase):
    def test_readme_renders_nested_entity_names_and_statuses(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            (root / "ops/PROJECT_STATUS.md").write_text(
                "- **狀態**：測試中的工作區\n", encoding="utf-8"
            )
            (root / "ops/ACTIVE_WORK.md").write_text(
                "- **狀態**：IDLE\n", encoding="utf-8"
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("CHAR-001", rendered)
            self.assertIn("主角", rendered)
            self.assertIn("提案", rendered)
            self.assertIn("SRC-001", rendered)
            self.assertIn("參考資料", rendered)
            self.assertIn("待核實", rendered)
            self.assertIn("CH-001", rendered)
            self.assertIn("開場簡介。", rendered)

    def test_empty_repository_shows_optional_idea_starters(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            (root / "ops/PROJECT_STATUS.md").write_text(
                "- **狀態**：等待第一項創作任務\n", encoding="utf-8"
            )
            (root / "ops/ACTIVE_WORK.md").write_text(
                "- **狀態**：IDLE\n- **任務 ID**：無\n"
                "- **當前創作任務**：無\n",
                encoding="utf-8",
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("創作引導（可跳過）", rendered)
            self.assertIn("空白起步／尋找靈感", rendered)
            self.assertIn("不必先決定完整題材、世界觀或大綱", rendered)
            self.assertIn("查看完整引導指南", rendered)

    def test_active_work_recommends_resuming_before_new_ideas(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            (root / "ops/PROJECT_STATUS.md").write_text(
                "- **狀態**：工作進行中\n", encoding="utf-8"
            )
            (root / "ops/ACTIVE_WORK.md").write_text(
                "- **狀態**：IN_PROGRESS\n- **任務 ID**：CHAPTER-TEST\n"
                "- **目標**：完成第一章場景\n",
                encoding="utf-8",
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("先續接現有任務", rendered)
            self.assertIn("CHAPTER-TEST", rendered)
            self.assertNotIn("空白起步／尋找靈感", rendered)

    def test_existing_chapters_recommend_writing_or_revision(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            write_valid_records(root)
            (root / "ops/PROJECT_STATUS.md").write_text(
                "- **狀態**：創作中\n", encoding="utf-8"
            )
            (root / "ops/ACTIVE_WORK.md").write_text(
                "- **狀態**：IDLE\n", encoding="utf-8"
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("章節創作／修訂", rendered)
            self.assertIn("續寫下一章", rendered)

    def test_premise_without_assets_recommends_story_core(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            premise = root / "story/bible/premise.md"
            premise.parent.mkdir(parents=True, exist_ok=True)
            premise.write_text(
                "# Premise\n- 一句話概念：一位郵差每天收到明天寄出的信。\n",
                encoding="utf-8",
            )
            (root / "ops/PROJECT_STATUS.md").write_text(
                "- **狀態**：構思中\n", encoding="utf-8"
            )
            (root / "ops/ACTIVE_WORK.md").write_text(
                "- **狀態**：IDLE\n", encoding="utf-8"
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("故事核心", rendered)
            self.assertIn("故事引擎、核心衝突和情感主線", rendered)

    def test_characters_without_chapters_recommend_character_development(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            character = root / "story/characters/CHAR-001-protagonist.md"
            character.write_text(
                "---\nid: CHAR-001\nname: 主角\nstatus: PROPOSED\n---\n人物設定。\n",
                encoding="utf-8",
            )
            (root / "ops/PROJECT_STATUS.md").write_text(
                "- **狀態**：構思中\n", encoding="utf-8"
            )
            (root / "ops/ACTIVE_WORK.md").write_text(
                "- **狀態**：IDLE\n", encoding="utf-8"
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("人物／關係發展", rendered)
            self.assertIn("人物目標、阻力、秘密", rendered)

    def test_readme_shows_novel_identity_and_workspace_guide(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_workspace(root)
            profile = root / "ops/NOVEL_PROFILE.md"
            profile.write_text(
                "- **小說名稱**：月台上的晚風\n"
                "- **GitHub 倉庫**：chiikutori/novel-moonlit-station\n",
                encoding="utf-8",
            )
            with patch.object(generate_readme, "ROOT", root):
                rendered = generate_readme.render()
            self.assertIn("月台上的晚風", rendered)
            self.assertIn("chiikutori/novel-moonlit-station", rendered)
            self.assertIn("https://github.com/chiikutori/novel-moonlit-station", rendered)
            self.assertIn("docs/workflows/multi-novel-usage.md", rendered)


if __name__ == "__main__":
    unittest.main()
