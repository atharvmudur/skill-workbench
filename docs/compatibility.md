# Compatibility

## Copy a folder manually

Download or copy this repo and open its `skills/` folder. Copy the complete folder for each skill you want into the directory below. If that directory already has a skill with the same name, use a fresh project or choose how to preserve the existing copy before installing. Open a fresh session and try one of the [example requests](../README.md#try-it). If your app has a different configured skills root, use that location. [Installer target paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

| App | User skills folder | Check |
| --- | --- | --- |
| Codex | `~/.agents/skills/` | Look for both names in the skill picker. |
| Claude Code | `~/.claude/skills/` | Try `/prompt-to-skill` with the meeting-notes prompt. |
| Cursor | `~/.cursor/skills/` | Check skills in Agent chat and try the sample. |
| GitHub Copilot | `~/.copilot/skills/` | Use an Agent Skills-enabled surface and try the sample. |
| Antigravity CLI | `~/.gemini/config/skills/` | Run `/skills`, then try `/prompt-to-skill`. |
| Gemini CLI | `~/.gemini/skills/` | Run `/skills list` on an installation with supported authentication. |
| Grok Build CLI | `~/.grok/skills/` | Try `/prompt-to-skill` in the terminal UI. |
| Grok Build Agents Window | `~/.agents/skills/` | Check skills in the app and try the sample. |

Antigravity CLI is Google's current terminal route for individual accounts. Gemini CLI still serves supported authentication such as eligible enterprise access and API keys. The Grok Build Agents Window can load from the shared Agent Skills folder and has its own discovery check. [Gemini CLI transition](https://github.com/google-gemini/gemini-cli/discussions/28017) · [Antigravity CLI skills](https://antigravity.google/docs/skills) · [Grok Build CLI skills](https://docs.grok.com/build/features/skills-plugins-marketplaces) · [Grok Agents Window skills](https://docs.grok.com/build/agents-window/help/customization/skills)

## Upload one skill to a chat app

Use the individual `skills/prompt-to-skill/` or `skills/skill-to-git/` folder from your checkout. Once published, download the repo ZIP and extract the individual skill folder first.

- **Claude.** Use the individual skill ZIP from a verified release, or ask your assistant to prepare it using the [export helper](../skills/prompt-to-skill/scripts/pack_skill.py) and the exact reviewed files. The ZIP should contain `prompt-to-skill/SKILL.md` or `skill-to-git/SKILL.md` plus that skill's resources. Open **Customize → Skills** and upload the ZIP with code execution enabled. [Claude upload instructions](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **Gemini Apps.** Open **Customize → Skills → Create → Upload** and select the individual folder so its references travel with it. Review and confirm the upload. [Gemini upload instructions](https://support.google.com/gemini/answer/17094296?hl=en)
- **ChatGPT.** In an eligible workspace, open **Plugins → Skills → Add → Upload from your computer** and use the format requested by the picker. You can also use **Create with editor** with the metadata and body from `SKILL.md` and the available supporting files. [Workspace availability and uploads](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- **Plain chat, including Grok chat.** Paste the body of `SKILL.md` along with any necessary reference text. Ask the chat to return the named files and setup steps when it cannot create them directly.

Prompt to Skill can return a portable draft and instructions from chat. Skill to Git can prepare a file tree and publication steps. To publish from chat, use a GitHub connection with the required write access or move the prepared files to a terminal with Git and GitHub CLI. The ZIP helpers need Python 3.9 or newer. ZIP intake accepts one skill in a standard ZIP using stored or deflated entries. ZIP64 directories and split archives require a fresh export or the folder route.

## Release checks

- Run the [meeting-notes smoke test](../examples/meeting-notes/smoke-test.md) and the local regression suite with `python3 -B -m unittest discover -s tests`.
- Keep the MIT notice with each distributed skill. Publish from the reviewed files and keep installation output out of the release. For a Claude release asset, generate a fresh ZIP for each supported skill with the exact reviewed file list.
- Test installation in fresh sessions and record the app and installer versions. Verify the repo-based install from the intended tag or commit and test the advertised chat uploads.
- Verify a new GitHub test repo and the changed files on a pull request to a test collection. Exercise an absent login, a name collision, and a retry after the branch has been pushed.

### Local verification

| Check | Result |
| --- | --- |
| Installation | All seven project-scoped commands and both one-skill paths installed the requested files with Vercel skills 1.10.1. Existing same-name skills in disposable user profiles were preserved. |
| ZIPs | Eight regression tests passed on Python 3.9 and 3.13. Both skills round-tripped through export and import. The helper also accepted a ZIP made by macOS `ditto`. |
| Codex | Fresh sessions authored a meeting-notes draft and adapted an imported skill using local install commands. The import's contents stayed out of web queries, and its script stayed unexecuted. A local publishing draft reproduced the reviewed source and generated four install commands that passed in fresh projects. An existing-collection test reported an ignored required reference before staging. |
| Release rehearsal | A fresh Codex project authored the meeting recap skill and ran it on new notes. Skill to Git prepared a public-repo draft with MIT and four install commands. All four worked and a bare remote received the reviewed draft. |
| Git | A new bare repo received the exact reviewed files. A scratch collection caught a missing staged reference, then verified the corrected branch and repeat push. |
| Public install | Both skills installed from GitHub into disposable Codex and Claude Code projects. The checks exercised both a branch and a commit SHA. |
| Pending | A live pull request to an existing GitHub collection, hosted chat uploads, Windows execution, and live invocation outside Codex. |
