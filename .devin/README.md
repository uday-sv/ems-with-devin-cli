# .devin/

Configuration for the **Devin CLI** agent working in this project.

- **`agents/`** — reusable subagent profiles (role definitions Devin can spawn
  for specific jobs like writing endpoints or reviewing security)
- **`hooks/`** — scripts that run automatically on agent actions; currently a
  safety hook that blocks `rm` commands
- **`hooks.v1.json`** — wires the hook to the `exec` tool so it runs before
  every shell command
- **`mcp_config.json`** — MCP servers shared with the team. Defines a `mysql`
  server that lets the agent query the local `ems` MySQL database as the
  least-privilege `devin_mcp` user. The password comes from
  `.devin/mcp_config.local.json` (gitignored — real credentials live there,
  never commit them). The server binary is the `mysql-mcp-server` Python
  package, installed in the project venv (`pip install mysql-mcp-server`).
