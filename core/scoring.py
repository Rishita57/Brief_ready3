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
def _evaluate_category(analysis: Dict[str, Any], category: str) -> Tuple[str, str]:
    """
    Evaluate a single category and return (status, reason).
    Status: "Complete" | "Partial" | "Missing"
    """
    confirmed = analysis.get("confirmed_requirements", [])
    ambiguous = analysis.get("ambiguous_requirements", [])
    missing = analysis.get("missing_information", [])
    deliverables = analysis.get("deliverables_checklist", [])

    # Helper: check if any confirmed item matches a category
    def has_confirmed(cat: str) -> bool:
        return any(
            item.get("category", "").lower() == cat.lower() for item in confirmed
        )

    # Helper: check if any missing item matches a category
    def has_missing(cat: str) -> bool:
        return any(item.get("category", "").lower() == cat.lower() for item in missing)

    # Helper: check if any ambiguous item relates to a category
    def has_ambiguous(cat: str) -> bool:
        # Ambiguous items don't have category field, check by keywords in item text
        keywords = {
            "timeline": ["timeline", "deadline", "date", "week", "month", "launch", "asap", "quick", "soon"],
            "deliverables": ["deliverable", "page", "screen", "app", "website", "feature", "output"],
            "core_features": ["feature", "function", "booking", "payment", "form", "notification", "gallery", "dashboard", "export"],
            "responsibilities": ["content", "copy", "image", "brand", "hosting", "domain", "approval", "provide", "owner"],
            "constraints": ["budget", "stack", "platform", "compliance", "integration", "technology", "tech"],
        }
        cat_keywords = keywords.get(category, [])
        return any(
            any(kw in item.get("item", "").lower() for kw in cat_keywords)
            for item in ambiguous
        )

    if category == "timeline":
        # Complete: specific date, week count, or concrete deadline stated
        # Partial: vague timeline mention (ASAP, quickly, soon) but no concrete date
        # Missing: no timeline mentioned at all
        if has_confirmed("timeline"):
            return "Complete", "Specific deadline or timeframe explicitly stated"
        elif has_ambiguous("timeline"):
            return "Partial", "Vague timeline mentioned (e.g., ASAP, quickly) but no concrete date"
        else:
            return "Missing", "No timeline or deadline information provided"

    elif category == "deliverables":
        # Complete: concrete outputs explicitly named (specific pages, apps, product counts)
        # Partial: deliverables mentioned but vague (e.g., "website", "app" without specifics)
        # Missing: no deliverables mentioned
        confirmed_deliverables = [
            d for d in deliverables if d.get("status") == "Confirmed"
        ]
        if confirmed_deliverables:
            return "Complete", f"{len(confirmed_deliverables)} confirmed deliverable(s) explicitly stated"
        elif deliverables or has_confirmed("deliverable") or has_ambiguous("deliverables"):
            return "Partial", "Deliverables mentioned but lack specificity"
        else:
            return "Missing", "No deliverables or outputs explicitly requested"

    elif category == "core_features":
        # Complete: specific functional capabilities explicitly requested
        # Partial: features mentioned but vague (e.g., "modern features", "user-friendly")
        # Missing: no features mentioned
        if has_confirmed("feature"):
            return "Complete", "Specific functional capabilities explicitly requested"
        elif has_ambiguous("core_features") or has_confirmed("deliverable"):
            return "Partial", "Features implied or mentioned but not clearly specified"
        else:
            return "Missing", "No specific features or functionality requested"

    elif category == "responsibilities":
        # Complete: who provides copy, images, branding, hosting, approvals explicitly stated
        # Partial: some responsibility areas mentioned but not all
        # Missing: no responsibility information
        if has_confirmed("content") or has_confirmed("responsibilities"):
            return "Complete", "Content ownership or responsibilities explicitly stated"
        elif has_ambiguous("responsibilities") or has_missing("responsibilities"):
            return "Partial", "Some responsibility areas mentioned but incomplete"
        else:
            return "Missing", "No information on who provides content, assets, or approvals"

    elif category == "constraints":
        # Complete: budget, tech stack, platform, compliance, or integration limits explicitly stated
        # Partial: some constraints mentioned but not specific
        # Missing: no constraints mentioned
        if has_confirmed("constraint") or has_confirmed("budget"):
            return "Complete", "Technical or budget constraints explicitly stated"
        elif has_ambiguous("constraints") or has_missing("constraints"):
            return "Partial", "Constraints implied but not concretely defined"
        else:
            return "Missing", "No budget, tech stack, or platform constraints provided"

    return "Missing", "Unknown category"


def calculate_completeness_score(analysis: Dict[str, Any]) -> Tuple[int, str, List[Dict[str, Any]]]:
    """
    Calculate deterministic Project Completeness Score (0-100%) based on 5 core scoping pillars.

    Rubric per category:
    - Complete: 100% of category weight
    - Partial: 50% of category weight
    - Missing: 0% of category weight

    Returns: (overall_score, readiness_label, breakdown_list)
    """
    breakdown: List[Dict[str, Any]] = []
    total_score = 0

    for cat_key, (label, weight) in CATEGORY_WEIGHTS.items():
        status, reason = _evaluate_category(analysis, cat_key)

        if status == "Complete":
            earned = weight
        elif status == "Partial":
            earned = weight * 0.5
        else:  # Missing
            earned = 0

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

    # Readiness labels per requirements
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
    return suggestions