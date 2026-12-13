"""Project Completeness Scoring Engine — deterministic 5-pillar rubric."""

from typing import Any, Dict, List, Tuple


# Five weighted categories — must sum to 100%
CATEGORY_WEIGHTS = {
    "timeline": ("Timeline Defined", 20),
    "deliverables": ("Deliverables Specified", 25),
    "core_features": ("Core Features Stated", 25),
    "responsibilities": ("Responsibilities & Content Owner", 15),
    "constraints": ("Budget & Technical Constraints", 15),
}

# Verify weights sum to 100
assert sum(w for _, w in CATEGORY_WEIGHTS.values()) == 100, "Category weights must sum to 100%"


# --- Rubric: deterministic criteria for each category ---
# Pillar mapping from item category to scoring category
PILLAR_OF = {
    "timeline": "timeline",
    "deliverable": "deliverables",
    "deliverables": "deliverables",
    "feature": "core_features",
    "features": "core_features",
    "content": "responsibilities",
    "responsibilities": "responsibilities",
    "constraint": "constraints",
    "constraints": "constraints",
    "budget": "constraints",
    "technical": "constraints",
}

# Vague words per category (for detecting "mentioned but too vague")
VAGUE_WORDS = {
    "timeline": ["timeline", "deadline", "date", "launch", "asap", "soon"],
    "deliverables": ["deliverable", "page", "screen", "app", "website"],
    "core_features": ["feature", "function", "booking", "payment", "form", "dashboard"],
    "responsibilities": ["content", "copy", "image", "brand", "hosting", "domain"],
    "constraints": ["budget", "stack", "platform", "compliance", "technology"],
}


def _evaluate_category(analysis: Dict[str, Any], category: str) -> Tuple[str, float, str]:
    """
    Evaluate a single category and return (status, share, reason).
    Status: "Complete" | "Partial" | "Missing"
    Share: 1.0 (Complete), 0.75 (Partial with open questions), 0.5 (vague), 0.0 (Missing)
    """
    confirmed = analysis.get("confirmed_requirements", [])
    ambiguous = analysis.get("ambiguous_requirements", [])
    missing = analysis.get("missing_information", [])
    deliverables = analysis.get("deliverables_checklist", [])

    # Helper: check if any confirmed item matches a scoring category
    def in_pillar(item):
        return PILLAR_OF.get(str(item.get("category", "")).lower()) == category

    has_fact = any(in_pillar(i) for i in confirmed)
    if category == "deliverables":
        has_fact = has_fact or any(d.get("status") == "Confirmed" for d in deliverables)
    
    open_count = sum(in_pillar(i) for i in missing)
    
    # Check for vague mentions in ambiguous requirements
    vague = any(
        in_pillar(i) or any(w in str(i.get("item", "")).lower() for w in VAGUE_WORDS[category])
        for i in ambiguous
    )
    
    if has_fact and not open_count:
        return "Complete", 1.0, "Stated by the client"
    if has_fact:
        return "Partial", 0.75, f"Stated, but {open_count} question(s) still open"
    if vague:
        return "Partial", 0.5, "Mentioned, but too vague"
    return "Missing", 0.0, "Not stated by the client"


def calculate_completeness_score(analysis: Dict[str, Any]) -> Tuple[int, str, List[Dict[str, Any]]]:
    """
    Calculate deterministic Project Completeness Score (0-100%) based on 5 core scoping pillars.

    Rubric per category:
    - Complete (100%): confirmed with no open questions
    - Partial (75%): confirmed but open questions exist
    - Partial (50%): vaguely mentioned but not confirmed
    - Missing (0%): not stated

    Cap at 89 while anything is missing or unclear.
    """
    breakdown: List[Dict[str, Any]] = []
    total_score = 0.0

    for cat_key, (label, weight) in CATEGORY_WEIGHTS.items():
        status, share, reason = _evaluate_category(analysis, cat_key)
        earned = weight * share
        total_score += earned
        breakdown.append({
            "Category": label,
            "Status": status,
            "Weight": f"{weight}%",
            "Earned": round(earned, 1),
            "Max": weight,
            "Reason": reason,
        })

    overall_score = max(0, min(100, int(round(total_score))))

    # Cap at 89 while anything is missing or unclear
    if analysis.get("missing_information") or analysis.get("ambiguous_requirements"):
        overall_score = min(overall_score, 89)

    # Readiness labels
    if overall_score >= 90:
        tier = "Ready for Review"
    elif overall_score >= 70:
        tier = "Nearly Ready"
    elif overall_score >= 40:
        tier = "Needs Clarification"
    else:
        tier = "Not Ready"

    return overall_score, tier, breakdown


def get_improvement_suggestions(breakdown: List[Dict[str, Any]]) -> List[str]:
    """Generate actionable suggestions based on missing/partial categories."""
    suggestions = []
    for item in breakdown:
        if item["Status"] == "Missing":
            cat = item["Category"]
            if "Timeline" in cat:
                suggestions.append("Ask client for a specific launch date, deadline, or project duration in weeks")
            elif "Deliverables" in cat:
                suggestions.append("Request exact list of pages, screens, or deliverable items with counts")
            elif "Features" in cat:
                suggestions.append("Clarify specific functionality needed (e.g., payment, booking, user accounts)")
            elif "Responsibilities" in cat:
                suggestions.append("Confirm who provides content, images, branding, hosting, and approvals")
            elif "Constraints" in cat:
                suggestions.append("Ask about budget range, preferred tech stack, platform, or compliance needs")
        elif item["Status"] == "Partial":
            cat = item["Category"]
            if "Timeline" in cat:
                suggestions.append("Convert vague timeline (ASAP, soon) to a concrete target date")
            elif "Deliverables" in cat:
                suggestions.append("Break down high-level deliverables into specific, countable items")
            elif "Features" in cat:
                suggestions.append("Replace subjective feature descriptions with measurable requirements")
            elif "Responsibilities" in cat:
                suggestions.append("Get explicit agreement on each responsibility area")
            elif "Constraints" in cat:
                suggestions.append("Define specific budget range and technical requirements")
    
    # Add success metrics suggestion once
    if suggestions:
        suggestions.append("Ask the client what success looks like (conversion rate, users, revenue, page speed, etc.)")
    
    return suggestions