# Release checklist

## Before the first public release

- Get explicit approval from the repository owner before changing visibility. Keep the repository private during testing.
- Review the full Git history, workflow logs, issues, screenshots and media for personal data, credentials and third-party content. Confirm the license and attribution.
- Check the [Agent Skills specification](https://agentskills.io/specification) and the [skills.sh repository configuration](https://skills.sh/docs/customize). Validate `skills/exitti` with `skills-ref validate skills/exitti` and check [skills.sh.json](../skills.sh.json) against its declared schema.
- Review the current stable skills CLI and update the locked version if necessary. Run `npm ci --ignore-scripts` and `npm test`. Confirm both GitHub Actions jobs pass on the release commit.
- Verify the [README](../README.md) instructions from a clean checkout and check the preview in a real terminal. Keep telemetry disabled for private smoke tests.

## After an approved visibility change

- Confirm the default branch still requires a pull request, both checks and resolved conversations. Verify blocked deletions and force pushes. Review Actions permissions, Dependabot, secret scanning and push protection.
- Enable private vulnerability reporting and verify the link in [SECURITY.md](../SECURITY.md).
- Check anonymous access, the rendered README, topics and a clean install using the GitHub repository name. Confirm the CLI lists only `exitti`.
- Create the release from the verified commit with a version tag and notes covering installation, compatibility and any migration steps.
- Check the [skills.sh listing](https://skills.sh/alexiseverage/dr-exitti-skill) after normal installs. The [directory FAQ](https://skills.sh/docs/faq) explains how discovery works. A repository page configuration organizes the listing and does not register a private skill.
