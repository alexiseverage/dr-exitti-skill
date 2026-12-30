# Contributing to Dr. Exitti

The installable skill lives in [skills/exitti](skills/exitti). Keep the Python runtime standard-library only. Documentation, demo media, development dependencies and test fixtures live outside the installed directory.

## Run the checks

Use macOS or Linux with Python 3.9+, Bash and Node.js 22.20+ with npm. Install Zsh to exercise both shell integrations.

```sh
npm ci --ignore-scripts
npm run check
npm test
```

The quick check reads the metadata and documentation, lists the skill with the pinned skills CLI, installs a copy in a temporary home and checks the still preview and shell setup in disposable homes. The full suite repeats those checks and runs [terminal tests](tests/verify.py) with six stand-in clients. These tests need no AI accounts, shell edits or real session history.

To check the dialogue by hand, run the [preview](README.md#preview). Test a small terminal and a color terminal. For changes to skill routing, review the positive and negative [trigger examples](tests/evals/trigger-queries.json) and the [evaluation prompts](tests/evals/evals.json).

## Send a change

Start a topic branch from `main`. Include a regression test for changed behavior and update the instructions when commands change. In the pull request, describe the user-visible effect and the checks you ran. Use synthetic prompts and paths for screenshots or logs.

Please use the [security policy](SECURITY.md) for sensitive reports. Maintainers can use the [release checklist](docs/release.md) before publishing.
