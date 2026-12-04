# README for a published skill

Start with what the skill does and a request someone can try. Put prerequisites before the commands. Use Node.js 22.20 or newer and npm for the Vercel installer, and name any capabilities the skill itself needs. Give one line per applicable coding app, with at least four when the skill's runtime supports them. For example, for a published skill named `meeting-notes`:

| App | Command |
| --- | --- |
| Codex | `npx skills@1.10.1 add OWNER/REPO@REF -a codex --skill meeting-notes` |
| Claude Code | `npx skills@1.10.1 add OWNER/REPO@REF -a claude-code --skill meeting-notes` |
| Cursor | `npx skills@1.10.1 add OWNER/REPO@REF -a cursor --skill meeting-notes` |
| GitHub Copilot | `npx skills@1.10.1 add OWNER/REPO@REF -a github-copilot --skill meeting-notes` |
| Antigravity CLI | `npx skills@1.10.1 add OWNER/REPO@REF -a antigravity-cli --skill meeting-notes` |
| Gemini CLI with supported authentication | `npx skills@1.10.1 add OWNER/REPO@REF -a gemini-cli --skill meeting-notes` |
| Grok Build CLI | `npx skills@1.10.1 add OWNER/REPO@REF -a grok --skill meeting-notes` |

Fill in the repo, skill name, and a verified tag or commit. Run the install in a fresh checkout for the intended project. For local-only preparation, include the same concrete commands with `.` as the source. Run them from the prepared repo root. If you cannot verify the local installer, label the commands as awaiting an install test and include a short manual copy option with the app's destination folder. Check the shared and app-specific skill directories before installing into an existing project. Private repos require GitHub access through Git, GitHub CLI, or SSH. For a collection, follow the existing README style. If you document commands for a PR, mark them as available after merge unless the command refers to a verified PR branch. Check discovery with `npx skills@1.10.1 add <source> --list` before recommending an install line. If the installer misses a nested folder, use a verified folder URL or document where to copy the whole folder manually. [Installer flags](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) · [Target paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)
