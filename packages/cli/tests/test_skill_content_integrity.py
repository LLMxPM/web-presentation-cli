"""文件功能：校验内置 Skill 的文档索引完整性、站内链接与锚点有效性、防漂移红线及入口精炼度。"""

from __future__ import annotations

from pathlib import Path
import re

SKILL_ROOT = Path(__file__).resolve().parents[3] / "skills" / "web-presentation"
REFERENCES_DIR = SKILL_ROOT / "references"

_LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
_HEADING_PATTERN = re.compile(r"^#{1,6}\s+(.*?)\s*$")
_FENCE_PATTERN = re.compile(r"^\s*```")


def _strip_fenced_code_blocks(markdown_text: str) -> list[str]:
    """逐行剥离围栏代码块，避免将示例代码误判为标题或站内链接。"""

    visible_lines: list[str] = []
    in_fence = False
    for line in markdown_text.splitlines():
        if _FENCE_PATTERN.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            visible_lines.append(line)
    return visible_lines


def _slugify_heading(raw_heading: str) -> str:
    """按 GitHub 风格将中英文 Markdown 标题转换为页面内锚点。"""

    cleaned = raw_heading.strip().rstrip("#").strip()
    cleaned = re.sub(r"`([^`]*)`", r"\1", cleaned)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    chars: list[str] = []
    for ch in cleaned.lower():
        if ch.isspace():
            chars.append("-")
        elif ch in {"-", "_"} or ch.isalnum():
            chars.append(ch)
    return "".join(chars)


def _extract_anchors(markdown_path: Path) -> set[str]:
    """提取 Markdown 文档中的全部标题锚点，并按出现顺序处理重名后缀。"""

    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for line in _strip_fenced_code_blocks(markdown_path.read_text(encoding="utf-8")):
        match = _HEADING_PATTERN.match(line)
        if not match:
            continue
        base = _slugify_heading(match.group(1))
        if not base:
            continue
        index = counts.get(base, 0)
        counts[base] = index + 1
        anchors.add(base if index == 0 else f"{base}-{index}")
    return anchors


def _iter_skill_markdown_files() -> list[Path]:
    """返回 SKILL.md 及全部参考文档路径。"""

    return [SKILL_ROOT / "SKILL.md", *sorted(REFERENCES_DIR.glob("*.md"))]


def test_skill_references_are_all_indexed_from_skill_md() -> None:
    """SKILL.md 必须索引 references/ 下全部文档，且三份创作参考具备核心章节。"""

    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    reference_files = sorted(REFERENCES_DIR.glob("*.md"))
    assert reference_files, "references 目录不能为空"

    for ref_file in reference_files:
        relative = f"./references/{ref_file.name}"
        assert relative in skill_text, f"SKILL.md 缺少对参考文档的索引: {relative}"

    expected_authoring_sections = {
        "storytelling-and-structure.md": (
            "## 交付场景定调矩阵",
            "## 叙事弧线与整套 Storyboard",
            "## 结论化标题与演示文案转译",
            "## 跨页节奏与防单调",
        ),
        "visual-design-and-layout.md": (
            "## 先立设计系统，再写第一页",
            "## 资产化前置：先母版，后页面",
            "## 反“AI 模板味”负面清单",
            "## 固定画布构图法则",
            "## 8 套固定画布版式原型",
        ),
        "visual-expression-and-critique.md": (
            "## 信息视觉化与平台媒介选型",
            "## 动效与多模态叙事节奏",
            "## 设计师视角 6 维截图审稿 Rubric",
            "## 两轮迭代精修法",
        ),
    }
    for filename, headings in expected_authoring_sections.items():
        content = (REFERENCES_DIR / filename).read_text(encoding="utf-8")
        for heading in headings:
            assert heading in content, f"{filename} 缺少核心章节: {heading}"


def test_skill_markdown_relative_links_and_anchors_resolve() -> None:
    """Skill 全文中的相对 Markdown 链接与 #锚点必须指向真实存在的文件与标题。"""

    anchor_cache: dict[Path, set[str]] = {}
    for md_file in _iter_skill_markdown_files():
        for line in _strip_fenced_code_blocks(md_file.read_text(encoding="utf-8")):
            line_without_inline_code = re.sub(r"`[^`]+`", "", line)
            for raw_target in _LINK_PATTERN.findall(line_without_inline_code):
                target = raw_target.strip()
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                if "#" in target:
                    rel_part, anchor = target.split("#", 1)
                else:
                    rel_part, anchor = target, ""
                target_path = (md_file.parent / rel_part).resolve() if rel_part else md_file.resolve()
                assert target_path.is_file(), f"{md_file.name} 中的相对链接目标不存在: {target}"
                if anchor:
                    anchors = anchor_cache.setdefault(target_path, _extract_anchors(target_path))
                    assert anchor in anchors, (
                        f"{md_file.name} 中的锚点不存在: {target}（可用锚点示例: {sorted(anchors)[:5]}）"
                    )


def test_skill_has_no_known_drifted_terms() -> None:
    """Skill 全文不得保留已确认失效的组件版本号或音频阶段门禁旧术语。"""

    forbidden_terms = (
        "AssetModel.v3",
        "useAudioCue.v2",
        "AUDIO_CUES_NOT_OPEN",
        "page_narration=true",
        "audio_cues=true",
    )
    for md_file in _iter_skill_markdown_files():
        content = md_file.read_text(encoding="utf-8")
        for term in forbidden_terms:
            assert term not in content, f"{md_file.name} 存在已失效漂移术语: {term}"


def test_skill_entrypoint_stays_concise() -> None:
    """SKILL.md 作为按需路由入口应保持篇幅精炼，避免规则堆砌膨胀。"""

    lines = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines()
    assert len(lines) <= 120, f"SKILL.md 行数过长 ({len(lines)} > 120)"
