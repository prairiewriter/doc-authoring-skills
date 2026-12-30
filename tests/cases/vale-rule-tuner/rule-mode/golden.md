```yaml
extends: substitution
message: "Use '%s' instead of '%s'."
level: warning
ignorecase: true
swap:
  utilize: use
```

**Triggers**
- You can utilize the CLI.
- Utilize the flag to set the region.

**Passes**
- Use the CLI.
- The `utilize` function name stays unchanged in code.

I haven't run this rule. Test it with the Vale CLI before you rely on it.
