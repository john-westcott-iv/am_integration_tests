"""Pytest fixtures for integration tests."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest


# Store original HOME at module load time
ORIGINAL_HOME = os.environ.get("HOME")


@pytest.fixture(scope="module")
def test_data_dir():
    """Get the path to test data directory."""
    return Path(__file__).parent / "test_data"


@pytest.fixture(scope="module")
def merged_files(test_data_dir, tmp_path_factory):
    """Run agent-manager and return paths to merged files.
    
    This fixture:
    1. Creates a temp directory with agent-manager config
    2. Temporarily sets HOME to run agent-manager
    3. Restores HOME after agent-manager completes
    4. Copies merged files to a project directory for Claude to read
    
    Yields:
        dict with keys for each merged file type
    """
    # Create temp directories
    temp_home = tmp_path_factory.mktemp("am_home")
    project_dir = tmp_path_factory.mktemp("am_project")
    
    # Create agent-manager config directory
    am_config_dir = temp_home / ".agent-manager"
    am_config_dir.mkdir(parents=True)
    
    # Create repos directory
    repos_dir = am_config_dir / "repos"
    repos_dir.mkdir()
    
    # Create config.yaml pointing to test data
    scenario_dir = test_data_dir / "scenario_basic"
    config_file = am_config_dir / "config.yaml"
    config_content = f"""hierarchy:
  - name: organization
    url: file://{scenario_dir / 'org'}
    repo_type: file

  - name: team
    url: file://{scenario_dir / 'team'}
    repo_type: file

  - name: personal
    url: file://{scenario_dir / 'personal'}
    repo_type: file

repos_dir: {repos_dir}
"""
    config_file.write_text(config_content)
    
    # Temporarily set HOME to run agent-manager
    os.environ["HOME"] = str(temp_home)
    
    try:
        # Run agent-manager
        result = subprocess.run(
            ["agent-manager", "run", "--agent", "claude"],
            capture_output=True,
            text=True,
            timeout=60,
        )
        
        if result.returncode != 0:
            pytest.fail(f"agent-manager failed: {result.stderr}")
        
        merged_dir = temp_home / ".claude"
        
        # Copy merged files to project directory for Claude to read
        project_claude_dir = project_dir / ".claude"
        if merged_dir.exists():
            shutil.copytree(merged_dir, project_claude_dir)
        
    finally:
        # ALWAYS restore original HOME
        if ORIGINAL_HOME:
            os.environ["HOME"] = ORIGINAL_HOME
        elif "HOME" in os.environ:
            del os.environ["HOME"]
    
    yield {
        "agents_md": project_claude_dir / "AGENTS.md" if (project_claude_dir / "AGENTS.md").exists() else None,
        "mcp_json": project_claude_dir / "mcp.json" if (project_claude_dir / "mcp.json").exists() else None,
        "settings_yaml": project_claude_dir / "settings.yaml" if (project_claude_dir / "settings.yaml").exists() else None,
        "dir": project_claude_dir,
        "project_dir": project_dir,
    }


@pytest.fixture
def claude(merged_files):
    """Provide a function to query Claude with access to merged config.
    
    Returns:
        Function that takes a prompt and returns Claude's response
    
    Raises:
        pytest.skip: If claude_code_sdk is not installed or not working
    """
    try:
        from claude_code_sdk import query, ClaudeCodeOptions
        import asyncio
    except ImportError:
        pytest.skip("claude_code_sdk not installed - skipping Claude API tests")
    
    project_dir = merged_files["project_dir"]
    
    async def ask_async(prompt: str) -> str:
        """Send a prompt to Claude and get the response (async)."""
        response_text = ""
        # Run Claude in the project directory so it reads the merged .claude/ files
        options = ClaudeCodeOptions(cwd=str(project_dir))
        async for block in query(prompt=prompt, options=options):
            # AssistantMessage has content which is a list of TextBlocks
            if hasattr(block, "content"):
                for content_block in block.content:
                    if hasattr(content_block, "text"):
                        response_text += content_block.text
            # ResultMessage has the final result
            elif hasattr(block, "result") and block.result:
                response_text = block.result
        return response_text
    
    def ask(prompt: str) -> str:
        """Send a prompt to Claude and get the response."""
        try:
            return asyncio.run(ask_async(prompt))
        except Exception as e:
            pytest.skip(f"Claude SDK error: {e}")
    
    return ask


# Pytest markers for test categorization
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (may take >10s due to API calls)"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests (require real API access)"
    )
