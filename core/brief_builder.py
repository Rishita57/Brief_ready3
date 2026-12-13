"""Markdown & Plain-Text Project Brief Formatter + PDF Export + Version History."""

from datetime import datetime
from typing import Any, Dict, List, Optional
import json
import os
import re


# --- VERSION HISTORY ---
VERSION_HISTORY_FILE = os.path.join(os.path.dirname(__file__), "..", "version_history.json")


def load_version_history() -> List[Dict[str, Any]]:
    """Load version history from file."""
    if os.path.exists(VERSION_HISTORY_FILE):
        try:
            with open(VERSION_HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_version_history(history: List[Dict[str, Any]]) -> None:
    """Save version history to file."""
    try:
        with open(VERSION_HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def add_version_entry(
    version: str,
    date: str,
    changes: List[str],
    author: str = "BriefReady System"
) -> None:
    """Add a new version entry to history."""
    history = load_version_history()
    history.insert(0, {
        "version": version,
        "date": date,
        "author": author,
        "changes": changes
    })
    # Keep only last 50 entries
    history = history[:50]
    save_version_history(history)


def get_version_history(limit: int = 20) -> List[Dict[str, Any]]:
    """Get version history, optionally limited."""
    history = load_version_history()
    return history[:limit]


def get_current_version() -> str:
    """Get the current version from history or default."""
    history = load_version_history()
    if history:
        return history[0].get("version", "1.0.0")
    return "1.0.0"


# Initialize with current version if file doesn't exist
if not os.path.exists(VERSION_HISTORY_FILE):
    initial_history = [
        {
            "version": "1.0.0",
            "date": "2024-12-13",
            "author": "BriefReady Team",
            "changes": [
                "Initial release",
                "Gemini Flash integration with structured JSON output",
                "Deterministic 5-pillar scoring engine (20/25/25/15/15)",
                "7-tab dashboard: Overview, Confirmed, Ambiguous, Missing, Questions, Deliverables, Final Brief",
                "Multilanguage support: English, Hindi (Devanagari), Hinglish auto-detection",
                "Client Questionnaire system for missing info collection",
                "Risk Flags engine: 10 automated detectors + contradiction detection",
                "Export: Markdown, Plain Text, Clipboard copy"
            ]
        },
        {
            "version": "1.1.0",
            "date": "2024-12-13",
            "author": "BriefReady Team",
            "changes": [
                "Added PDF export with professional branding",
                "Added version history tracking system",
                "Enhanced risk flags with contradiction detection",
                "Improved Hinglish/Hindi detection accuracy"
            ]
        }
    ]
    save_version_history(initial_history)


# --- PDF GENERATION ---
FONT_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")


def generate_pdf_brief(
    analysis: Dict[str, Any],
    score: int,
    tier: str,
    breakdown: List[Dict[str, Any]],
    suggestions: List[str],
    risk_flags: List[Dict[str, Any]] = None,
    brief_markdown: str = None
) -> bytes:
    """
    Generate a professional PDF brief with Noto fonts, text shaping, and Unicode support.
    Returns PDF as bytes.
    """
    from fpdf import FPDF

    text = brief_markdown or build_editable_brief(analysis, score, tier, breakdown, suggestions)
    if risk_flags:
        text += "\n\n## RISK FLAGS\n" + "\n".join(
            f"- {r.get('severity')}: {r.get('title')}. {r.get('description')}" for r in risk_flags)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Load Noto fonts for full Unicode support (Latin + Devanagari)
    for family, name in (("noto", "NotoSans"), ("deva", "NotoSansDevanagari")):
        pdf.add_font(family, "", os.path.join(FONT_DIR, f"{name}-Regular.ttf"))
        pdf.add_font(family, "B", os.path.join(FONT_DIR, f"{name}-Bold.ttf"))
    
    # Enable fallback to Devanagari font and text shaping (requires uharfbuzz)
    pdf.set_fallback_fonts(["deva"], exact_match=False)
    pdf.set_text_shaping(True)
    
    pdf.add_page()
    
    for raw in text.splitlines():
        # Remove emoji and other non-text characters
        line = re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]", "", raw)
        # Strip markdown formatting
        line = line.replace("**", "").replace("`", "").strip()
        if not line:
            pdf.ln(3)
            continue
        # Skip markdown table separator lines
        if set(line) <= set("|-: "):
            continue
        # Detect headings
        heading = line.startswith("#")
        # Format table rows
        if line.startswith("|"):
            line = "  |  ".join(c.strip() for c in line.strip("|").split("|"))
        # Clean up remaining markdown
        line = line.lstrip("#> ").replace("*", "")
        pdf.set_font("noto", "B" if heading else "", 13 if heading else 10)
        pdf.multi_cell(0, 7 if heading else 5.5, line, new_x="LMARGIN", new_y="NEXT")
    
    return bytes(pdf.output())


def build_editable_brief(
    analysis: Dict[str, Any],
    score: int,
    tier: str,
    breakdown: List[Dict[str, Any]],
    suggestions: List[str]
) -> str:
    """Assemble a clean, structured Markdown project brief from AI analysis results."""
    title = analysis.get("project_title", "Client Project Brief")
    summary = analysis.get("project_summary", "")
    confirmed = analysis.get("confirmed_requirements", [])
    ambiguous = analysis.get("ambiguous_requirements", [])
    missing = analysis.get("missing_information", [])
    checklist = analysis.get("deliverables_checklist", [])
    questions = analysis.get("client_questions", [])
    risks = analysis.get("risks", [])
    notes = analysis.get("notes", [])

    date_str = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"# PROJECT BRIEF: {title.upper()}",
        f"**Generated by BriefReady** | Date: {date_str} | Readiness Score: **{score}% ({tier})**",
        "",
        "---",
        "",
        "## 1. PROJECT SUMMARY",
        summary or "_No summary available._",
        "",
        "## 2. CONFIRMED REQUIREMENTS (FACT-VERIFIED)",
    ]

    if confirmed:
        for idx, item in enumerate(confirmed, 1):
            lines.append(
                f"{idx}. **{item.get('item', '')}** ({item.get('category', 'General')})  \n"
                f"   *Client Evidence:* \"{item.get('evidence', '')}\""
            )
    else:
        lines.append("- *No concrete requirements confirmed yet.*")

    lines.extend(["", "## 3. AMBIGUOUS REQUIREMENTS (NEED CLARIFICATION)"])

    if ambiguous:
        for item in ambiguous:
            lines.append(
                f"- **Unclear:** {item.get('item', '')} *(Quote: \"{item.get('evidence', '')}\")* — "
                f"{item.get('why_ambiguous', '')}"
            )
    else:
        lines.append("- *No ambiguous statements detected.*")

    lines.extend(["", "## 4. MISSING CRITICAL INFORMATION"])

    if missing:
        for item in missing:
            lines.append(
                f"- **Missing [{item.get('category', 'Scope')}:** {item.get('item', '')} — "
                f"*Impact:* {item.get('impact', '')}"
            )
    else:
        lines.append("- *No critical missing information identified.*")

    lines.extend(["", "## 5. DELIVERABLES CHECKLIST"])
    if checklist:
        for item in checklist:
            tag = "Confirmed" if item.get("status") == "Confirmed" else "Needs Confirmation"
            lines.append(f"- [ ] **{item.get('deliverable', '')}** `[{tag}]`")
    else:
        lines.append("- [ ] Define initial project deliverables with client")

    lines.extend(["", "## 6. CLIENT CLARIFICATION QUESTIONS"])
    if questions:
        for idx, q in enumerate(questions, 1):
            lines.append(
                f"{idx}. **[{q.get('priority', 'High')} Priority | {q.get('category', 'Scope')}]** "
                f"{q.get('question', '')}"
            )
    else:
        lines.append("1. Please confirm exact deliverables, timeline, and success metrics.")

    lines.extend(["", "## 7. TIMELINE & RESPONSIBILITY DETAILS"])

    timeline_items = [c for c in confirmed if c.get("category", "").lower() == "timeline"]
    if timeline_items:
        lines.append("### Timeline")
        for item in timeline_items:
            lines.append(f"- {item.get('item', '')} *(Evidence: \"{item.get('evidence', '')}\")*")
    else:
        lines.append("*No explicit timeline information provided by client.*")

    resp_items = [c for c in confirmed if c.get("category", "").lower() in ("content", "responsibilities")]
    if resp_items:
        lines.append("\n### Responsibilities & Content Ownership")
        for item in resp_items:
            lines.append(f"- {item.get('item', '')} *(Evidence: \"{item.get('evidence', '')}\")*")
    else:
        lines.append("\n*No explicit responsibility assignments provided by client.*")

    lines.extend(["", "## 8. COMPLETENESS SCORE BREAKDOWN"])
    lines.append(f"**Overall Readiness: {score}% — {tier}**")
    lines.append("")
    lines.append("| Category | Status | Weight | Earned / Max |")
    lines.append("|----------|--------|--------|--------------|")
    for item in breakdown:
        lines.append(
            f"| {item['Category']} | {item['Status']} | {item['Weight']} | "
            f"{item['Earned']} / {item['Max']} |"
        )
    lines.append("")

    if suggestions:
        lines.append("### Suggestions to Improve Readiness")
        for s in suggestions:
            lines.append(f"- {s}")
        lines.append("")

    lines.extend(["", "## 9. IMPORTANT WARNINGS & UNRESOLVED DECISIONS"])

    if risks:
        lines.append("### Identified Risks")
        for r in risks:
            lines.append(f"- ⚠️ {r}")
        lines.append("")

    if notes:
        lines.append("### Scoping Notes")
        for n in notes:
            lines.append(f"- 📝 {n}")
        lines.append("")

    # Add disclaimer
    lines.extend([
        "",
        "---",
        "",
        "> **Important:** This brief is based solely on the client's original message. "
        "Readiness scores reflect information completeness, **not** client approval or project feasibility. "
        "All ambiguous and missing items must be resolved with the client before quoting or starting work. "
        "BriefReady never presents assumptions as confirmed facts."
    ])

    return "\n".join(lines)


def markdown_to_plain_text(md_text: str) -> str:
    """Convert Markdown brief into clean plain text for .txt download."""
    plain = md_text.replace("**", "").replace("### ", "").replace("## ", "").replace("# ", "")
    plain = plain.replace("`", "").replace("> ", "")
    plain = plain.replace("[ ]", "☐").replace("[x]", "☑")
    return plain


# --- EXPORTS ---
__all__ = [
    "build_editable_brief",
    "markdown_to_plain_text",
    "generate_pdf_brief",
    "load_version_history",
    "save_version_history",
    "add_version_entry",
    "get_version_history",
    "get_current_version"
]