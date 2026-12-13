"""Unit tests for BriefReady core modules."""

import pytest
from core.scoring import calculate_completeness_score, get_improvement_suggestions, CATEGORY_WEIGHTS
from core.brief_builder import build_editable_brief, markdown_to_plain_text


class TestScoringEngine:
    """Tests for the deterministic completeness scoring engine."""

    def test_category_weights_sum_to_100(self):
        """Verify all category weights sum to 100%."""
        total = sum(weight for _, weight in CATEGORY_WEIGHTS.values())
        assert total == 100, f"Weights sum to {total}, expected 100"

    def test_vague_request_scores_low(self):
        """Vague requests should score in Not Ready range (0-39%)."""
        analysis = {
            "confirmed_requirements": [],
            "ambiguous_requirements": [
                {"item": "Modern design", "evidence": "modern", "why_ambiguous": "Subjective"},
                {"item": "ASAP timeline", "evidence": "ASAP", "why_ambiguous": "No date"},
            ],
            "missing_information": [
                {"item": "Launch date", "category": "Timeline", "impact": "Cannot plan"},
                {"item": "Page count", "category": "Deliverables", "impact": "Cannot scope"},
                {"item": "Features", "category": "Features", "impact": "Cannot estimate"},
                {"item": "Content owner", "category": "Responsibilities", "impact": "Unclear"},
                {"item": "Budget", "category": "Constraints", "impact": "Cannot quote"},
            ],
            "deliverables_checklist": [],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        score, tier, _ = calculate_completeness_score(analysis)
        assert 0 <= score <= 39, f"Vague request scored {score}, expected 0-39"
        assert tier == "Not Ready"

    def test_partial_request_scores_medium(self):
        """Partially specified requests should score in Needs Clarification range (40-69%)."""
        analysis = {
            "confirmed_requirements": [
                {"item": "Mobile app", "category": "Deliverable", "evidence": "mobile app"},
                {"item": "Booking feature", "category": "Feature", "evidence": "book classes"},
            ],
            "ambiguous_requirements": [
                {"item": "Clean UI", "evidence": "clean", "why_ambiguous": "Subjective"},
            ],
            "missing_information": [
                {"item": "Launch date", "category": "Timeline", "impact": "Cannot plan"},
                {"item": "Platform (iOS/Android)", "category": "Deliverables", "impact": "Scope unclear"},
                {"item": "Content owner", "category": "Responsibilities", "impact": "Unclear"},
                {"item": "Budget", "category": "Constraints", "impact": "Cannot quote"},
            ],
            "deliverables_checklist": [
                {"deliverable": "Mobile app", "status": "Confirmed"},
            ],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        score, tier, _ = calculate_completeness_score(analysis)
        assert 40 <= score <= 69, f"Partial request scored {score}, expected 40-69"
        assert tier == "Needs Clarification"

    def test_detailed_request_scores_high(self):
        """Detailed requests should score in Nearly Ready or Ready for Review range (70-100%)."""
        analysis = {
            "confirmed_requirements": [
                {"item": "E-commerce website", "category": "Deliverable", "evidence": "online store"},
                {"item": "25 products", "category": "Deliverable", "evidence": "25 products"},
                {"item": "Online payments", "category": "Feature", "evidence": "accept payments"},
                {"item": "Launch in 4 weeks", "category": "Timeline", "evidence": "4 weeks"},
                {"item": "Client provides photos", "category": "Content", "evidence": "we have photos"},
            ],
            "ambiguous_requirements": [
                {"item": "Modern design", "evidence": "modern", "why_ambiguous": "Subjective"},
            ],
            "missing_information": [
                {"item": "Tech stack", "category": "Constraints", "impact": "Implementation decision"},
            ],
            "deliverables_checklist": [
                {"deliverable": "E-commerce website", "status": "Confirmed"},
                {"deliverable": "Product listings (25)", "status": "Confirmed"},
            ],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        score, tier, _ = calculate_completeness_score(analysis)
        assert 70 <= score <= 100, f"Detailed request scored {score}, expected 70-100"
        assert tier in ["Nearly Ready", "Ready for Review"]

    def test_complete_category_gets_full_weight(self):
        """Complete category should earn 100% of its weight."""
        analysis = {
            "confirmed_requirements": [
                {"item": "Launch by June 1", "category": "Timeline", "evidence": "June 1"},
            ],
            "ambiguous_requirements": [],
            "missing_information": [],
            "deliverables_checklist": [],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        score, _, breakdown = calculate_completeness_score(analysis)
        timeline_item = next(b for b in breakdown if "Timeline" in b["Category"])
        assert timeline_item["Status"] == "Complete"
        assert timeline_item["Earned"] == 20

    def test_missing_category_gets_zero(self):
        """Missing category should earn 0% of its weight."""
        analysis = {
            "confirmed_requirements": [],
            "ambiguous_requirements": [],
            "missing_information": [
                {"item": "Launch date", "category": "Timeline", "impact": "Cannot plan"},
            ],
            "deliverables_checklist": [],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        score, _, breakdown = calculate_completeness_score(analysis)
        timeline_item = next(b for b in breakdown if "Timeline" in b["Category"])
        assert timeline_item["Status"] == "Missing"
        assert timeline_item["Earned"] == 0

    def test_partial_category_gets_half_weight(self):
        """Partial category should earn 50% of its weight."""
        analysis = {
            "confirmed_requirements": [],
            "ambiguous_requirements": [
                {"item": "ASAP timeline", "evidence": "ASAP", "why_ambiguous": "No date"},
            ],
            "missing_information": [],
            "deliverables_checklist": [],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        score, _, breakdown = calculate_completeness_score(analysis)
        timeline_item = next(b for b in breakdown if "Timeline" in b["Category"])
        assert timeline_item["Status"] == "Partial"
        assert timeline_item["Earned"] == 10  # 50% of 20

    def test_suggestions_generated_for_missing(self):
        """Suggestions should be generated for missing categories."""
        analysis = {
            "confirmed_requirements": [],
            "ambiguous_requirements": [],
            "missing_information": [
                {"item": "Launch date", "category": "Timeline", "impact": "Cannot plan"},
                {"item": "Page count", "category": "Deliverables", "impact": "Cannot scope"},
            ],
            "deliverables_checklist": [],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        _, _, breakdown = calculate_completeness_score(analysis)
        suggestions = get_improvement_suggestions(breakdown)
        assert len(suggestions) >= 2
        assert any("timeline" in s.lower() or "date" in s.lower() for s in suggestions)
        assert any("page" in s.lower() or "deliverable" in s.lower() for s in suggestions)


class TestBriefBuilder:
    """Tests for the brief generation."""

    def test_brief_contains_all_sections(self):
        """Generated brief should contain all required sections."""
        analysis = {
            "project_title": "Test Project",
            "project_summary": "Test summary",
            "confirmed_requirements": [
                {"item": "Test feature", "category": "Feature", "evidence": "test feature"},
            ],
            "ambiguous_requirements": [
                {"item": "Vague term", "evidence": "vague", "why_ambiguous": "Subjective"},
            ],
            "missing_information": [
                {"item": "Missing detail", "category": "Timeline", "impact": "Cannot plan"},
            ],
            "deliverables_checklist": [
                {"deliverable": "Test deliverable", "status": "Confirmed"},
            ],
            "client_questions": [
                {"priority": "High", "category": "Scope", "question": "What is the scope?"},
            ],
            "risks": ["Test risk"],
            "notes": ["Test note"],
        }
        _, _, breakdown = calculate_completeness_score(analysis)
        suggestions = get_improvement_suggestions(breakdown)

        brief = build_editable_brief(analysis, 75, "Nearly Ready", breakdown, suggestions)

        # Check all required sections exist
        assert "PROJECT BRIEF: TEST PROJECT" in brief
        assert "PROJECT SUMMARY" in brief
        assert "CONFIRMED REQUIREMENTS" in brief
        assert "AMBIGUOUS REQUIREMENTS" in brief
        assert "MISSING CRITICAL INFORMATION" in brief
        assert "DELIVERABLES CHECKLIST" in brief
        assert "CLIENT CLARIFICATION QUESTIONS" in brief
        assert "TIMELINE & RESPONSIBILITY DETAILS" in brief
        assert "COMPLETENESS SCORE BREAKDOWN" in brief
        assert "IMPORTANT WARNINGS" in brief
        assert "Test feature" in brief
        assert "test feature" in brief  # evidence quote
        assert "Vague term" in brief
        assert "Missing detail" in brief
        assert "Test deliverable" in brief
        assert "What is the scope?" in brief
        assert "Test risk" in brief
        assert "Test note" in brief
        assert "75%" in brief
        assert "Nearly Ready" in brief

    def test_plain_text_conversion(self):
        """Markdown to plain text should strip formatting."""
        md = "# Heading\n**Bold**\n### Sub\n`code`"
        plain = markdown_to_plain_text(md)
        assert "#" not in plain
        assert "**" not in plain
        assert "`" not in plain
        assert "Heading" in plain
        assert "Bold" in plain
        assert "Sub" in plain
        assert "code" in plain

    def test_brief_includes_disclaimer(self):
        """Brief should include the anti-assumption disclaimer."""
        analysis = {
            "project_title": "Test",
            "project_summary": "Test",
            "confirmed_requirements": [],
            "ambiguous_requirements": [],
            "missing_information": [],
            "deliverables_checklist": [],
            "client_questions": [],
            "risks": [],
            "notes": [],
        }
        _, _, breakdown = calculate_completeness_score(analysis)
        suggestions = get_improvement_suggestions(breakdown)

        brief = build_editable_brief(analysis, 50, "Needs Clarification", breakdown, suggestions)
        assert "never presents assumptions as confirmed facts" in brief
        assert "Readiness scores reflect information completeness" in brief


if __name__ == "__main__":
    pytest.main([__file__, "-v"])