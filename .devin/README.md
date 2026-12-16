# .devin/

Configuration for the **Devin CLI** agent working in this project.

- **`agents/`** — reusable subagent profiles (role definitions Devin can spawn
  for specific jobs like writing endpoints or reviewing security)
- **`hooks/`** — scripts that run automatically on agent actions; currently a
  safety hook that blocks `rm` commands
- **`hooks.v1.json`** — wires the hook to the `exec` tool so it runs before
  every shell command
