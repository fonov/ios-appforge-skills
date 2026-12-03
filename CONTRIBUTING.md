# Contributing to iOS AppForge Skills

Thank you for helping improve these skills!

## Skill Structure Rules

1. Every skill lives under `skills/<skill-name>/` with a `SKILL.md` file at its root.
2. `SKILL.md` must start with valid YAML frontmatter containing:
   - `name`: exact match of the directory name (`<skill-name>`)
   - `description`: concise trigger summary (under 1024 characters)
3. Skills must remain **100% self-contained**:
   - No hardcoded personal filesystem paths (`/Users/...`, `~/.codex/...`, etc.)
   - No personal identifiers, domains, phone numbers, Team IDs, or private app names
   - No dependency on external proprietary control-plane scripts
   - Keep instructions in clear, global English
4. Use relative paths (`references/...`, `scripts/...`) for intra-skill assets, and keep all referenced files inside the skill directory.

## Validation Before Submitting a PR

Always run the automated repository audit and bundled unit tests before committing:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_repo.py
# Optional (requires pyyaml & pillow):
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/ios-app-ui-polish/tests -v
bash -n install.sh
```
