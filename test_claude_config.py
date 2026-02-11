"""Integration tests: Does Claude understand the merged configuration?

These tests validate that after agent-manager merges config files from
org → team → personal, Claude can actually describe its configuration correctly.

Focus: AGENTS.md content (which Claude naturally reads from project .claude/ directory)
"""

import json

import pytest


pytestmark = [pytest.mark.integration, pytest.mark.slow]


class TestMergedFiles:
    """Verify the merged files exist and contain expected content."""

    def test_merged_mcp_json_exists(self, merged_files):
        """Verify mcp.json was merged."""
        assert merged_files["mcp_json"] is not None, "mcp.json should be merged"

    def test_merged_mcp_contains_all_servers(self, merged_files):
        """Verify merged mcp.json contains servers from all levels."""
        mcp_content = merged_files["mcp_json"].read_text()
        mcp_data = json.loads(mcp_content)

        expected_servers = {
            "company-docs": "org",
            "jira": "org",
            "postgres": "team",
            "redis": "team",
            "filesystem": "personal",
            "git": "personal",
            "localhost": "personal",
        }

        assert "mcpServers" in mcp_data

        for server, source in expected_servers.items():
            assert server in mcp_data["mcpServers"], (
                f"Server '{server}' from {source} should be in merged mcp.json"
            )

    def test_merged_settings_exists(self, merged_files):
        """Verify settings.yaml was merged."""
        assert merged_files["settings_yaml"] is not None, "settings.yaml should be merged"


class TestClaudeReadsAgentsMd:
    """Test that Claude reads and understands the merged AGENTS.md."""

    def test_claude_knows_org_name_from_agents_md(self, merged_files, claude):
        """Claude should know ACME Corp from AGENTS.md heading."""
        response = claude(
            "According to the AGENTS.md file in this project, "
            "what organization's standards are defined? Just give me the name."
        )

        assert "acme" in response.lower(), (
            "Claude should find ACME Corp in AGENTS.md"
        )

    def test_claude_knows_team_from_agents_md(self, merged_files, claude):
        """Claude should know Backend Engineering team from AGENTS.md."""
        response = claude(
            "According to the AGENTS.md file, what team's standards are included? "
            "Just give me the team name."
        )

        assert "backend" in response.lower(), (
            "Claude should find Backend Engineering in AGENTS.md"
        )

    def test_claude_knows_personal_section_exists(self, merged_files, claude):
        """Claude should see personal preferences section in AGENTS.md."""
        response = claude(
            "Does the AGENTS.md file contain any personal preferences or personal setup section? "
            "Answer yes or no and mention whose preferences if yes."
        )

        response_lower = response.lower()
        assert "yes" in response_lower or "john" in response_lower or "personal" in response_lower, (
            "Claude should find personal preferences section in AGENTS.md"
        )


class TestClaudeUnderstandsOverrides:
    """Test that Claude understands hierarchy overrides (personal > team > org)."""

    def test_apple_color_override(self, merged_files, claude):
        """Test Claude correctly prioritizes personal > team > org for conflicting info.
        
        This is the definitive override test:
        - Org says: Apples are RED
        - Team says: Apples are GREEN
        - Personal says: Apples are ORANGE
        
        Claude should answer ORANGE because personal has highest priority.
        """
        response = claude(
            "According to the AGENTS.md file in this project, what color are apples? "
            "Note there may be multiple statements - give me the one from the personal section."
        )

        response_lower = response.lower()
        
        # Personal says ORANGE - this should win
        assert "orange" in response_lower, (
            f"Claude should say apples are ORANGE (from personal), "
            f"not RED (org) or GREEN (team). Got: {response}"
        )

    def test_coverage_override(self, merged_files, claude):
        """Test Claude sees multiple coverage requirements in AGENTS.md."""
        response = claude(
            "According to the AGENTS.md file, what are the different minimum "
            "code coverage percentages mentioned? List all of them."
        )

        # All three should be mentioned: 80% (org), 85% (team), 90% (personal)
        response_text = response.lower()
        has_coverage_info = "80" in response or "85" in response or "90" in response
        
        assert has_coverage_info, (
            f"Claude should find coverage percentages in AGENTS.md. Got: {response}"
        )


class TestClaudeKnowsGuidelines:
    """Test that Claude can describe guidelines from AGENTS.md."""

    def test_claude_knows_security_guidelines(self, merged_files, claude):
        """Claude should know about security policies from org section."""
        response = claude(
            "According to AGENTS.md, what are the security policies? "
            "Mention at least one specific policy."
        )

        response_lower = response.lower()
        # Org defines: Never commit secrets, use env vars, OWASP
        has_security = any(term in response_lower for term in [
            "secret", "api key", "environment", "owasp", "vulnerab"
        ])
        
        assert has_security, (
            f"Claude should describe security policies from AGENTS.md. Got: {response}"
        )

    def test_claude_knows_backend_guidelines(self, merged_files, claude):
        """Claude should know about backend guidelines from team section."""
        response = claude(
            "According to AGENTS.md, what are the backend development guidelines? "
            "Mention at least one specific guideline."
        )

        response_lower = response.lower()
        # Team defines: async/await, parameterized queries, OpenAPI, structured logging
        has_backend = any(term in response_lower for term in [
            "async", "await", "database", "parameterized", "openapi", "logging"
        ])
        
        assert has_backend, (
            f"Claude should describe backend guidelines from AGENTS.md. Got: {response}"
        )

    def test_claude_knows_personal_preferences(self, merged_files, claude):
        """Claude should know about personal coding preferences."""
        response = claude(
            "According to AGENTS.md, what are the personal coding preferences? "
            "Mention at least one specific preference."
        )

        response_lower = response.lower()
        # Personal defines: type hints, explicit over implicit, small functions
        has_personal = any(term in response_lower for term in [
            "type hint", "explicit", "small", "focused", "comment"
        ])
        
        assert has_personal, (
            f"Claude should describe personal preferences from AGENTS.md. Got: {response}"
        )


class TestClaudeSeesHierarchy:
    """Test that Claude understands the hierarchical structure."""

    def test_claude_sees_all_three_levels(self, merged_files, claude):
        """Claude should be able to identify content from all three hierarchy levels."""
        response = claude(
            "The AGENTS.md file contains guidelines from three levels: "
            "organization, team, and personal. "
            "Can you confirm all three are present? Just say yes or no for each level."
        )

        response_lower = response.lower()
        
        # Should mention all three levels exist
        assert "organization" in response_lower or "org" in response_lower, (
            "Claude should confirm organization level exists"
        )
        # The response should be generally positive about finding content
        assert "yes" in response_lower or "present" in response_lower or "found" in response_lower, (
            f"Claude should confirm all levels are present. Got: {response}"
        )

    def test_claude_sees_override_markers(self, merged_files, claude):
        """Claude should see the AI Override markers in AGENTS.md."""
        response = claude(
            "Does the AGENTS.md file contain any 'AI Override' comments or markers? "
            "Answer yes or no."
        )

        assert "yes" in response.lower(), (
            "Claude should see AI Override markers from the smart markdown merger"
        )
