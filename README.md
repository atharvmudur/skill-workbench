# Skill Workbench

- **[Prompt to Skill](skills/prompt-to-skill/SKILL.md)** turns a prompt into a reusable skill and gives you a setup that fits your assistant.
- **[Skill to Git](skills/skill-to-git/SKILL.md)** takes a skill folder or ZIP and prepares it for Git, creates a GitHub repo, or adds it to an existing repo through a pull request or branch commit.

## Pick your AI app

Start with a fresh copy of this repo. If you downloaded it as a ZIP, extract it first. Install Node.js 22.20 or newer with npm. Open a terminal in the folder with this README and run the line for your app. Then open that same folder in your assistant and start a new session.

These commands install into the current project. If you already have a skill with the same name there, use a fresh copy for your first run. See [manual install and chat uploads](docs/compatibility.md) if you prefer to skip the terminal.

| App | Install from this checkout |
| --- | --- |
| Codex | `npx skills@1.10.1 add . -a codex --skill prompt-to-skill --skill skill-to-git` |
| Claude Code | `npx skills@1.10.1 add . -a claude-code --skill prompt-to-skill --skill skill-to-git` |
| Cursor | `npx skills@1.10.1 add . -a cursor --skill prompt-to-skill --skill skill-to-git` |
| GitHub Copilot | `npx skills@1.10.1 add . -a github-copilot --skill prompt-to-skill --skill skill-to-git` |
| Antigravity CLI | `npx skills@1.10.1 add . -a antigravity-cli --skill prompt-to-skill --skill skill-to-git` |
| Gemini CLI with supported authentication | `npx skills@1.10.1 add . -a gemini-cli --skill prompt-to-skill --skill skill-to-git` |
| Grok Build CLI | `npx skills@1.10.1 add . -a grok --skill prompt-to-skill --skill skill-to-git` |

To install just one, keep its `--skill` flag. For example, `npx skills@1.10.1 add . -a codex --skill prompt-to-skill`.

To install from GitHub, run the line for your app in a fresh checkout of your own project and replace `.` with `atharvmudur/skill-workbench@main`. Use a Git commit SHA in place of `main` when you want to keep that exact version.

## Try it

Give your assistant the [meeting-notes prompt](examples/meeting-notes/prompt.md), then ask:

> Turn this meeting-notes prompt into a skill I can use in Codex and Claude Code. Save it locally and show me how to install it.

Once you have a skill folder, try:

> Prepare this skill for a new GitHub repo. Keep it local for review and show me the files that would be published.

When you're ready to publish, name the owner and repository. For an existing repo, name it and ask for a pull request.

## References

Skill folders follow the [Agent Skills specification](https://agentskills.io/specification). The terminal commands use [Vercel’s skills CLI](https://github.com/vercel-labs/skills). The validation and publishing checks draw on [make-skill](https://github.com/ssheleg/make-skill) and [shipping-skills](https://github.com/zhjai/shipping-skills).

[MIT License](LICENSE)
