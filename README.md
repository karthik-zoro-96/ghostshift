# GhostShift

[Watch the demo](https://karthik-zoro-96.github.io/ghostshift/watch.html) · [Replay the shift](https://karthik-zoro-96.github.io/ghostshift/) · [Review the PRs](https://github.com/karthik-zoro-96/ghostshift/pulls)

GhostShift is an OpenClaw plugin that reproduces checkout bugs on isolated Git branches, tests small Python edits and prepares them for human review. Open index.html directly for the recorded shift. Select an issue to compare the failing assertion with the tested change. Replay uses the captured events with compressed timing.

## Run a fresh shift

Use macOS or Linux with Git, Python 3.10+, Node 26 and npm. From this folder, install the tested OpenClaw version locally. If OpenClaw is already on PATH, skip installation and run ./claw directly.

    npm install --no-save openclaw@2026.9.2
    OPENCLAW_BIN="$PWD/node_modules/.bin/openclaw" ./claw
    OPENCLAW_BIN="$PWD/node_modules/.bin/openclaw" ./claw --status

For model ranking, start Ollama with gemma3:4b available at localhost port 11434. Without it the runner tries the predefined expressions in order. Set GHOST_OFFLINE=1 to skip model calls. To follow a run, start `python3 dashboard.py` here and open http://127.0.0.1:8765 in a browser. The live view polls runs/latest.json once per second. The standalone file always replays the original run.

The launcher writes a dedicated .claw configuration. The plugin registers the ghostshift CLI and an authenticated /ghostshift command for configured chat gateways. This isolated launcher has no chat account. The skill describes the same workflow for agents. The CLI was tested, chat delivery was not.

## Review

Each run creates a fresh Git repo under runs/shop-* and sibling Markdown PR drafts. In the directory printed by the command, run these checks.

    git branch
    git diff main..fix/43-cartons
    git diff main..integration
    python3 -B -m unittest -v test_shop

## GitHub generation mode

Use a git clone with authenticated GitHub CLI, a running local Ollama with gemma3:4b and OpenClaw on PATH. For the local npm install, prefix the following commands with OPENCLAW_BIN="$PWD/node_modules/.bin/openclaw".

    ./claw --github
    ./claw --github --publish

The first command only reads GitHub. The second creates new fix branches and draft PRs after integration passes. Use the second only on a repository you maintain. Existing PRs with those branch names are skipped, including closed ones. A partial upload can leave a branch for manual review.

The lab expects one open issue labeled ghostshift for each function. Start the body with Function: shipping, Function: cartons or Function: coupon on a line of its own. The checked-in example intentionally fails before fixes. GitHub mode uses those issue descriptions, fixture-specific hints and test examples to generate return expressions. It accepts a limited Python syntax tree and runs the local fixture tests. Each edit gets up to three attempts. There is no model fallback in GitHub mode. The default command without flags uses two predefined choices per issue for offline reproducibility.

This is a three-function lab. It does not run code from issue text or arbitrary checkouts. Use only a trusted copy. No automatic merges or deployments. If interrupted, check for active workers before removing an abandoned empty .running directory.
