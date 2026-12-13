"""Markdown & Plain-Text Project Brief Formatter + PDF Export + Version History."""

from datetime import datetime
from typing import Any, Dict, List, Optional
import json
import os
import re

# PDF generation
try:
    from fpdf import FPDF
    FPDF_AVAILABLE = True
except ImportError:
    FPDF_AVAILABLE = False


def _sanitize_for_pdf(text: str) -> str:
    """Replace Unicode characters with ASCII equivalents for PDF compatibility."""
    if not text:
        return ""
    replacements = {
        "\u2014": " -- ",   # em dash
        "\u2013": " - ",    # en dash
        "\u2018": "'",      # left single quote
        "\u2019": "'",      # right single quote
        "\u201c": '"',      # left double quote
        "\u201d": '"',      # right double quote
        "\u2022": "* ",     # bullet
        "\u2026": "...",    # ellipsis
        "\u2028": "\n",     # line separator
        "\u2029": "\n",     # paragraph separator
        "\u00a0": " ",      # non-breaking space
    }
    for unicode_char, ascii_replacement in replacements.items():
        text = text.replace(unicode_char, ascii_replacement)
    # Remove any remaining non-latin1 characters
    try:
        text.encode('latin-1')
        return text
    except UnicodeEncodeError:
        # Fallback: replace any remaining problematic chars
        return ''.join(c if ord(c) < 256 else '?' for c in text)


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
class BriefPDF(FPDF):
    """Custom PDF class for branded BriefReady briefs."""
    
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=25)
        # Add DejaVu font for Unicode support (Hindi, etc.)
        # Note: For production, add TTF font files. Using built-in for now.
    
    def header(self):
        if self.page_no() == 1:
            return  # Cover page handles its own header
        # Regular page header
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(100, 116, 139)  # slate-500
        self.cell(0, 6, self._s("BriefReady -- AI Project Scoping Brief"), align="L")
        self.cell(0, 6, self._s(f"Page {self.page_no()}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(226, 232, 240)  # slate-200
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)
    
    def footer(self):
        self.set_y(-20)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)  # slate-400
        self.cell(0, 10, self._s("Generated by BriefReady | briefready.app | Confidential"), align="C")
    
    def _s(self, text: str) -> str:
        """Sanitize text for PDF output."""
        return _sanitize_for_pdf(text)
    
    def cover_page(self, title: str, score: int, tier: str, date_str: str, project_summary: str):
        """Generate a professional cover page."""
        self.add_page()
        
        # Background accent
        self.set_fill_color(59, 130, 246)  # blue-500
        self.rect(0, 0, 210, 297, "F")
        
        # White content area
        self.set_fill_color(255, 255, 255)
        self.rect(15, 30, 180, 230, "F")
        
        # Logo/Brand
        self.set_y(50)
        self.set_font("Helvetica", "B", 36)
        self.set_text_color(59, 130, 246)
        self.cell(0, 15, "BriefReady", align="C", new_x="LMARGIN", new_y="NEXT")
        
        self.set_font("Helvetica", "", 12)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, "AI Project Scoping Brief", align="C", new_x="LMARGIN", new_y="NEXT")
        
        self.ln(10)
        
        # Decorative line
        self.set_draw_color(59, 130, 246)
        self.set_line_width(1)
        self.line(60, self.get_y(), 150, self.get_y())
        self.ln(10)
        
        # Project Title
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(30, 41, 59)  # slate-800
        self.multi_cell(0, 10, title.upper(), align="C")
        self.ln(8)
        
        # Score Badge
        tier_colors = {
            "Ready for Review": (16, 185, 129),      # green
            "Nearly Ready": (59, 130, 246),          # blue
            "Needs Clarification": (245, 158, 11),   # amber
            "Not Ready": (239, 68, 68)               # red
        }
        r, g, b = tier_colors.get(tier, (100, 116, 139))
        
        self.set_fill_color(r, g, b)
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 14)
        badge_text = self._s(f"  Readiness: {score}% -- {tier}  ")
        x = (210 - self.get_string_width(badge_text) - 10) / 2
        self.set_x(x)
        self.cell(self.get_string_width(badge_text) + 10, 12, badge_text, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")
        
        self.ln(10)
        
        # Date
        self.set_font("Helvetica", "", 11)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"Generated: {date_str}", align="C", new_x="LMARGIN", new_y="NEXT")
        
        self.ln(15)
        
        # Summary
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(30, 41, 59)
        self.cell(0, 8, "Project Summary", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(71, 85, 105)
        self.set_x(30)
        self.multi_cell(150, 6, project_summary, align="C")
        
        self.ln(20)
        
        # Footer note
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(148, 163, 184)
        self.cell(0, 8, self._s("Confidential -- For Internal Use Only"), align="C", new_x="LMARGIN", new_y="NEXT")
        self.cell(0, 8, self._s("Generated by BriefReady AI"), align="C")
    
    def section_heading(self, text: str, level: int = 1):
        """Add a section heading."""
        text = self._s(text)
        if level == 1:
            self.ln(4)
            self.set_font("Helvetica", "B", 16)
            self.set_text_color(30, 41, 59)
            self.set_fill_color(239, 246, 255)  # blue-50
            self.cell(0, 10, f"  {text}", fill=True, new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(59, 130, 246)
            self.set_line_width(0.8)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)
        elif level == 2:
            self.ln(2)
            self.set_font("Helvetica", "B", 13)
            self.set_text_color(51, 65, 85)
            self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
            self.ln(2)
        elif level == 3:
            self.ln(1)
            self.set_font("Helvetica", "BI", 11)
            self.set_text_color(71, 85, 105)
            self.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
            self.ln(1)
    
    def body_text(self, text: str):
        """Add body text."""
        self.set_font("Helvetica", "", 10)
        self.set_text_color(51, 65, 85)
        self.multi_cell(0, 5.5, self._s(text))
        self.ln(2)
    
    def bullet_item(self, text: str, indent: int = 15, bold_prefix: str = ""):
        """Add a bullet point."""
        x = self.get_x()
        self.set_x(x + indent)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(51, 65, 85)
        bullet = "* "
        if bold_prefix:
            self.set_font("Helvetica", "B", 10)
            self.cell(indent + self.get_string_width(bullet + bold_prefix), 5.5, self._s(bullet + bold_prefix))
            self.set_font("Helvetica", "", 10)
            self.multi_cell(0, 5.5, self._s(text))
        else:
            self.cell(indent + self.get_string_width(bullet), 5.5, self._s(bullet))
            self.multi_cell(0, 5.5, self._s(text))
        self.ln(1)
    
    def evidence_quote(self, quote: str):
        """Add an evidence quote in a styled box."""
        self.ln(1)
        self.set_fill_color(239, 246, 255)  # blue-50
        self.set_draw_color(59, 130, 246)
        x = self.get_x() + 10
        y = self.get_y()
        self.set_x(x)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(55, 48, 163)  # indigo-700
        # Calculate height
        w = 180
        quote_s = self._s(f'"{quote}"')
        lines = self.multi_cell(w, 5, quote_s, split_only=True)
        h = len(lines) * 5 + 6
        self.rect(x - 2, y, w + 4, h, "DF")
        self.set_x(x + 2)
        self.multi_cell(w, 5, quote_s)
        self.ln(3)
    
    def badge(self, text: str, color: tuple):
        """Add a colored badge."""
        r, g, b = color
        self.set_font("Helvetica", "B", 8)
        self.set_text_color(255, 255, 255)
        self.set_fill_color(r, g, b)
        badge = self._s(f" {text} ")
        w = self.get_string_width(badge) + 6
        self.cell(w, 6, badge, fill=True, align="C")
        self.ln(1)
    
    def score_table(self, breakdown: List[Dict[str, Any]], score: int, tier: str):
        """Add the completeness score breakdown table."""
        self.section_heading("Completeness Score Breakdown", 1)
        
        # Overall score
        tier_colors = {
            "Ready for Review": (16, 185, 129),
            "Nearly Ready": (59, 130, 246),
            "Needs Clarification": (245, 158, 11),
            "Not Ready": (239, 68, 68)
        }
        r, g, b = tier_colors.get(tier, (100, 116, 139))
        
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(r, g, b)
        self.cell(0, 10, self._s(f"Overall Readiness: {score}% -- {tier}"), new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        
        # Table header
        self.set_font("Helvetica", "B", 10)
        self.set_fill_color(59, 130, 246)
        self.set_text_color(255, 255, 255)
        col_widths = [70, 30, 25, 35]
        headers = ["Category", "Status", "Weight", "Earned / Max"]
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 8, h, border=1, fill=True, align="C")
        self.ln()
        
        # Table rows
        self.set_font("Helvetica", "", 10)
        self.set_text_color(51, 65, 85)
        status_colors = {
            "Complete": (16, 185, 129),
            "Partial": (245, 158, 11),
            "Missing": (239, 68, 68)
        }
        for i, item in enumerate(breakdown):
            if i % 2 == 0:
                self.set_fill_color(248, 250, 252)
            else:
                self.set_fill_color(255, 255, 255)
            
            status = item["Status"]
            sr, sg, sb = status_colors.get(status, (100, 116, 139))
            
            self.cell(col_widths[0], 8, item["Category"], border=1, fill=True)
            self.set_text_color(sr, sg, sb)
            self.set_font("Helvetica", "B", 10)
            self.cell(col_widths[1], 8, status, border=1, fill=True, align="C")
            self.set_text_color(51, 65, 85)
            self.set_font("Helvetica", "", 10)
            self.cell(col_widths[2], 8, item["Weight"], border=1, fill=True, align="C")
            self.cell(col_widths[3], 8, f"{item['Earned']} / {item['Max']}", border=1, fill=True, align="C")
            self.ln()
        
        self.set_text_color(51, 65, 85)
        self.ln(4)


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


def generate_pdf_brief(
    analysis: Dict[str, Any],
    score: int,
    tier: str,
    breakdown: List[Dict[str, Any]],
    suggestions: List[str],
    risk_flags: List[Dict[str, Any]] = None
) -> bytes:
    """
    Generate a professional PDF brief with branding.
    Returns PDF as bytes.
    """
    if not FPDF_AVAILABLE:
        raise RuntimeError("fpdf2 not installed. Run: pip install fpdf2")
    
    pdf = BriefPDF()
    pdf.set_title(f"BriefReady — {analysis.get('project_title', 'Project Brief')}")
    pdf.set_author("BriefReady AI")
    pdf.set_creator("BriefReady AI Project Scoping Engine")
    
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
    
    # Cover page
    pdf.cover_page(title, score, tier, date_str, summary or "No summary available.")
    
    # Page 2+: Content
    pdf.add_page()
    
    # 1. Project Summary
    pdf.section_heading("1. Project Summary", 1)
    pdf.body_text(summary or "No summary available.")
    
    # 2. Confirmed Requirements
    pdf.section_heading("2. Confirmed Requirements (Fact-Verified)", 1)
    if confirmed:
        for idx, item in enumerate(confirmed, 1):
            pdf.bullet_item(f"{item.get('item', '')} ({item.get('category', 'General')})", bold_prefix=f"{idx}. ")
            pdf.evidence_quote(item.get('evidence', ''))
    else:
        pdf.body_text("No concrete requirements confirmed yet.")
    
    # 3. Ambiguous Requirements
    pdf.section_heading("3. Ambiguous Requirements (Need Clarification)", 1)
    if ambiguous:
        for item in ambiguous:
            pdf.bullet_item(f"{item.get('item', '')} — {item.get('why_ambiguous', '')}", bold_prefix="Unclear: ")
            pdf.evidence_quote(item.get('evidence', ''))
    else:
        pdf.body_text("No ambiguous statements detected.")
    
    # 4. Missing Critical Information
    pdf.section_heading("4. Missing Critical Information", 1)
    if missing:
        for item in missing:
            pdf.bullet_item(f"{item.get('item', '')} — Impact: {item.get('impact', '')}", bold_prefix=f"Missing [{item.get('category', 'Scope')}: ")
    else:
        pdf.body_text("No critical missing information identified.")
    
    # 5. Deliverables Checklist
    pdf.section_heading("5. Deliverables Checklist", 1)
    if checklist:
        for item in checklist:
            status = item.get("status", "Needs Confirmation")
            color = (16, 185, 129) if status == "Confirmed" else (245, 158, 11)
            pdf.badge(f"[{status}]", color)
            pdf.bullet_item(item.get('deliverable', ''))
    else:
        pdf.body_text("Define initial project deliverables with client")
    
    # 6. Client Clarification Questions
    pdf.section_heading("6. Client Clarification Questions", 1)
    if questions:
        for idx, q in enumerate(questions, 1):
            priority = q.get("priority", "High")
            priority_colors = {"High": (239, 68, 68), "Medium": (245, 158, 11), "Low": (16, 185, 129)}
            pdf.badge(f"[{priority} Priority]", priority_colors.get(priority, (59, 130, 246)))
            pdf.bullet_item(q.get('question', ''), bold_prefix=f"{idx}. ")
    else:
        pdf.body_text("1. Please confirm exact deliverables, timeline, and success metrics.")
    
    # 7. Timeline & Responsibility Details
    pdf.section_heading("7. Timeline & Responsibility Details", 1)
    
    timeline_items = [c for c in confirmed if c.get("category", "").lower() == "timeline"]
    if timeline_items:
        pdf.section_heading("Timeline", 2)
        for item in timeline_items:
            pdf.bullet_item(item.get('item', ''))
            pdf.evidence_quote(item.get('evidence', ''))
    else:
        pdf.body_text("No explicit timeline information provided by client.")
    
    resp_items = [c for c in confirmed if c.get("category", "").lower() in ("content", "responsibilities")]
    if resp_items:
        pdf.section_heading("Responsibilities & Content Ownership", 2)
        for item in resp_items:
            pdf.bullet_item(item.get('item', ''))
            pdf.evidence_quote(item.get('evidence', ''))
    else:
        pdf.body_text("No explicit responsibility assignments provided by client.")
    
    # 8. Completeness Score Breakdown
    pdf.score_table(breakdown, score, tier)
    
    if suggestions:
        pdf.section_heading("Suggestions to Improve Readiness", 2)
        for s in suggestions:
            pdf.bullet_item(s)
    
    # 9. Risk Flags (from risk_flags parameter)
    if risk_flags:
        pdf.add_page()
        pdf.section_heading("9. Risk Flags — Automated Detection", 1)
        
        high = [r for r in risk_flags if r.get("severity") == "HIGH"]
        medium = [r for r in risk_flags if r.get("severity") == "MEDIUM"]
        low = [r for r in risk_flags if r.get("severity") == "LOW"]
        
        for severity, label, color in [
            ("HIGH", "🔴 HIGH SEVERITY", (239, 68, 68)),
            ("MEDIUM", "🟡 MEDIUM SEVERITY", (245, 158, 11)),
            ("LOW", "🔵 LOW SEVERITY", (59, 130, 246))
        ]:
            risks = [r for r in risk_flags if r.get("severity") == severity]
            if not risks:
                continue
            
            pdf.section_heading(f"{label} ({len(risks)})", 2)
            for risk in risks:
                pdf.badge(f"[{risk.get('severity')}]", color)
                pdf.bullet_item(risk.get('title', ''), bold_prefix="")
                pdf.body_text(f"Category: {risk.get('category', 'General')}")
                pdf.body_text(risk.get('description', ''))
                pdf.body_text(f"Mitigation: {risk.get('mitigation', 'N/A')}")
                pdf.body_text(f"Impact if Ignored: {risk.get('impact', 'N/A')}")
                pdf.ln(2)
    
    # 10. Important Warnings
    pdf.add_page()
    pdf.section_heading("10. Important Warnings & Unresolved Decisions", 1)
    
    # Handle both old risks (strings) and new risk_flags (dicts)
    if risk_flags:
        pdf.section_heading("Identified Risks", 2)
        for r in risk_flags:
            if isinstance(r, dict):
                title = r.get('title', 'Risk')
                desc = r.get('description', '')
                pdf.bullet_item(f"{title} -- {desc}")
            else:
                pdf.bullet_item(str(r))
    elif risks:
        pdf.section_heading("Identified Risks", 2)
        for r in risks:
            pdf.bullet_item(r)
    
    if notes:
        pdf.section_heading("Scoping Notes", 2)
        for n in notes:
            pdf.bullet_item(n)
    
    # Disclaimer
    pdf.ln(6)
    pdf.set_draw_color(226, 232, 240)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(0, 5, 
        "Important: This brief is based solely on the client's original message. "
        "Readiness scores reflect information completeness, not client approval or project feasibility. "
        "All ambiguous and missing items must be resolved with the client before quoting or starting work. "
        "BriefReady never presents assumptions as confirmed facts."
    )
    
    # Output as bytes
    return bytes(pdf.output())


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