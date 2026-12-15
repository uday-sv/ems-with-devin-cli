#!/usr/bin/env python3
"""PreToolUse hook: block `rm` shell commands.

Reads the hook payload on stdin:
    {"tool_name": "exec", "tool_input": {"command": "..."}, ...}

Prints {"decision": "block", "reason": ...} and exits 0 when the command
invokes `rm`; otherwise prints nothing and exits 0 (allow).

This is a heuristic policy check, not a parser: it errs toward blocking.
"""

import json
import re
import sys

# `rm` in command position: start of command or after a shell separator
# (; & | && || ( ) ` $( \n { } \), optionally prefixed by chained wrappers
# like sudo/env/command/builtin/xargs (with flags, flag values, and
# VAR=val assignments) or invoked via an explicit path (/bin/rm, ./rm).
# The trailing whitespace-or-end keeps words like "warm" and filenames
# like "rmfoo" from matching.
RM_PATTERN = re.compile(
    r"(?:^|[;&|`\\\n{}()]|\|\||&&|\$\()\s*"
    r"(?:(?:sudo|doas|pkexec|command|builtin|exec|xargs|env|nice|nohup|time)"
    r"(?:\s+-[\w=-]+(?:\s+[^\s;&|`]+)?|\s+\w+=\S+)*\s+)*"
    r"(?:\S*/)?rm(?:\s|$)"
)

# `find ... -exec rm {} \;` invokes rm through find.
FIND_EXEC_RM = re.compile(r"-exec\s+(?:sudo\s+)?(?:\S*/)?rm\b")

# Interpreter `-c` strings: su -c 'rm x', bash -c "rm x", etc. Quotes are
# stripped before matching, so the -c payload is visible.
C_STRING_RM = re.compile(
    r"(?:^|[;&|`\\\n{}()]|\|\||&&|\$\()\s*"
    r"(?:(?:sudo|doas|pkexec)\s+)*"
    r"(?:su|sh|bash|zsh|dash|fish)\b[^;&|`]*?-c\s+"
    r"(?:\S*/)?rm(?:\s|$)"
)

# Remote command: ssh [user@]host rm ...
SSH_RM = re.compile(
    r"\bssh\b\s+[^\s;&|`]+\s+(?:\S*/)?rm(?:\s|$)"
)


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)  # unreadable payload -> don't block

    command = (data.get("tool_input") or {}).get("command") or ""
    # Turn quotes into spaces so payloads inside '...' / "..." are visible.
    stripped = re.sub(r"['\"]", " ", command)

    patterns = (RM_PATTERN, FIND_EXEC_RM, C_STRING_RM, SSH_RM)
    if any(p.search(command) or p.search(stripped) for p in patterns):
        print(
            json.dumps(
                {
                    "decision": "block",
                    "reason": (
                        "Blocked: `rm` commands are not allowed in this "
                        "project (PreToolUse policy). Use a non-destructive "
                        "alternative instead."
                    ),
                }
            )
        )
    sys.exit(0)


if __name__ == "__main__":
    main()
