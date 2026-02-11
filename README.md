# Agent Manager Integration Tests

End-to-end integration tests that validate AI agents actually understand and apply merged configurations correctly.

## Purpose

These tests go beyond file-level validation. They verify that when agent-manager merges hierarchical configs (org → team → personal), the AI agent actually:

1. **Reads** the merged configuration files
2. **Understands** the combined settings
3. **Applies** the rules correctly in its behavior

## Prerequisites

1. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Ensure you have API access configured for the agent being tested (e.g., Claude API key)

3. Install agent-manager and the agent plugin in development mode:
   ```bash
   cd ../agent_manager && pip install -e .
   cd ../am_agent_claude && pip install -e .
   ```

## Running Tests

Run all integration tests:
```bash
pytest -v
```

Run with verbose output:
```bash
pytest -v -s
```

Run specific test file:
```bash
pytest test_claude_config.py -v
```

Run specific test class:
```bash
pytest test_claude_config.py::TestClaudeKnowsMcpServers -v
```

Run only fast tests (skip slow API-calling tests):
```bash
pytest -v -m "not slow"
```

## Test Data Structure

```
test_data/
└── scenario_basic/           # Basic 3-level hierarchy test
    ├── org/.claude/          # Organization level (lowest priority)
    │   ├── AGENTS.md
    │   ├── mcp.json
    │   └── settings.yaml
    ├── team/.claude/         # Team level (medium priority)
    │   ├── AGENTS.md
    │   ├── mcp.json
    │   └── settings.yaml
    └── personal/.claude/     # Personal level (highest priority)
        ├── AGENTS.md
        ├── mcp.json
        └── settings.yaml
```

## What Gets Tested

### test_claude_config.py
- Does Claude know which MCP servers it has access to?
- Does Claude understand override behavior (personal > team > org)?
- Can Claude describe its configuration?

### test_claude_rules.py
- Does Claude follow the merged AGENTS.md rules?
- Are organization policies respected?
- Do personal preferences take precedence?

## Test Markers

- `@pytest.mark.integration` - All integration tests
- `@pytest.mark.slow` - Tests that make API calls (may take >10s)

## CI/CD Integration

These tests can be run in CI with appropriate credentials:

```yaml
# Example GitHub Actions
- name: Run integration tests
  env:
    ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
  run: |
    cd integration_tests
    pip install -r requirements.txt
    pytest -v --tb=short
```

## Notes

- These tests make **real API calls** - they cost money and require credentials
- Tests are **non-deterministic** - Claude's responses vary
- Use `-s` flag to see Claude's actual responses for debugging
- Network access required
