# .devin/hooks/

Hook scripts wired up in `../hooks.v1.json`. They run automatically before
the agent's tools.

## `block_rm.py`

A `PreToolUse` safety hook for shell commands. Before any command runs, it
checks whether the command would invoke `rm` — including tricky forms like
`sudo rm`, `find -exec rm`, `bash -c "rm ..."`, or `rm` over `ssh`. If so, it
prints a block decision and the command never runs. It deliberately errs on
the side of blocking so destructive deletes must be done another way.
