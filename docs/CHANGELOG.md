# Changelog

## Recent Changes

### Sandbox-Only Execution
**Date:** February 4, 2026

**What:** Removed local execution option - agent now requires E2B sandbox.

**Why:** Local execution couldn't generate plots (the main feature), so it was removed for simplicity.

**Changes:**
- `execute_code(code, sbx)` - `sbx` parameter now required
- `coding_agent(..., sbx)` - `sbx` parameter now required
- Removed all local execution code paths
- Simplified tools.py (~20 lines removed)
- Updated tests to sandbox-only

**Migration:**
```python
# OLD (no longer works)
coding_agent(client, query, system, tools, schemas)

# NEW (required)
sbx = Sandbox.create()
coding_agent(client, query, system, tools, schemas, sbx=sbx)
```

---

### Unified Return Structure
**Date:** February 4, 2026

**What:** All tools now return a single dict instead of a tuple.

**Before:**
```python
result, metadata = execute_code(code, sbx)
```

**After:**
```python
result = execute_code(code, sbx)
# result = {"results": [], "errors": [], "metadata": {}}
```

**Benefits:**
- Simpler API - single return value
- Consistent structure everywhere
- Metadata included in result (not separate)

---

### Metadata Cleanup
**Date:** February 4, 2026

**What:** Removed redundant error field from metadata.

**Before:**
```python
{
    "errors": ["error message"],
    "metadata": {"error": "error message"}  # Redundant
}
```

**After:**
```python
{
    "errors": ["error message"],  # Only here
    "metadata": {}  # Clean
}
```

**Metadata now only contains:**
- `images`: Base64 PNG plots (sandbox only)

---

### Project Organization
**Date:** February 4, 2026

**What:** Reorganized project structure to follow Python conventions.

**Changes:**
- Created `docs/` directory for all documentation
- Created `tests/` directory with `__init__.py`
- Moved test files to `tests/`
- Updated README with new structure

**Structure:**
```
data-analyzer-agent/
├── agent/           # Core implementation
├── docs/            # Documentation
├── tests/           # Test files
├── output/          # Generated plots
└── main.py          # Entry point
```

---

## Summary

The agent is now:
- ✅ **Sandbox-only** - E2B required for all execution
- ✅ **Simpler** - Single return structure, no local mode
- ✅ **Cleaner** - No redundant fields, organized structure
- ✅ **Focused** - Data analysis with plots
