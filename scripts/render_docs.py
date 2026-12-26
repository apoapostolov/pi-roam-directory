#!/usr/bin/env python3
"""Render the Pi Roam Directory README and category pages from data/plugins.json.

Standard library only. Deterministic and idempotent: running it twice produces
the same files.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "plugins.json"
CATEGORIES_DIR = ROOT / "categories"
README_PATH = ROOT / "README.md"

# Preserve the established category order from the original README. Categories
# not listed here are appended alphabetically so new categories still render.
CATEGORY_ORDER = [
    "Approvals, Secrets & Sign-in",
    "Sandboxes & Machines",
    "Cloud & Subscription Providers",
    "Local Models, Routers & Model Pickers",
    "Git, PRs & Code Review",
    "Editors, Terminals & Dev Tools",
    "Context, Compaction & Memory",
    "Chat Editing, Branching & Quotes",
    "Multi-Agent, Swarms & Orchestration",
    "Plans, Tasks, Skills & MCP",
    "Session Sidebar, Projects & Naming",
    "Inbox, Boards & Notifications",
    "Messaging & Collaboration",
    "Search, Web & Browsing",
    "Voice, Dictation & Media",
    "Automation & Scheduling",
    "Themes & Appearance",
    "Inline Widgets, Visuals & Canvas",
    "UI Layout, Input & Accessibility",
    "Notes, Learning & Onboarding",
    "Quotas, Limits & Cost",
    "Telemetry, Speed & Host Monitors",
    "Remote Access & Host Utilities",
    "Fun & Games",
]

VERSION_RE = re.compile(r"^(v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\.\s*", re.S)

README_TEMPLATE = """# Pi Roam Directory

A hand-verified, categorized directory of plugins and apps for **Pi Roam**, Earendil's open-source agent workspace.

- Catalog data: [`data/plugins.json`](data/plugins.json) ({total} community Pi Roam plugins across {repo_count} public repositories and packages)

## Contents

- [Pi Roam plugins vs Pi CLI extensions](#pi-roam-plugins-vs-pi-cli-extensions)
- [Installing a plugin](#installing-a-plugin)
- [Community Pi Roam plugins and apps](#community-pi-roam-plugins-and-apps)
- [Requirement notes worth knowing](#requirement-notes-worth-knowing)
- [Verification and freshness](#verification-and-freshness)
- [Submit a plugin](#submit-a-plugin)
- [Credits](#credits)

## Pi Roam plugins vs Pi CLI extensions

A **Pi Roam plugin** is a folder with a `plugin.json` manifest (schema `https://pi.dev/schemas/pi-roam-plugin.schema.json`; fields `name`, `version`, `title`, `description`, optional `icon` and `requires`) plus `plugin.ts` and optional `server.ts`, `worker.ts` and `web.tsx` facets. It imports only from `@earendil-works/pi-roam/v1*`. Plugin names are dot-separated; `pi.` and `earendil.` prefixes are reserved for built-ins and Earendil.

A **Pi CLI extension** (`pi.extensions`, `ExtensionAPI`, `@earendil-works/pi-coding-agent`) is a different system and does **not** load in Pi Roam. A Pi CLI extension can be wrapped by a Pi Roam plugin, as `fu5ha.web-access` does for `pi-web-access`.

## Installing a plugin

From a terminal on the Pi Roam machine:

```bash
pi-roam plugin install npm:<package>
pi-roam plugin install git:github.com/<owner>/<repo>
pi-roam plugin install <folder>
```

You can also install from the UI: **Plugins > Add plugin**, paste the source (npm name, git URL or folder path), choose **Look up**, review the plugin names, then choose **Install**. Some git installs take `--yes`. A folder source is loaded in place; edit it and choose **Apply** on the Plugins page to reload. To remove a source, open it under Plugins and remove it. Review code before installing because plugins run on the Pi host.

## Community Pi Roam plugins and apps

{total} verified community plugins across {repo_count} repositories and packages, grouped by category. Every row is backed by a real `plugin.json` manifest in the linked public repository; the full description, requirements, manifest path and verification source are in [`data/plugins.json`](data/plugins.json). Versions come from each `plugin.json`.

Each category has its own page with the A–Z plugin table:

| Category | Plugins | Browse |
|---|---:|---|
{category_rows}

## Requirement notes worth knowing

- **Monorepos and folder installs:** `thelaggingway/pi-roam-plugins`, `PepijnSenders/pi-roam-plugins`, `haytham818/pi-roam-plugins`, `xingkaixin/pi-roam-plugins` and `henn1001/pi-roam-stuff` install as one source and expose several plugins (disable individually under Plugins). `luongnv89/pi-roam-plugins` installs both Own server and Statusline together; `claudejaune/OmaRoam` installs both OmaPixel and OmaThemes. `narumiruna/pi-roam-plugins` is an npm workspace: run `npm ci` at the repo root, then install each `packages/<name>` folder separately (Node.js 26.15.1+). `IliaFF/my_pi_roam`, `Sawyer-Powell/systems`, `forge-z/pi-roam-apps`, `jan-bures/pi-roam-plugins`, `jal-co/pi-radius-experiments`, `thehumanworks/pi-roam-plugins`, `nickolaj-jepsen/agents`, `thurstonsand/ansiblonomicon`, `no-phux/phux`, `justmytwospence/pifi`, `ram4-dev/pi-roam-mobile`, `rolandkakonyi/pi-roam-notifications`, `sotte/pi-roam-quote-selection`, `moor84/pi-roam-linear`, `rolandkakonyi/pi-roam-remote-sessions`, `rolandkakonyi/pi-roam-device-link` and `tavon-ai/pi-remote-session` require installing a specific subfolder or a local checkout path; commands with `<checkout>`, `"$PWD"` or `./` assume a clone on the Pi host. For `jbly-dev/pi-roam-plugins`, install only the `fast/` folder for Fast; Git workspaces must first be verified and staged with `workspaces/stage.mjs` and installed from that staged path, never the repository root.
- **Personal configuration repositories:** `jalaxy33/pi-roam-dotfiles`, `thurstonsand/ansiblonomicon`, `Sawyer-Powell/systems`, `nickolaj-jepsen/agents`, `jal-co/pi-radius-experiments` and `jan-bures/pi-roam-plugins` are maintained for their authors' own setups. They contain real manifests and are listed for reference, but read the code before installing.
- **Sign-in and external accounts:** `atlas.github` needs `gh` installed and signed in on every machine a session uses. `atlas.connectors` needs your own Slack/Google OAuth apps. `fireproof.oidc` needs an OIDC provider plus public HTTPS and `pi-roam config check`. `badlogic.discord` needs a Discord bot application; `forge.telegram` needs a Telegram bot; `phux.mail` needs phux 0.181+; `roberto.google.subscription` needs the Pi CLI on the same machine. `local.linear` needs a Pi owner account and a read-only Linear personal API key. `rolandk.devicelink` requires `pi.sign-in`. `nstfn.quota` reads quota data from local Codex, Claude Code and Antigravity CLIs on the Pi server rather than calling a billing API. `montimage.own-server` needs Tailscale or an SSH tunnel and no Radius account.
- **Speech and voice services:** `badlogic.voice` and `demo.gamelab` need a running speech service (Earendil's `sts-server` is referenced by the READMEs). `sawyer.voice` uses `pi-codex-voice`. `andornaut.whisper-dictation` needs a Wyoming Faster Whisper server. `atlas.voice` uses browser speech recognition. `roamdictation.local` needs T3 Code's speech runtime plus the Qwen3 ASR 0.6B Q8_0 model on the Pi server under the same OS account, and microphone access over HTTPS or localhost.
- **Sandboxes and cloud machines:** `cubicle.boxes` (Cubicle account), `codewire.environments` (Codewire `cw` CLI signed in/configured), `flydotio.sprites` (Fly.io Sprites credentials), `tuist.sandboxes` (Tuist sign-in, bills while running, needs Pi Roam 1.11+), `badlogic.gondolin` (local Gondolin micro-VM), `yorha.bunker` (SSH hosts via `pi.ssh`). `prinova.cua` is Windows-only desktop automation with per-app approvals. `roam.workspaces` needs local POSIX storage, Git worktrees, `/bin/sh`, Node 26.15.1+ and npm on the Pi server.
- **Models and remote access requirements:** `roam.fast` only applies to built-in OpenAI and OpenAI Codex responses on selected GPT models; Fast and Ultra Fast are paid service tiers and eligibility is not guaranteed. `rolandkakonyi.remotes` needs Pi Roam 1.10 or 1.11 on both Pis, the same plugin revision on each, a trusted HTTPS origin reachable from the local Pi, and a one-time pairing code. `tavon.remote-session` is an early pilot: the local Pi CLI and bundled Roam worker plugin must be updated together, and you should not prompt from Roam while the CLI is actively writing. `railway.public-domain` comes inside an unofficial Railway/Docker template that is not made or endorsed by Earendil; it uses a one-time owner sign-in link that works for 10 minutes.
- **OS-specific and companion apps:** `rolandk.notifications` is macOS-only and requires `./macos/install.sh` before adding the `plugin` folder. `ram4.mobile` is the server plugin for the companion iOS/Android client in the same repo. `clickpm.odin` bridges to the separate native Pi Roam Remastered shell and needs a build with submodules. `rolandkakonyi.browser` needs Chromium installed via Playwright.
- **Install string caveats from source READMEs:** `rolandkakonyi/pi-roam-browser` still tells users to add `git:github.com/rolandkakonyi/pi-browser@main` although the repository is `pi-roam-browser`; the catalog uses the repository name and flags the discrepancy. `badlogic/pi-build-your-pi` is marked a prototype and is installed by placing the folder in a Pi plugin folder. `badlogic/pi-gamelab` originated in Mario Zechner's personal plugin root. `nicabarnimble/pi-roam-datastar` is a developer example loaded manually and opened under `/x/nicabar.datastar/...`. `posvdm.web-search` is published on npm as `pi-roam-web-search` and returns an error when the current model provider has no built-in search tool. `narumiruna.*` manifests are still versioned `0.0.0`. `moor84/pi-roam-linear` is installed in place with `pi-roam plugin install "$PWD"` from inside the clone.
- **Prototypes and samples:** `demo.build`, `nicabar.datastar`, `nicabar.otel`, `jalco.ask`, `jalco.pierre`, `cliproxyapi` (from personal dotfiles) and the early pilots `tavon.remote-session`, `local.linear` and `narumiruna.*` are early, experimental or example-grade plugins rather than polished products.

## Verification and freshness

- **Manifest verification:** Every plugin listed in this directory has a verified `plugin.json` manifest in its linked public GitHub repository (official built-in `pi.*` plugins, test fixtures, and `.claude-plugin`/`.codex-plugin`/`.grok-plugin` manifests are excluded).
- **Sorting:** Categories are sorted alphabetically (A–Z) by plugin name inside each category.

## Submit a plugin

Submissions are welcome. A pull request should add one plugin (or one monorepo with per-plugin rows) to [`data/plugins.json`](data/plugins.json), then run:

```bash
python3 scripts/render_docs.py
```

This deterministically regenerates `README.md` and `categories/<slug>.md` from `data/plugins.json`; commit the updated JSON and generated docs together. Maintainers can also regenerate `categories/*.md` with the same command after editing the catalog.

Requirements:

- The repository must contain a real Pi Roam plugin: `plugin.json` at the root or a clearly documented plugin folder, plus `plugin.ts` (or app/server/web facets) importing from `@earendil-works/pi-roam/v1*`.
- Include a public repository URL and a working install command (`pi-roam plugin install npm:...`, `git:...` or a documented folder path).
- Provide a short English description plus any account, service, OS or companion-app requirements.
- Pi CLI extensions, Roam Research plugins and unrelated "roam" projects should not be submitted here.
- Use one category from the list in `data/plugins.json` and keep fields in the existing schema: `id, name, scope, category, description, repo_url, demo_url, install_cmd, author_name, author_github, verified_source, notes`.

Steps: fork this repository, add the JSON entry to `data/plugins.json`, run `python3 scripts/render_docs.py`, verify links and install commands, then open a pull request (the repo includes `.github/PULL_REQUEST_TEMPLATE.md`).

## Credits

All plugin authors retain credit for their work; their names and repository links appear in each category table.
"""


def slugify(category: str) -> str:
    """Lowercase kebab-case slug, using 'and' for '&'."""
    text = category.replace("&", " and ")
    text = re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-").lower()
    return re.sub(r"-+", "-", text)


def cell(value: str | None) -> str:
    """Escape a value for a single Markdown table cell."""
    text = (value or "").replace("\r", " ").replace("\n", " ")
    return text.replace("|", "\\|").strip()


def extract_version_and_notes(notes: str | None) -> tuple[str, str]:
    notes = (notes or "").strip()
    match = VERSION_RE.match(notes)
    if match:
        return match.group(1), notes[match.end():].strip()
    return "", notes


def render_row(plugin: dict) -> str:
    name = cell(plugin.get("name"))
    plugin_id = cell(plugin.get("id"))
    repo_url = (plugin.get("repo_url") or "").strip()
    version, _notes = extract_version_and_notes(plugin.get("notes"))
    version_html = f"`{plugin_id}`<br>{cell(version)}" if version else f"`{plugin_id}`"
    plugin_cell = f"**[{name}]({repo_url})** {version_html}"
    description = cell(plugin.get("description"))
    author_name = cell(plugin.get("author_name"))
    author_github = (plugin.get("author_github") or "").strip()
    if author_github:
        author_cell = f"[{author_name}]({author_github})"
    else:
        author_cell = author_name
    install_cmd = cell(plugin.get("install_cmd")).replace("`", "\\`")
    install_cell = f"`{install_cmd}`"
    links = [f"[GitHub]({repo_url})"]
    demo_url = (plugin.get("demo_url") or "").strip()
    if demo_url:
        links.append(f"[Demo]({demo_url})")
    links_cell = " · ".join(links)
    return (
        f"| {plugin_cell} | {description} | {author_cell} | "
        f"{install_cell} | {links_cell} |"
    )


def ordered_categories(categories: list[str], counts: dict[str, int]) -> list[str]:
    known = [c for c in CATEGORY_ORDER if c in counts]
    extra = sorted((c for c in categories if c not in known), key=str.lower)
    return known + extra


def render_category(category: str, plugins: list[dict]) -> str:
    sorted_plugins = sorted(
        plugins, key=lambda p: ((p.get("name") or "").lower(), (p.get("id") or "").lower())
    )
    lines = [
        "← [Back to Pi Roam Directory](../README.md)",
        "",
        f"# {category}",
        "",
        f"_{len(sorted_plugins)} plugins_",
        "",
        "| Plugin | What it does | Author | Install | Links |",
        "|---|---|---|---|---|",
    ]
    lines.extend(render_row(p) for p in sorted_plugins)
    return "\n".join(lines) + "\n"


def main() -> None:
    plugins = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    categories: list[str] = []
    grouped: dict[str, list[dict]] = {}
    for plugin in plugins:
        category = plugin["category"]
        if category not in grouped:
            categories.append(category)
            grouped[category] = []
        grouped[category].append(plugin)

    CATEGORIES_DIR.mkdir(parents=True, exist_ok=True)

    slugs: dict[str, str] = {}
    for category in categories:
        slug = slugify(category)
        if slug in slugs.values():
            raise SystemExit(f"Duplicate category slug: {slug}")
        slugs[category] = slug

    expected_files = {f"{slugs[c]}.md" for c in categories}
    for existing in CATEGORIES_DIR.glob("*.md"):
        if existing.name not in expected_files:
            existing.unlink()

    for category in categories:
        output = CATEGORIES_DIR / f"{slugs[category]}.md"
        output.write_text(render_category(category, grouped[category]), encoding="utf-8")

    ordered = ordered_categories(categories, {c: len(grouped[c]) for c in categories})
    repo_count = len({p.get("repo_url") for p in plugins})
    category_rows = []
    for category in ordered:
        slug = slugs[category]
        count = len(grouped[category])
        category_rows.append(
            f"| {cell(category)} | {count} | [{slug}.md](categories/{slug}.md) |"
        )

    readme = README_TEMPLATE.format(
        total=len(plugins),
        repo_count=repo_count,
        category_rows="\n".join(category_rows),
    )
    README_PATH.write_text(readme, encoding="utf-8")


if __name__ == "__main__":
    main()
