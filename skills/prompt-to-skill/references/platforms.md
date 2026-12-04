# Set up a skill for the current app

Keep one Agent Skills folder as the source. Identify the exact product from the user's request or the session identity before choosing a route. For example, Gemini Apps and Gemini CLI have different installation methods. When the host is unknown, offer the portable folder and the install options. Make a separate export only when a target requires another layout, frontmatter, or a substitute for an unavailable capability. Explain any change to behavior.

## Coding assistants

For a local output with `skills/<name>/SKILL.md`, give a project install line the user can run from the output directory, for example `npx skills@1.10.1 add . -a codex --skill meeting-notes`. Use the actual name and target. It requires Node.js 22.20 or newer, npm, and access to the installer. Open the installed skill in a fresh session in that project.

For an adapted copy, keep the command pointed at that copy. Switch to a verified `OWNER/REPO@REF` only after confirming that it resolves to the reviewed version. For an existing collection, check installer discovery or use a verified folder URL. Private sources require access through Git, GitHub CLI, or SSH. [Installer flags](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

Use a fresh checkout for the first install. Before installing into an existing project or adding `-g` for a user-wide install, check both the app's destination and the installer's shared `.agents/skills/` destination at that scope. Keep an existing differing skill intact and offer the fresh-checkout or manual route. The folders below are the usual user-level destinations for manual copies. [Installer target IDs and paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)

| App | Installer target | Manual folder | First check |
| --- | --- | --- | --- |
| Codex | `codex` | `~/.agents/skills/` | Find `$<name>` in the skill picker. |
| Claude Code | `claude-code` | `~/.claude/skills/` | Try `/<name>` with the sample request. |
| Cursor | `cursor` | `~/.cursor/skills/` | Look for the skill in Agent chat and try the sample. |
| GitHub Copilot | `github-copilot` | `~/.copilot/skills/` | Use an Agent Skills-enabled surface and try the sample. |
| Antigravity CLI | `antigravity-cli` | `~/.gemini/config/skills/` | Check `/skills`, then try `/<name>`. |
| Gemini CLI | `gemini-cli` | `~/.gemini/skills/` | On an installation with supported auth, check `/skills list`. |
| Grok Build CLI | `grok` | `~/.grok/skills/` | Try `/<name>` in the terminal UI. |

Grok Build's Agents Window has a separate manual route through `~/.agents/skills/`. Use Antigravity CLI for the current Google terminal route and offer Gemini CLI when the user's authentication still works. [Grok Build CLI](https://docs.grok.com/build/features/skills-plugins-marketplaces) · [Grok Agents Window](https://docs.grok.com/build/agents-window/help/customization/skills) · [Antigravity CLI](https://antigravity.google/docs/skills) · [Gemini CLI transition](https://github.com/google-gemini/gemini-cli/discussions/28017)

## Chat apps

- **Claude.** Make one fresh ZIP per skill, with the named folder at the root. Review the exact list of files, check for private examples and credentials, and use the installed skill's [export helper](../scripts/pack_skill.py) with Python 3.9 or newer. For example, `python3 <helper-path> skills/meeting-notes meeting-notes.zip -- SKILL.md references/example.md`. List the files needed by the generated skill and its applicable license. The helper refuses links and an existing output filename. Upload under **Customize → Skills**, with code execution available. [Claude custom skill packaging](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- **Gemini Apps.** Under **Customize → Skills → Create → Upload**, select `SKILL.md` for a single-file skill or the folder when the skill has resources. Check resource support and provide a manual substitute for scripts that need internet access. [Gemini Apps skill uploads](https://support.google.com/gemini/answer/17094296?hl=en)
- **ChatGPT.** In an eligible workspace use **Plugins → Skills → Add**. Offer the skill files for the upload picker or mapped name, description, and instructions for **Create with editor**. Check the workspace's accepted upload format before packaging. [ChatGPT Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)
- **Other chats, including Grok chat.** Where there is no confirmed skill install route, provide a paste-ready block with the full workflow and essential text references. Include instructions for any steps that need to run outside chat.

Review imported files before installation or invocation. Check discovery and try the matching and unrelated requests in a fresh, restricted session. Report the steps you verified.
