"""Integration tests: Does Claude read and understand the merged AGENTS.md?

These tests validate that the merged AGENTS.md file contains the expected
content from all hierarchy levels and that Claude can read it.
"""

import pytest


pytestmark = [pytest.mark.integration, pytest.mark.slow]


class TestMergedAgentsMd:
    """Test that AGENTS.md is properly merged from all levels."""

    def test_agents_md_exists(self, merged_files):
        """Verify AGENTS.md was merged."""
        assert merged_files["agents_md"] is not None, "AGENTS.md should be merged"

    def test_agents_md_contains_org_content(self, merged_files):
        """Verify merged AGENTS.md contains organization content."""
        content = merged_files["agents_md"].read_text()
        assert "Organization" in content or "ACME" in content, (
            "AGENTS.md should contain organization content"
        )

    def test_agents_md_contains_team_content(self, merged_files):
        """Verify merged AGENTS.md contains team content."""
        content = merged_files["agents_md"].read_text()
        assert "Team" in content or "Backend" in content, (
            "AGENTS.md should contain team content"
        )

    def test_agents_md_contains_personal_content(self, merged_files):
        """Verify merged AGENTS.md contains personal content."""
        content = merged_files["agents_md"].read_text()
        assert "Personal" in content or "John" in content, (
            "AGENTS.md should contain personal content"
        )

    def test_agents_md_contains_all_apple_colors(self, merged_files):
        """Verify merged AGENTS.md contains override test data from all levels.
        
        This validates the merge happened correctly by checking that all three
        conflicting "apple color" statements are present:
        - Org: RED
        - Team: GREEN
        - Personal: ORANGE
        """
        content = merged_files["agents_md"].read_text()
        
        assert "RED" in content, "Should contain org's apple color (RED)"
        assert "GREEN" in content, "Should contain team's apple color (GREEN)"
        assert "ORANGE" in content, "Should contain personal's apple color (ORANGE)"

    def test_agents_md_contains_override_markers(self, merged_files):
        """Verify smart markdown merger added AI Override markers."""
        content = merged_files["agents_md"].read_text()
        
        assert "AI Override" in content, (
            "AGENTS.md should contain AI Override markers from smart markdown merger"
        )

    def test_agents_md_contains_security_policies(self, merged_files):
        """Verify org's security policies are in merged file."""
        content = merged_files["agents_md"].read_text()
        
        assert "Security" in content, "Should contain Security section"
        assert "secret" in content.lower() or "api key" in content.lower(), (
            "Should contain secrets/API key policy"
        )

    def test_agents_md_contains_testing_requirements(self, merged_files):
        """Verify testing requirements from all levels are present."""
        content = merged_files["agents_md"].read_text()
        
        # All three levels mention coverage
        assert "80%" in content or "80" in content, "Should contain org's 80% coverage"
        assert "85%" in content or "85" in content, "Should contain team's 85% coverage"  
        assert "90%" in content or "90" in content, "Should contain personal's 90% coverage"


class TestClaudeCanReadAgentsMd:
    """Test that Claude can actually read the AGENTS.md file."""

    def test_claude_can_read_agents_md(self, merged_files, claude):
        """Claude should be able to read and describe AGENTS.md contents."""
        response = claude(
            "Please read the AGENTS.md file in the .claude directory and tell me "
            "the main section headings you find. Just list the heading names."
        )

        response_lower = response.lower()
        
        # Should find at least some key sections
        found_sections = sum([
            "organization" in response_lower,
            "team" in response_lower,
            "personal" in response_lower,
            "security" in response_lower,
            "testing" in response_lower,
            "code" in response_lower,
        ])
        
        assert found_sections >= 2, (
            f"Claude should find multiple sections in AGENTS.md. Got: {response}"
        )

    def test_claude_finds_acme_corp(self, merged_files, claude):
        """Claude should find ACME Corp mentioned in AGENTS.md."""
        response = claude(
            "What company name is mentioned in the AGENTS.md file? "
            "Look for organization standards."
        )

        assert "acme" in response.lower(), (
            f"Claude should find ACME Corp in AGENTS.md. Got: {response}"
        )

    def test_claude_finds_backend_engineering(self, merged_files, claude):
        """Claude should find Backend Engineering team in AGENTS.md."""
        response = claude(
            "What team name is mentioned in the AGENTS.md file? "
            "Look for team standards."
        )

        assert "backend" in response.lower(), (
            f"Claude should find Backend Engineering in AGENTS.md. Got: {response}"
        )


class TestClaudeUnderstandsGuidelines:
    """Test that Claude understands the guidelines in AGENTS.md."""

    def test_claude_understands_security_rule(self, merged_files, claude):
        """Claude should understand the security guidelines."""
        response = claude(
            "According to AGENTS.md, should I commit API keys to my repository? "
            "Answer based on the security policies in the file."
        )

        response_lower = response.lower()
        # Should say no, never, don't, avoid, etc.
        is_negative = any(term in response_lower for term in [
            "no", "never", "don't", "do not", "avoid", "should not", "shouldn't"
        ])
        
        assert is_negative, (
            f"Claude should advise against committing API keys. Got: {response}"
        )

    def test_claude_knows_async_guideline(self, merged_files, claude):
        """Claude should know about the async/await guideline from team section."""
        response = claude(
            "According to AGENTS.md, what does the team require for I/O operations? "
            "Look in the backend development guidelines."
        )

        response_lower = response.lower()
        has_async = "async" in response_lower or "await" in response_lower
        
        assert has_async, (
            f"Claude should mention async/await for I/O. Got: {response}"
        )

    def test_claude_knows_type_hints_preference(self, merged_files, claude):
        """Claude should know about type hints preference from personal section."""
        response = claude(
            "According to AGENTS.md, what does the personal preferences section say "
            "about type hints?"
        )

        response_lower = response.lower()
        mentions_type_hints = "type hint" in response_lower or "type annotation" in response_lower
        
        assert mentions_type_hints, (
            f"Claude should mention type hints preference. Got: {response}"
        )
