<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/squadra-logo-dark.svg">
  <img src="assets/squadra-logo-light.svg" alt="Squadra" height="96">
</picture>

# Squadra 3+

**Your coding agents, one team — and proof for every step.**

Coordinate Claude Code, Codex and Cursor with shared tasks, independent reviews and a local dashboard.

**Free and open source** — MIT licence, no account, everything runs on your machine.

**Version 3.16.1** · Python 3.12+ · macOS / POSIX

**English** · [Italiano](README.it.md) · [Privacy](PRIVACY.md)

[Overview](#overview) · [Install](#start) · [First steps](#first-steps) · [Prompts](#prompts) · [Dashboard](#dashboard) · [Plugins](#plugins) · [Commands](#commands) · [Guides](#reference) · [What's new](#news) · [Community](#community) · [Sponsor](#support)

</div>

[![Cisco security scan](https://img.shields.io/github/actions/workflow/status/dagoSte/squadra/cisco-skill-scan.yml?branch=main&label=Cisco%20security%20scan&logo=cisco)](https://github.com/dagoSte/squadra/actions/workflows/cisco-skill-scan.yml) [![Latest release](https://img.shields.io/github/v/release/dagoSte/squadra?label=release&color=2ea44f)](https://github.com/dagoSte/squadra/releases/latest) [![License](https://img.shields.io/github/license/dagoSte/squadra?color=blue)](https://github.com/dagoSte/squadra/blob/main/LICENSE) [![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)](#start) [![Dependencies: Python standard library only](https://img.shields.io/badge/dependencies-stdlib%20only-brightgreen)](#start) [![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-D97757?logo=claude&logoColor=white)](#start) [![Codex plugin](https://img.shields.io/badge/Codex-plugin-412991?logo=openai&logoColor=white)](#start) [![Platform](https://img.shields.io/badge/platform-macOS%20%7C%20POSIX-555)](#start) [![GitHub stars](https://img.shields.io/github/stars/dagoSte/squadra?style=flat&logo=github&color=yellow)](https://github.com/dagoSte/squadra/stargazers) [![Last commit](https://img.shields.io/github/last-commit/dagoSte/squadra)](https://github.com/dagoSte/squadra/commits/main)

[What the security scan covers](#security-scan).

<a id="overview"></a>
## What Squadra does

Squadra helps several windows of coding agents work on one project as a team: one coordinates, others build, and a window that did not write the code reviews it. Assignments, decisions, executed checks and review reports stay in one shared registry on your computer.

Use it when work spans several agent sessions and you need to see who owns each task, which code was checked and what still needs a decision. Each window can work in its own checkout while sharing the same record.

| Part | What it does |
|---|---|
| **Skill** | Gives the agents the coordination workflow to follow. |
| **CLI** | Records tasks, messages, checks and decisions. |
| **Dashboard** | Shows progress, evidence and requests for your input. |

**Team setup:** start with a Claude coordinator, then join your Codex, Claude or interactive Cursor windows. The [team rules](#team-rules) explain the roles and limits.

![Squadra summary in English: one sentence on where the work stands, plain tiles, and one card per task](docs/images/dashboard-overview-en.png)

*The Summary on a synthetic Atlas registry ([Italian](docs/images/dashboard-overview-it.png), [dark theme](docs/images/dashboard-overview-dark-en.png)). Recorded texts such as briefs, the owner's words and messages stay as written, here in Italian. The examples contain no customer data and do not measure model quality.*

**Watch the 80-second tour — turn the sound on in the player:**

https://github.com/user-attachments/assets/69f512be-775c-40ae-95c2-e1e403b3f5d1

<a id="what-makes-it-different"></a>
## Why use Squadra

- **One registry for every window.** Assignments, proofs and decisions stay on your computer, not in a chat's memory.
- **Whoever writes it does not review it.** Every change is checked by a window that did not write it.
- **Proof bound to the exact code.** If the code changes after the proof, proof and review no longer count.
- **Confirmed before work starts.** A task starts only when its recipient confirms receiving it.
- **Questions with the sentence ready.** When a decision is yours, you get the options, a recommendation and the exact words to answer.
- **A dashboard in plain words**, in Italian or English, to follow everything live.
- **Claude, Codex and Cursor together**, and open to community plugins.
- **One view of what every AI window spends.** Tokens per window, model and task across Claude Code and Codex, with advice on which window or model should take the next task, computed on your computer.

### Model and effort for each window

Each new window first asks whether to enable automatic model and effort selection. Turn it on or off from the CLI; role aliases share the choice and a replacement session asks again.

```sh
squadra models --actor builder
squadra models --actor builder --auto on
squadra models --actor builder --auto off
```

With automatic selection enabled, small work bounded by a valid light-route contract can use the economy profile; complex or uncertain work and independent reviews use the quality profile. Profiles are configurable. The CLI shows the requested model, effort and reason for the selection or fallback; existing proof, review, permission and budget rules still apply.

This applies to new turns managed by `squadra run`. An interactive session already running keeps its settings. The Windows, Usage and Balance views show observed client model/effort with source and time, separately from requested settings and token totals. These are client settings, not a measurement of cognitive work or model quality. [Commands, profiles and limits](references/models.md).

<a id="start"></a>
## Installation

**Requirements:** Python 3.12+, Git and a browser for the dashboard. The runtime uses the Python standard library; Node.js is required for `selftest`. macOS / POSIX is the tested environment. [Full requirements and platform limits](#requirements).

### Recommended: install with one sentence

<a id="one-sentence"></a>
**Install it with one sentence.** Paste this into Claude Code, Codex or Cursor:

```text
Install Squadra by following https://github.com/dagoSte/squadra/blob/main/SETUP.md: show me the plan first, wait for my yes, then install it and check that it works.
```

The agent checks what you already have, shows each command with what it changes and how to undo it, waits for your yes, installs and runs a one-second check.

One act stays with you: `/reload-plugins` in Claude Code, or a new session in Codex or Cursor.

<details>
<summary><strong>Other installation methods: plugin or standalone command</strong></summary>

### With /plugin

In Claude Code:

```text
/plugin marketplace add dagoSte/squadra
/plugin install squadra@squadra
```

In a terminal, for Codex:

```sh
codex plugin marketplace add dagoSte/squadra
codex plugin add squadra@squadra
```

The plugin brings the skill, its scripts, references and dashboard. It does not put the `squadra` shell command on your PATH: agents run `python3 <skill folder>/scripts/squadra.py`, also for the instructions Squadra prints, such as `squadra ack …`. To have the `squadra` command itself, use the standalone installer below instead of the plugin. Use either the plugin or the standalone installer, not both, so the skill is not registered twice.

### Standalone installer (adds the `squadra` command)

```sh
git clone https://github.com/dagoSte/squadra.git
cd squadra
python3 -B scripts/install.py \
  --backup "$HOME/.local/state/squadra/install-backup-001"
export PATH="$HOME/.local/bin:$PATH"
squadra --version
```

Install from a clean, committed checkout with a **new backup directory** each time; the installer keeps your previous skills and launcher, so you can roll back: `python3 -B scripts/install.py --undo <backup folder>` restores the earlier skills and keeps the backup. The `export PATH` line lasts for that terminal only: add it to your shell profile (for example `~/.zshrc` or `~/.bashrc`) so new terminals find `squadra`. Without installing, run `python3 -B scripts/squadra.py <command>`. [Details and rollback](references/start.md#install-and-join-details).

</details>

<a id="updating"></a>
<details>
<summary><strong>Updating an existing installation</strong></summary>

### Updating

**With /plugin.** In Claude Code, run `/plugin marketplace update squadra`, then `/plugin update squadra@squadra`, then restart Claude Code. For Codex, run `codex plugin marketplace upgrade`, then `codex plugin add squadra@squadra` again.

**With the standalone installer.** From 3.6.1 on, releases keep their history: run `git pull`, then the installer again, with a new backup folder each time. A checkout of 3.6.0 or earlier needs `git fetch origin` and `git reset --hard origin/main` instead, which discards any local edit in that checkout.

```sh
git pull
python3 -B scripts/install.py \
  --backup "$HOME/.local/state/squadra/install-backup-002"
squadra --version
```

Every release raises the version number, except a refresh that adds to a release under the same number, as 3.10.2 did on 17 October 2026. Plugins installed from the Store keep their version until `squadra plugin install <name>` runs again from the new release ([Plugins bundled in your release](#plugin-store)). Open windows keep the version they read until they restart, and a running squad keeps its protocol until you switch it explicitly.

**Updating to 3.13.x: reclaim the space you already have.** Nothing is compacted or deleted at update or at opening. After updating every window, tell the coordinator «Use squadra to compact the storage of the registry at /path/to/registry»: it previews `storage adopt` (checkpoints and saves made before 3.13), `storage compact` (shared bytes, legacy candidates sealed read-only, nothing deleted) and `storage purge --dry-run`, and applies each step only on your word. `doctor --resume` proposes the same sentence when there is space to reclaim.

**Updating to 3.11.1:** upgrade every window together and reinstall bundled plugins. `replace`, `wait`, `access probe`, `ready` and onboarding settings write journal format 4, which 3.11.0 and older clients refuse instead of ignoring it.

**Updating to 3.11.0:** upgrade every window and reinstall bundled plugins before creating new tasks or reassigning reads. New tasks use frozen delivery and journal format 3; older clients refuse it. Historical tasks retain their previous behavior. The installer also adds the `migliora` skill.

**Updating from 3.10.3 or 3.10.2 to 3.10.4: the registry stays as it is.**
- **Windows can move one at a time.** 3.10.2, 3.10.3 and 3.10.4 windows share the same registry; nothing is converted.
- **Update the coordinator first.** The rule that the other model reads binds the tasks a 3.10.4 window records, and an older window does not check it at `check` or `close`. Tasks recorded before the update keep closing as before.
- **Plugins from the Store:** run `squadra plugin install <name>` again, as after every release.

**Updating from 3.10.1 to 3.10.2: the registry stays as it is.**
- **Windows can move one at a time.** 3.10.1 and 3.10.2 windows share the same registry while you update them; nothing is converted.
- **Two things wait for the last window.** A settings change made from a 3.10.1 window puts the two new wait thresholds (`to-forward` and `plan`) back to their defaults. And removing a leaked file with a recorded decision makes a 3.10.1 window's full audit and dashboard fail on the missing file, so update every window before you remove one.
- **Plugins from the Store:** run `squadra plugin install <name>` again, as after every release.

**Updating from 3.10.0 or earlier to 3.10.1: less repeated history work, and every window must move together.**
- **Before you update,** the coordinator saves the squad: `squadra save --actor <coordinator> --to <a new folder>`. It is your way back.
- **Your registry is read as it is.** Nothing is converted and the history already written is not touched. From the first command on 3.10.1, new events are written in the lighter format.
- **Update every window at once,** Claude Code and Codex. A window still on 3.10.0 stops at the first new event with `Event integrity failure at sequence N`. That is on purpose: an old version stops rather than accept events it cannot read. Nothing is lost: update that window and it carries on.
- **No way back on the same registry.** After the update, 3.10.0 cannot use that registry. To go back, restore the save you made before updating, with either version, then keep using the old version on the restored copy: the first command of 3.10.1 or later on it writes the newer format again.
- **If in doubt,** run `squadra doctor` on 3.10.1: it says when a registry needs 3.10.1 or later.
- **Plugins from the Store:** run `squadra plugin install <name>` again, as after every release.
- **If you installed Squadra from the Claude directory,** you get the version the directory lists until it moves to 3.10.1.

The first window to write an older or moved registry builds its cache; other windows wait. If a command says `registry busy, retry`, retry after that first write finishes.

</details>

<a id="requirements"></a>
<details>
<summary><strong>Full requirements: self-test, native runners and platform limits</strong></summary>

**Requirements:** Python 3.12+, Git and the Python standard library. **Node.js** runs the dashboard's JavaScript checks in the test suite and in `selftest`: without it they fail, they are never skipped. A browser for the dashboard; the Codex or Claude CLI only for the native runners. macOS/POSIX is the tested process environment; Windows process controls and recovery with submodules, LFS or sparse checkouts are not qualified.

</details>

<a id="first-steps"></a>
## First steps

After installation, give instructions in plain words; the agents run the commands. A **window** is one working session. All windows in the squad use the same registry.

1. **Start the coordinator.** Tell a Claude window: “Use squadra for this project. Use the registry at `/path/to/registry`. Find the other windows and introduce yourself; describe the work in plain words.” A Codex window called first does not coordinate: it gives you the sentence to type in a Claude window.
2. **Open the other windows** on that registry. The Claude window coordinates; each window confirms its assignment before starting.
3. **Give the coordinator a first task.** Describe the result you want and how to check it. The coordinator assigns the work and its independent review; the [example prompts](#prompts) give you ready-to-copy instructions.
4. **Open the dashboard** with `squadra dash --root /path/to/registry --open` (with the plugin install, ask the agent to open it) and follow each task: confirmation → work → executed check → another window's review → coordinator closure.

**When Needs you asks for your input**, answer the coordinator; elapsed time is not an answer. Closed work is never published automatically.

<details>
<summary><strong>Complete walkthrough: twelve steps and commands</strong></summary>

New to Squadra? Try these twelve steps once, end to end, on a test project. A **window** is one working session: a Codex, Claude or Cursor agent, or a person. Every window uses the same registry.

1. **Install** and set `export SQUADRA_ROOT=...` in every window.
2. **Create the registry and register each window** with `init` and `agent`.
3. **Find the windows and introduce yourself:** `census` lists them without writing; `send` and `transport` deliver the introduction; each window answers with `ack`.
4. **Say what the project is** in plain words with `brief --project`.
5. **Assign and explain the first task** with `task` and `brief --task`.
6. **The builder confirms and starts:** `ack`, then `start`.
7. **The builder proves and delivers:** `prove` runs the agreed check on the exact files; `deliver` hands them over.
8. **Someone else reads:** a reader who did not write the work records a verdict with `review`.
9. **The coordinator closes:** `check`, then `close`.
10. **Check who still answers:** the coordinator runs `ping --all`; `ping --sweep` puts an unanswered window in stand-by, which stops nothing it runs.
11. **Open the dashboard** with `dash --open`; «How to read this page» explains every term.
12. **Record what the owner says** with `decision`, `--owner-words`, `--channel` and `--task`.

Each step in more detail: [startup and presentation](references/start.md#install-and-join-details).

**The twelve steps as commands**

```sh
squadra census --project /path/to/project
squadra send --actor coord --to builder --id HELLO-builder --body-file /evidence/introduction.md
squadra transport --actor coord --message HELLO-builder --via manual
squadra ack --actor builder --message HELLO-builder
squadra brief --actor coord --project --file /evidence/project.md
squadra task --actor coord --id T1 --owner builder --reviewer reader \
  --title "Key rotation" --repo /path/to/builder-checkout \
  --scope-file /evidence/scope.md --proof-file /evidence/argv.json
squadra brief --actor coord --task T1 --file /evidence/t1.md
squadra ack --actor builder --message assign-T1
squadra start --actor builder --task T1
squadra prove --actor builder --task T1 -- python3 -B -m unittest discover -s tests -v
squadra deliver --actor builder --task T1
squadra ack --actor reader --message "review-ID-RETURNED-BY-DELIVER"
squadra review --actor reader --task T1 --verdict accepted --report /evidence/code-read.md
squadra check --actor coord --task T1
squadra close --actor coord --task T1
squadra ping --actor coord --all
squadra ack --actor builder --message "PING-ID-RETURNED-BY-PING"
squadra ping --actor coord --sweep
squadra decision --actor coord --reason "Owner instruction" --task T1 \
  --owner-words "Keep the old keys readable for a month" --channel typed-here
squadra dash --open
```

</details>

The same primitives can also be combined. `assign` includes the task brief and assignment checks; `join` forwards the presence call and introduction to the coordinator you name. Choose `--via manual` for a recorded manual handoff or `--via codex-queue` for a registered Codex recipient. `pickup` reads the resume checks and pending mail; `resume --actor ... --reason ...` retains the coordinator’s explicit state change. If a step fails, inspect its receipt and the recorded steps before retrying.

```sh
squadra assign --actor coord --id T2 --owner builder --reviewer reader \
  --title "Key rotation" --repo /path/to/builder-checkout \
  --scope-file /evidence/scope.md --proof-file /evidence/argv.json \
  --brief-file /evidence/t2.md --via manual
squadra join --id builder2 --identity ACTUAL-SESSION --session ACTUAL-SESSION \
  --role executor --client codex --repo /path/to/builder2-checkout \
  --coordinator coord --body-file /evidence/introduction.md --via manual
squadra pickup --actor builder2
```

<a id="prompts"></a>
## Example prompts

You talk to the agents in plain words; they run the commands. Copy a prompt into the window it is meant for and replace the paths and names. Every prompt works in Codex, Claude and interactive Cursor windows that have the squadra skill installed; a squad starts from a Claude window.

**Start a squad (in a Claude window, which becomes the coordinator)**

```text
Use the squadra skill for this project. Shared registry: ~/.local/state/squadra/atlas.
Read the project mandate first. Find the other Codex, Claude and Cursor windows working on it,
introduce yourself to each one and wait for their confirmations.
Then write a plain-words brief of the project and show me the progress table.
```

**Join an existing squad**

```text
Use the squadra skill. Shared registry: ~/.local/state/squadra/atlas.
Register this window, introduce yourself to the coordinator and wait for a role.
Do not take any task or resource until your assignment is confirmed.
```

**Reclaim disk space (coordinator, from 3.13)**

```text
Use squadra to compact the storage of the registry at ~/.local/state/squadra/atlas.
Adopt the old checkpoints, compact and preview the purge; show me each preview
and apply nothing without my word.
```

**Assign work (coordinator)**

```text
Create a task "Key rotation service" for the builder window, with the checkout at
/path/to/builder-checkout and the reviewer window as independent reader.
The proof is the whole test suite. Write a brief that says why the task exists,
for whom, and when it is finished. Then hand it over and wait for the builder's ACK.
```

**Where are we?**

```text
Show me the progress table from the registry: in progress, to do and done, with who is doing what.
Tell me in one sentence what is blocked and whether anything needs my decision.
```

<details>
<summary><strong>More prompts:</strong> build, review and close, dashboard, decisions, pause and resume, context handover, plugins, worth remembering, the rules in practice</summary>

**Build and deliver (builder window)**

```text
Confirm your assignment, then build it in your own checkout.
When the change is ready, freeze it, run the agreed proof on the exact files and deliver it
to the reviewer. Record one output with the result and the next step, then stop.
```

**Ask for an independent review (reviewer window)**

```text
Confirm the review handoff you received, then read the frozen candidate on a private copy.
Run your own probes, write the report first, and record your verdict with the requirements
it covers. Only grave findings block; list the rest as follow-ups with an owner.
```

**Close a task (coordinator)**

```text
Check that the proof and the review concern the same candidate, then close task T1.
Take a checkpoint and show me the progress table. Do not publish anything.
```

**Open the dashboard**

```text
Open the squadra dashboard for this registry in my browser.
```

A Codex window whose sandbox blocks network access cannot open the dashboard's local port: ask a Claude window.

**Record a decision (coordinator)**

```text
Record my decision in the registry, linked to task T1, as typed here:
"Keep the old keys readable for a month." Then tell the builder.
```

**Pause and resume (coordinator)**

```text
Pause the squad: stop only the processes you own, save the registry and the code, and prove
the save with a real restore check. I will tell you when to resume.
```

```text
Resume the squad: re-read the mandate and the registry, reconcile sources and resources,
record the resume and tell me the next step.
```

**Before a session change or a full context**

```text
Your context is getting full. Save a checkpoint and a complete handover with task, identity,
branch, open findings and the exact next step, so a fresh session can continue.
```

**Plugins** (the second prompt is for the coordinator)

```text
Show me the plugin page for "memo" in the dashboard: what it is, its settings and its drafts.
```

```text
I selected drafts and pressed "Send for review" in the dashboard. Read the plugin's AGENTS.md
and run only its consumer for the pending request, within your existing permissions.
Then tell me the outcome.
```

**Worth remembering at close**

```text
Before closing T1, answer the "worth remembering" question. Write da-ricordare.json with one
sentence per decision, constraint or trap, each with its evidence and how sure you are,
and no secrets, personal data or private paths. Attach it to your closing output.
```

**The rules in practice (coordinator)**

```text
We just closed T4. Look at where its time went in the dashboard and tell me, in one line,
how the next task can go faster. Then apply it when you assign the next one.
```

```text
Work in parallel: give every free window an independent task now, each with its own tree
and its own files, and merge the lanes yourself when they deliver.
```

```text
Show me the progress table with the time column: the board's measured times, plus your
estimate of what remains for each task, marked as an estimate.
```

```text
Before you report a number, an id or a path, read it from a command's output, not from memory.
```

```text
If a test pins something I asked to change, record my decision first, then change the test
and the code together.
```

```text
Before any paid call (models, voice, images), tell me the expected cost and a cap, and stop at the cap.
```

```text
Use the default final block: settle the seams, merge proven deliveries and freeze a
candidate. Claude and Codex non-authors read every delta; make one fix round and
re-read its deltas together. Keep non-grave carry-overs for the next milestone.
```

</details>

<a id="dashboard"></a>
## Dashboard: the work at a glance

`squadra dash --open` opens on the **Summary**: one sentence and four tiles say where the work stands, **Needs you** appears only when something waits for the owner, and one card per task shows its steps, who builds and who reads, and the next step. Each card opens the task's **story** in time order.

![A task's story: its history in time order, opened from its card](docs/images/dashboard-story-en.png)

Charts, sortable tables, a «Read» dialog for long texts, sounds and notices when a step closes, IT / EN and light / dark: [every part of the page, view by view](references/recovery.md#dashboard-page), with every screenshot in both languages.

Views: **Summary**, **Windows**, **Tasks**, **Mail**, **Communications**, **Decisions**, **Runs**, **Outputs**, **Timeline** and **History**; what each one shows is in [the page guide](references/recovery.md#dashboard-page). **Usage**, **Balance** and **System skills** have their own menu entries, shown below.

**Communications** shows who talks to whom, in plain sentences. Sent is not read: only a recorded confirmation proves reading.

![The Communications view: filters on top, who talks to whom, and a timeline in plain sentences](docs/images/dashboard-comms-en.png)

**Usage** shows the tokens each window spent, by day, window, model and task, read from the session files Claude Code and Codex already keep; it keeps the token counts, with the model, time and the session and message identifiers needed to count each message once, and never stores, shows or sends the text of the conversations ([details](references/usage.md)).

![The Usage page: measured tokens per day, by window and by model](docs/images/dashboard-usage-en.png)

**Balance** suggests which window or model should take the next task, by load, quota and similar work, with the numbers behind each suggestion; it assigns nothing ([details](references/skills/bilanciamento.md)).

![The Balance page: one piece of advice, the rules it checks with today's values, and each window's load and quota](docs/images/dashboard-balance-en.png)

**System skills** lists the six built-in skills ([errata](references/skills/errata.md), [previsione](references/skills/previsione.md), [rasoio](references/skills/rasoio.md), [bilanciamento](references/skills/bilanciamento.md), [migliora](references/skills/migliora.md), [contesto](references/skills/contesto.md)), with what each does, its recorded activity and the security scan result for its files.

![The System skills page: each built-in skill with what it does and its recorded activations](docs/images/dashboard-system-skills-en.png)

*The Usage, Balance and System skills pages on the same synthetic Atlas registry, with synthetic session files that contain no conversation text ([Italian](docs/images/dashboard-usage-it.png), [Balance in Italian](docs/images/dashboard-balance-it.png), [System skills in Italian](docs/images/dashboard-system-skills-it.png)).*

### What the reads caught

Open **Reads** in the dashboard to see recorded plan and code verdicts, in total and by task, and changed versions submitted after a request for changes, each linked to its report and task story. These are counts of reads and later versions, not of prevented defects or successful fixes; repeated reads stay separate records, and closed and replaced tasks stay included.

![The Reads view: recorded verdicts in total and by task, with the observations readers supplied](docs/images/dashboard-reads-en.png)

Readers can add bounded observations with `review --findings-file`; see [the details](references/work.md#readme-protocol-details).

<a id="decisions"></a>
### Decisions and their history

![The Decisions view: an owner answer and a relayed instruction linked to the task and the question, with the selected instruction's details](docs/images/dashboard-decisions-en.png)

*The selected box is an owner instruction relayed by the coordinator: who, when, the exact words, the channel and the recorded links.*

Follow an owner answer back to its question and task. [Briefs and recorded links](#decision-reference) explain how the record is built.

<details>
<summary><strong>Dashboard refresh, search and local access</strong></summary>

**Refresh and safety.** The page refreshes every two seconds, pauses while the tab is hidden, and refreshes immediately when you return. Search finds recorded tasks, runs, messages, outputs, decisions, questions and reads by word prefix, ignoring accents; its dropdown shows the newest first and offers a prompt to copy for your agent. Registered artifacts open in a dialog. It is **read-only except declared settings and selections of installed plugins**; registry actions use the CLI. It listens on `127.0.0.1`, checks Host and token, checks Origin for settings and selection writes, and loads no remote scripts or CDN. `--port` picks a port (by default a free one); `Ctrl-C` closes the dashboard server, not the agents; a disconnected page keeps its last view with a warning.

</details>

<a id="plugins"></a>
## Plugins

Plugins bring data from other tools into the dashboard. Open **Plugins** to see the installed integrations and their data for the current registry.

![An installed plugin's page: header with publisher and version, and the Overview, Settings and Memories tabs](docs/images/dashboard-plugins-en.png)

Settings, results for each service, selecting drafts and the Store's update rules: [the plugin page in detail](references/plugins.md#plugin-page).

<a id="plugin-store"></a>
### Plugins bundled in your release

Open **Plugins → Store** to see the running release's catalogue, its install commands and local installation status. It refreshes only when opened or when you choose **Refresh catalogue**; there is no install button. Homepage links open on a click in a new tab. Ask the coordinator to run the displayed command, which targets this installation of Squadra.

![The Store page's cards: the plugins bundled in the running release, MCP-based first, each with publisher, version, licence, price, review date and the install command for the coordinator](docs/images/dashboard-plugin-store-en.png)

`squadra plugin list` shows the release's catalogue and `squadra plugin install <name>` copies a bundled plugin; nothing is downloaded or run. With a `/plugin` installation, ask the coordinator to run them through `python3 <release root>/scripts/squadra.py`.

Submit plugins by PR or the maintainer's contact email for analysis; MCP plugins come first. Inclusion and its review date refer only to the accepted version. This is a release-local catalogue, not a remote marketplace or automatic execution service.

The [memoranda Store plugin](plugins/memoranda/README.md) collects declared lessons
and proposes them to memoranda.dev; it never approves them. Installation is free;
the connected service starts with a free trial, then is paid.

**Try browser checks:** the optional [Playwright MCP plugin](plugins/playwright/README.md) prepares checks for a task, saves your selection and lets an authorized agent use its connected browser tools and report the outcome. Installing the data plugin does not install or activate MCP.

**Bring app errors in (preview):** the optional [Sentry plugin](plugins/sentry/README.md) brings sanitised summaries of errors from your authorised Sentry connection into Squadra, so you can select issues for analysis and follow their tasks. Free for all users. Tested with a synthetic connection only; a live Sentry connection is not yet verified.

<a id="plugin-agent-instructions"></a>
<details>
<summary><strong>Plugin files, execution and permissions</strong></summary>

### Local data plugins

A **plugin** brings another tool's data into the dashboard: a folder `$HOME/.squadra/plugins/<name>/` with a `plugin.json` manifest, where a separate program, the plugin's *producer*, writes data panels. The **Plugins** menu group lists every installed manifest, or says «No plugins installed» and explains where plugins go; select one to see its data for the open registry.

Plugin folders must belong to you and must not be writable by group or others; the Store creates private ones.

**Who runs the request?** An installed plugin may ship `$HOME/.squadra/plugins/<name>/AGENTS.md` with instructions for agents. The coordinator window reads it at start and resume and runs only the commands it specifies, within existing permissions and only while `squadra plugin list` reports that plugin with `instructions: valid` and `files: verified`: the producer after a close, the consumer when the dashboard shows a pending request, then reports the outcome. This requires a regular file owned by the user, not group- or other-writable and not a symlink. Without a valid file, the request stays pending and the coordinator says so; you have no command to run. The dashboard never reads, writes or runs this file. This file never widens permissions and never authorizes installation, push, publication or decisions reserved for the user; for anything beyond running that plugin’s producer or consumer, stop and report.

Exact schemas, sizes, limits and refusal codes: [plugin contract](references/plugins.md), [about metadata](references/plugins.md#optional-about-metadata), [homepage and icon](references/plugins.md#homepage-and-local-icon).

</details>

<details>
<summary><strong>Build and publish a plugin</strong></summary>

### Build a plugin

**Build your own.** The contract is open: anyone in the community can publish a squadra plugin, free or paid. A plugin is data plus a separate program. The dashboard and CLI never run plugin code; agents run it only as its `AGENTS.md` says, under the [file's trust conditions and the user's existing permissions](references/plugins.md#agent-instructions). Start from the [plugin contract](references/plugins.md).

**Step by step:** the [plugin authoring guide](references/plugin-authoring.md) builds a working plugin, tests it with the dashboard and explains how to publish it, free or paid.

**Publish your own plugin:** follow the [authoring and distribution guide](references/plugin-authoring.md) for a working example, tests, permissions and version compatibility. These data plugins are separate from installing Squadra itself with `/plugin`; publishing a package does not automatically list, install or approve it.

</details>

<a id="reference"></a>
## Workflow and reference

The sections below keep the full working examples. Open the topic you need; the linked guides define the complete protocol.

| You want to… | Open |
|---|---|
| Set up windows or understand the rules | [Team rules and manual setup](#team-rules) |
| Follow a task from assignment to closure | [Task workflow](#workflow) |
| Trace an instruction or record a decision | [Briefs, messages and decisions](#decision-reference) |
| Save work or resume a session | [Checkpoints and recovery](#checkpoints) |
| Look up a command or its plain-language prompt | [All 69 commands](#commands) |

[Skill](SKILL.md) · [Setup](references/start.md) · [Work/proof/review](references/work.md) · [Native runners](references/runtime.md) · [Recovery/context handover](references/recovery.md) · [Challenges/benchmark](references/benchmark.md) · [Plugins](references/plugins.md) · [Plugin authoring](references/plugin-authoring.md)

The detailed protocol references are in English. This README and [the Italian edition](README.it.md) describe the same functions and the same boundaries.

<details>
<summary><strong>Terms used in the guides</strong></summary>

| Term | Meaning |
|---|---|
| ACK | The recipient's explicit confirmation; a queued message is not yet confirmed. |
| Candidate / review | A fixed version of the work / a check by someone who did not write it. |
| Checkpoint / WIP | A copy of the registry for recovery / unfinished code changes. A checkpoint alone does not copy the code. |
| Brief | A short plain-words description of the project or of a task, written by the coordinator; a task's brief gives it its name on the page. |
| Ping / stand-by | A presence call asking a window to confirm it still answers / the coordinator's record that a window gets no new assignments for now. Stand-by stops nothing that is running. |

More terms, such as log and exit, UTC, PID and cwd: [the page guide](references/recovery.md#dashboard-page).

</details>

<a id="rule-1"></a>
<a id="team-rules"></a>
<details>
<summary><strong>Team rules and manual registry setup</strong></summary>

### Rule 0: find the windows and introduce yourself

The squad starts from a Claude window: the first Claude window that applies the skill becomes the coordinator, finds every Codex, Claude or Cursor window of the project and introduces itself to each one. A Codex window called first does not coordinate, because from its sandbox it can neither find nor wake the Claude windows: it tells you so, gives you the sentence to type in a Claude window and waits as an executor. The Claude window then introduces itself to every window, the Codex one included. Without a Claude window you decide, after the Codex window has said what it cannot do. An existing coordinator in the same registry that answers a ping keeps the role; a pending or expired ping never transfers leadership or resources. With the introduction, at every resume and when a window joins or leaves, the coordinator tells you how to split the work between Claude and Codex windows (the Composition line of `squadra status` and of the dashboard): advice only, it assigns nothing. The full rule is in [the skill](SKILL.md); census limits and joining in detail are in [startup and presentation](references/start.md#install-and-join-details).

**Cursor windows work interactively only:** you open the Cursor agent (`cursor-agent`) yourself, and it uses the squadra CLI like any other window. Squadra never starts it, because Cursor runs team, user and enterprise hooks outside any sandbox and cannot switch them off.

### Manual registry setup

Create one durable registry, outside temporary folders:

```sh
export SQUADRA_ROOT="$HOME/.local/state/squadra/my-project"
squadra init --name "My project" --project /path/to/project --lang en
squadra agent --id coord --identity window-01 --session CLAUDE-SESSION-ID \
  --role coordinator --client claude --repo /path/to/project
squadra agent --id builder --identity window-02 --session CLAUDE-SESSION-ID \
  --role builder --client claude --repo /path/to/builder-checkout
squadra agent --id reader --identity window-03 --session CODEX-THREAD-ID \
  --role reviewer --client codex --repo /path/to/reader-checkout
squadra status
squadra dash --open
```

`--session` is the window's own session ID: the file name of its transcript under `~/.claude/projects/<project>/`, without
`.jsonl`, for Claude Code, the UUID at the end of its `~/.codex/sessions/…/rollout-…` file for Codex. Usage and Balance measure a
window only through it, and the Codex queue needs it.

### Rule 1: work in parallel

The coordinator gives independent work to every available window at once (Codex, Claude, interactive Cursor), and no window waits idle while some exists: one builder per tree, reads on frozen copies, and a release's final read by a Claude reader and a Codex reader at the same time. Codex writes and Claude reads, Claude writes and Codex reads: the read that counts comes from the other model, a same-model read only adds to it, and `task` refuses a reader of the task owner's model unless you record why with `--same-client-reason`. The coordinator builds only the integration and the release, and gives the lanes to the builders, so it keeps its attention for mail and seams. The coordinator reads its registry mail at every step, because a window may get work directly from the owner and report it only there.

### Rule 2: the progress table is always visible

Every update to the owner shows the table from `squadra board`: **In progress**, **To do** and **Done**, columns **Window | Work | State | Time (approx.)**, «Done X of Y» at the end, then “Your next step: …”. Times are measured; estimates are marked as estimates; no made-up percentages.

### Rules 3–10: method

Once a round's scope is fixed, a problem found during it becomes a new task only if it blocks a close; the rest waits in the round's deferral decision for the next kickoff. At resume, assignment, completed delivery and push, the window runs `squadra checklist`: a `fail` stops the step; every `unverifiable` limit stays explicit. [Guide and optional pre-push hook](references/skills/checklist.md).

Windows silent for two days are listed by `doctor --resume` as archivable or not, and parked with `standby` only on the owner's word. Tests already red on clean `main` live in `tests/known_reds.json`: the parallel runner separates them from new reds, `--accept-known` lets a task proof pass on known reds only, and a release proof stays strict. At every resume the coordinator first runs `squadra doctor --resume`: missing checkouts of open tasks block, release drift and silent windows are listed. Fundamental: the coordinator always checks that coordinated windows do not overlap (tree, branch, files, resources, commits) before assigning work. Read before you cite; record a decision before a pinned test changes; parallel lanes own their files; state the cost and a cap before spending. The default is one final block: shared contract first, merge green deliveries, record every delta and freeze a candidate for Claude/Codex non-author reads, then one fix round and one re-read block. Only grave findings block; carry-overs get tasks at the next milestone's kickoff. Every close says how the next task can go faster. The release keeps its cut-off two hours after scope is fixed, unless the owner sets another time; proofs bind the release head and stalled reads move to a free reader. Per-lane reads remain an option on the owner's word. Every rule in full: [the skill](SKILL.md).

</details>

<a id="workflow"></a>
<details>
<summary><strong>Task workflow: assignment, proof, independent review and closure</strong></summary>

### Assignment, proof, independent read, closure

**Automatic lanes.** Add repeated `task --paths GLOB` to the coordinator's integration
task (`--owner coord`): Squadra splits independent files when at least two builders are
available, assigns readers of the other model and records the plan and assignments.
Builders use their already registered, separate checkouts of the same project; Squadra
creates no checkout or window. Shared files go to the coordinator's contract lane,
which the other lanes depend on. Use `--lanes none` to keep one task, or preview an
existing parent with `squadra lanes --task ID --paths 'scripts/*.py'`; applying requires
`--apply --actor coord`. Busy windows and missing independent readers appear in the
plan's reasons. [Commands and boundaries](references/work.md#automatic-lanes).

**Choose the path.** The builder proposes a path and the coordinator records the choice using the five questions of [the IT/EN triage page](references/work.md#triage-in-una-pagina); the non-author reader checks it in the assigned block. No regex, path pattern or score chooses the path. Coordinated milestones use the [default final block](references/work.md#final-block); the commands below illustrate a standalone task or an owner-selected per-lane read.

- **Fix now with proof:** reversible, Q1 no and Q3 yes; a brief non-author check before closure.
- **One code read:** an ordinary bounded choice, with scope, bound proof and an independent review.
- **Full path:** Q1 yes or unknown, Q2 unresolved, material silent harm under Q5, or an existing mandate: full proof, a non-author read and required checks. A plan read can precede building on the owner's word or for a trust boundary; an already required plan stays required.

**The rules of the read:** only a grave finding blocks; in the final block unresolved non-grave findings go in one deferral decision, then become tasks at the next milestone's kickoff, each with owner, acceptance check and source finding. **Never hand commands to the owner.** All the rules: [details](references/work.md#readme-protocol-details).

**Contract, proof, review and close.** Keep evidence outside the delivered checkout: `scope.md` (behaviour, owned paths, dependencies, resources, checks, release boundaries), `argv.json` as an exact argument list, not a shell string (`["python3", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]`), and an optional `requirements.json` (`[{"id": "R1", "text": "Values add up correctly"}, {"id": "R2", "text": "An empty list adds up to zero"}]`).

```sh
squadra task --actor coord --id T1 --owner builder --reviewer reader \
  --title "Verify the total function" --repo /path/to/builder-checkout \
  --scope-file /evidence/scope.md --proof-file /evidence/argv.json \
  --requirements-file /evidence/requirements.json
squadra ack --actor builder --message assign-T1
# Optional or already required: a non-author plan read before construction.
squadra plan --actor coord --task T1 --file /evidence/plan.md
squadra review --actor reader --task T1 --stage plan \
  --verdict accepted --report /evidence/plan-read.md
squadra start --actor builder --task T1
# Implement the change, then freeze the source.
squadra prove --actor builder --task T1 --covers R1 --covers R2 \
  --timeout 120 -- python3 -B -m unittest discover -s tests -v
squadra deliver --actor builder --task T1
squadra inbox --agent reader
# Use the exact message ID from deliver; read the frozen candidate and write the report first.
squadra ack --actor reader --message "review-ID-RETURNED-BY-DELIVER"
squadra review --actor reader --task T1 --covers R1 --covers R2 \
  --verdict accepted --report /evidence/code-read.md
squadra check --actor coord --task T1
squadra close --actor coord --task T1
```

Options, budgets and what `prove`, `deliver`, `review` and `check` record: [details](references/work.md#readme-protocol-details).

**Completion does not grant publication authority.** The complete protocol is in [work, proof and review](references/work.md).

</details>

<a id="decision-reference"></a>
<details>
<summary><strong>Briefs, messages, outputs and owner decisions</strong></summary>

### Decision graph and briefs

**Briefs** are short plain-text descriptions written by the coordinator, read before any identifier.

```sh
squadra brief --actor coord --project --file /evidence/project.md
squadra brief --actor coord --task T1 --file /evidence/t1.md
```

```markdown
# Atlas
Atlas keeps customers' access keys in order. This phase puts the key service in production.

## Steps
- [x] Key service plan
- [ ] Key service in production

## Glossary
- JEV: job engine verification
```

**Recorded links.**

```sh
squadra decision --actor coord --id D-SCOPE --task T1 \
  --follows ask:Q1 --follows decision:D-EARLIER \
  --owner-words "Keep the old keys readable for a month" --channel relayed \
  --reason "Owner instruction relayed by the coordinator"
```

Each box in the graph is a recorded fact; solid lines are recorded links, dashed lines only mean «later, in the same task». The rules for briefs, decision links, replacing a task and reading the graph are in [the details](references/work.md#readme-protocol-details).

### Mail, outputs and what to remember

```sh
squadra send --actor coord --to builder --id M1 \
  --task T1 --body-file /evidence/message.md
squadra inbox --agent builder
squadra ack --actor builder --message M1
squadra output --actor coord --task T1 --file /evidence/update.md \
  --next "Independent read of the frozen candidate" --artifact /evidence/result.json
```

Save **one substantive output per completed step**; its declared next step is not evidence that anything happened. A progress notice that needs no reply goes with `send --info`: it stays visible without waiting for an ACK. Replies, expected recipients and transports: [details](references/work.md#readme-protocol-details).

| Window / role | Task / candidate | Result / evidence | Skills | Trace / next step |
|---|---|---|---|---|
| builder / executor | T1 / exact SHA | Native exit + log | Skill hash | Saved receipt + next action |

#### Worth remembering at close (optional)

At close, record what is worth remembering (a decision and who took it, a constraint, a trap already paid for) in `da-ricordare.json`, attached to the closing output, each with its evidence and how sure you are. **Never** put secrets, personal data or private paths in it: registered artifacts are immutable, so an accidental secret cannot be removed. If a memory service is in use, declare at close and do not propose the same item through another channel; nothing is proposed or approved by itself. See [the schema and examples](references/work.md#da-ricordare-at-close).

### Owner questions and decisions

`ask` records a question before it is shown, with at least two options of distinct `id`, `label` and `say` (the sentence to say); `buys`, `costs` and `example` are optional.

```json
[
  {"id": "A", "label": "Keep this scope", "say": "Continue with the reviewed scope"},
  {"id": "B", "label": "Plan first", "say": "Plan the optional integration first"}
]
```

```sh
squadra ask --actor coord --id Q1 --task T1 --waiting builder \
  --question "Which scope should we build?" \
  --options-file /evidence/choices.json --recommended A
# Only after the actual owner's answer:
squadra decision --actor coord --reason "Owner chose scope A" \
  --answers Q1 --choice A --channel typed-here \
  --owner-words "Continue with the reviewed scope"
```

Relayed words, withdrawals and what never counts as a decision: [details](references/work.md#readme-protocol-details).

</details>

<details>
<summary><strong>Waits, resources and presence</strong></summary>

### Waits, resources and presence

`squadra status --desktop` reads the roster and task-related message acknowledgements at one revision. It returns JSON with `schema` 1, `status` and `confirmations`. Message bodies stay in the registry.

Waits are computed when a view is read; defaults in seconds: **ACK 900**, **delivered 3600**, **reviewed 1800**, **heartbeat 1800**, **alive 300**. A warning never retries, reassigns or releases anything. Commands print the waits grouped, at most five; `squadra status --all` prints every one. Reserve gates, ports and databases before use. **Stand-by stops nothing:** it does not cancel processes, release resources, transfer roles or reassign work.

Thresholds, presence calls and why every window should run the same version: [details](references/work.md#readme-protocol-details).

</details>

<a id="checkpoints"></a>
<details>
<summary><strong>Checkpoints, recovery and clean contexts</strong></summary>

### Checkpoints, recovery and clean contexts

**Agents checkpoint without waiting for you to ask.** This is the skill's required agent workflow, not a background service or an invisible token meter.

| Trigger | Required action |
|---|---|
| Completed increment or accepted review | New durable registry checkpoint and recorded receipt. |
| Before publication or a session change | Checkpoint and precise handover record. |
| WIP at risk, owner stop, or context pressure | Complete `save`, then an actual `restore-check`. |

```sh
squadra storage purge --dry-run
squadra checkpoint --actor WINDOW --compact --to /durable/checkpoint-001
squadra save --actor coord --to /durable/recovery-001
squadra restore-check --actor coord --from /durable/recovery-001 --to /durable/restore-test-001
squadra pause --actor coord --reason "Owner requested stop"
squadra doctor
squadra resume --actor coord --reason "Owner explicitly resumed"
```

`checkpoint` copies **only the registry**; `save`, coordinator only, adds every registered Git repository and its unfinished work; `restore-check` proves a package by actually restoring it into a new folder. When context fills up, the agent saves a handover **before continuing**. [Details](references/recovery.md#checkpoint-details).

Automatic checkpoints use `--compact`: recoverable views are omitted and rebuilt
after verification when the copy is opened with `--root`. Identical bytes of the
newest recorded checkpoint on the same device are reused automatically (COW clone,
or a hardlink of read-only files); `--reuse PREVIOUS` names it explicitly, and
`storage compact --dry-run` previews the same sharing for data already on disk. Defaults retain three checkpoints, three
saves, the last successfully restored save, 24 hours and `storage keep` paths.
Only explicit coordinator `storage purge --apply --actor COORD --reason TEXT`
deletes previewed targets; unknown folders stay. Without `--actor`, the legacy
checkpoint succeeds but is unregistered; `storage adopt --scan DIR` previews older
checkpoints of this registry and `--apply` brings them under retention. Never `cp -R` the live registry.

**Limits of recovery:** the secret filters are partial, **not** a full scan of history and artifacts; a copy on the same disk does not survive a disk failure; `--declared-offsite` is a declaration, not verified remote storage. The complete contract is in [recovery and context handover](references/recovery.md).

</details>

<details>
<summary><strong>Native runners, self-test and defect checks</strong></summary>

### Optional native client runners

`run` starts a new non-interactive Codex or Claude turn and never attaches to an open window; exit 0 alone is not a valid result. **Cursor is refused:** Squadra does not launch `cursor-agent`. See [the summary](references/runtime.md#readme-runner-summary) and [runtime contracts](references/runtime.md) before invoking runners automatically.

### Self-test, defect challenges and comparison harness

For a task declared with `task --defect-fix`, closure requires proof that the regression fails without the change: the same test bytes fail by assertion on the registered base and pass on the exact candidate. A coordinator may declare an exception with a reason; the independent reader checks it, and it never appears as a passed challenge. See the [complete example and limits](references/work.md#defect-fixes-show-that-the-regression-detects-the-original).

```sh
squadra selftest --output /durable/selftest-001
```

`selftest` tests the toolkit with no model calls, not your product or a model; the offline comparison uses fake clients and never claims a winner. See [the summary](references/benchmark.md#readme-selftest-summary) and [challenge and benchmark contracts](references/benchmark.md).

</details>

<details>
<summary><strong>Registry files, integrity checks and the light route</strong></summary>

### Durable state and integrity

| File | Purpose |
|---|---|
| `registry.sqlite3` | Authoritative state; transactional events, WAL, synchronous FULL. |
| `artifacts/` | Content-addressed evidence and source-file manifests; manifests preserve the original source fingerprint. |
| `events.jsonl` | Event projection extended with committed events; may lag after an interrupted update. |
| `state.json` | Complete structured export, refreshed in the live registry by `export`; `checkpoint` and `save` write it into their copy. |
| `stato.md`, `squadra-posta.md` | Readable status and mailbox projections; use the CLI for current work and inbox. |
| `posta/exchange-YYYY-MM-DD.md` | Shared daily UTC projection; ordinary writes update affected days. |

Read-only commands do not write the registry or its projections. Use `squadra export` when you need complete file exports, including mail/history. Before relying on a projection as complete, compare its recorded sequence/head with the current Store view; a committed event can be newer than its exported files. The cache keeps calculated state and indexes; its anchor is the last event already incorporated into that state.

| Operation | What is verified |
|---|---|
| Other ordinary commands, including `check` and an ordinary task's `close`; dashboard refresh after startup | The anchor event and its hash, all newer events and links, and authenticated proofs for each cache value or index read. |
| Quick resume check (`doctor --quick`) | Anchor, suffix and demanded cache values; explicitly limited, without a full historical/artifact audit or replay-root comparison. |
| Explicit `usage`/`balance` calculations, a lesson's source check, and the lesson hint after a failed proof | The complete event hash chain and the requested historical evidence. These reads do not perform a full artifact audit. |
| `doctor`, `export`, `checkpoint`, `save`, `restore-check`, and a release-gate task's `close` | The complete chain, referenced artifacts/manifests, and full replay to compare or rebuild the derived cache. |
| Dashboard startup | The ordinary verified path serves data while a full chain/artifact/replay audit runs in the background. A visible status marks the pending audit; failure stops data responses and removes the displayed data. |

The other ordinary reads above do not reverify earlier events, untouched cache leaves, or the cached root against a complete replay of the reducer. A missing or foreign cache requires verified reconstruction. A full audit that finds cache/journal disagreement reports a mismatch: read-only `doctor` refuses, and the dashboard fails closed. Use explicit `doctor --repair` in a writable workspace to rebuild the derived cache; saved packages and checkpoints refuse repair. A failed verification never becomes a cached success. Derived indexes can increase disk use; the new event format does not promise a smaller database. Upgrade every window together before the first new-format write. Events written by this version include a format marker in their hash: Squadra 3.10.0 stops with an integrity error at that marker, including on status/check/close. That refusal is intentional, not lost data; use the upgraded CLI. Older events stay unchanged. Always write through the CLI, never into generated files. Integrity does not prove that claims are true or authenticate identities cryptographically. [Details](references/recovery.md#registry-verification).

#### Small changes: the light route

The coordinator may declare `task --route light` for a bounded, reversible change: at most **80 added plus deleted lines in four files**, and 16 KiB of changed lines (policy **light-v1 / P2**), counted from the original clean Git base. Scripts, plugin bundles, the dashboard page, instruction files and normative contracts stay protected, and a security impact or a required whole gate still takes the full route. The light route skips the plan read and uses the agreed targeted proof; a non-author read, the bindings and the budgets remain. Only the coordinator can promote a task to the full route, and promotion never resets a budget. See [the light route](references/work.md#light-route) and [the details](references/work.md#readme-protocol-details).

</details>

Frozen candidates and quarantines are read-only. Before deleting an owned retired
registry, checkpoint or quarantine, run `chmod -R u+w /path/to/retired-tree`, then
remove that tree. Prefer recorded `candidate retire` for a closed source cache;
manual deletion of an active cache degrades candidate integrity. See
[recovery cleanup](references/recovery.md#removing-read-only-copies).

<a id="commands"></a>
### Replacing a window

- **A tired window that still works:** `squadra handover prepare --from SEAT --to NEW`, then «resume seat NEW» in a new window. Tasks, reads, mail and role pass in one event, the coordinator included ([seat handover](references/handover.md)).
- **A window that is already gone:** `squadra replace` (preview with `--dry-run`) keeps history, authors and budgets; `wait --until … --cause 429|outage` records a service limit ([replacement](references/replacement.md)).
- **Before an assignment** the recipient runs `access probe` in its ordinary sandbox; `access status` shows registry and clone as verified, denied or not verified ([entry check](references/start.md#permission-check-at-entry)).
- **A window that comes back** uses `squadra context --task TASK --for WINDOW --since SEQ:HASH`: it shows what changed and keeps constraints, pending ACKs and budgets ([re-entry](references/context.md#re-entry-for-one-window-and-one-revision)).
- **Mail per identity:** `inbox --agent NAME` covers every role of the same identity; an assigned reader may declare `ready` before delivery, which never replaces the ACK of the real handoff ([reader readiness](references/work.md#reader-readiness)).

## Squadra commands

You do not have to type these commands: **asking your window in plain words is the recommended way**, as in the *Or just ask* column and the [example prompts](#prompts), and the window runs the command for you. The commands are what the windows run, and what you can type yourself to check.

Every command, grouped by purpose: **69 subcommands**, plus `--version`. Use `squadra <command> --help` for the flags; registry commands accept `--root` or `SQUADRA_ROOT`. «Coordinator only» marks what only the coordinator can record: `task`, `route`, `supersede`, `reassign`, `replace`, `brief`, `close`, `ask`, `decision` (including `--extend-budget`), `lanes --apply`, `settings`, `pause`, `resume`, `save`, `standby`, `ping --all`, `ping --sweep`, and the receipt that `restore-check` writes into the live registry. Without installing, the same commands run as `python3 -B scripts/squadra.py <command>`.

<details>
<summary><strong>All 69 commands and their prompts, grouped by purpose</strong></summary>

### Start and team

| Command | What it does | Or just ask |
|---|---|---|
| `--version` | Print the installed version. | “Which version of Squadra is installed?” |
| `init` | Create the registry for a project, with its name, language and review budgets. | “Use the squadra skill and create the registry for this project in ~/.local/state/squadra/atlas.” |
| `project` | Coordinator only: repair the recorded project directory with `--set PATH`. | “Update the project directory in the registry.” |
| `agent` | Register a window: identity, role, client, checkout, and the skills it actually read. | “Register this window in the squad, with the skills you actually read.” |
| `join` | Register this seat, ping an existing coordinator, send the introduction and record both transports; recipient ACKs remain pending. Takes the `agent` options plus `--coordinator`, `--body-file` and `--via`. | “Join the existing squad and introduce this window to its coordinator.” |
| `census` | Find the project's Codex, Claude and Cursor windows without writing anything; `--project` is required before `init`. Run it from a Claude window: inside a Codex sandbox it cannot see the other windows, and says so. | “Find the Codex, Claude and Cursor windows working on this project, without writing anything.” |
| `ping` | Send a presence call to one window (`--to`) or, coordinator only, to all (`--all`); `--sweep` (coordinator only) records stand-by for an unanswered call that a transport delivered, and the return after a fresh ACK. | To the coordinator: “Check which windows are still there: send a presence call to all of them.” |
| `replace` | Coordinator only: atomically replace windows, carry tasks and useful mail; preview with `--dry-run`. | “Hand the exhausted window over to its replacement.” |
| `handover` | Prepare an owner-authorized session change, inspect its note and conditions, then let the new window accept it atomically; includes the coordinator. | “Prepare this seat's handover to a fresh window.” |
| `access` | Probe recipient write access, or read the latest observation, before assignment. | “Check this window’s registry and clone permissions.” |
| `ready` | Declare that the assigned reader is ready before delivery; `--revoke` withdraws readiness. The delivery still needs its own ACK. | “Record that I am ready to read this task when it is delivered.” |
| `wait` | Record a service wait with `--until` and `--cause 429|outage`; no sleep or automatic retry. | “Record the service outage until 19:30.” |
| `standby` | Coordinator only: put a window in stand-by, or bring it back with `--resume`; its work, runs and reservations stay its own. | To the coordinator: “Put the reviewer window in stand-by until I say otherwise.” |
| `settings` | Coordinator only: set the wait thresholds in seconds: `ack`, `delivered`, `reviewed`, `heartbeat`, `alive`. | To the coordinator: “Show a missing ACK as a wait after 10 minutes instead of 15.” |

### Tasks and plans

| Command | What it does | Or just ask |
|---|---|---|
| `task` | Coordinator only: assign a task: owner, reviewer, checkout, scope, proof, requirements, dependencies; `--supersedes` replaces an open task. | To the coordinator: “Assign ‘Key rotation service’ to the builder window, with the reviewer window as independent reader and the whole test suite as proof.” |
| `assign` | Run `task`, its `brief`, assignment `transport` and `checklist --moment assign` in one command. Takes the `task` options plus `--brief-file` and `--via`; a failed step reports the steps already recorded. | “Assign and brief this task, forward the assignment and check it.” |
| `lanes` | Preview automatic lane assignments from repeated `--paths`; `--apply --actor COORD` applies them to the coordinator's existing parent. `task --paths` applies automatically; `task --lanes none` opts out. Silent windows are skipped, the parent's reader never builds a lane, and each lane gets its own brief. | “Split these independent changes across the available builders and show the plan.” |
| `route` | Coordinator only: promote with `--full`, keeping the base/history/budgets; new proof and read. | To the coordinator: “T3 is no longer a small change: move it to the full route.” |
| `supersede` | Coordinator only: record afterwards that an existing, later task replaces an open one, with the same effect as `--supersedes`. | To the coordinator: “T7 replaces T5: record it, keeping the history of T5.” |
| `reassign` | Coordinator only: change the reader on the same delivery, preserving proofs and budgets; needs a new ACK. `--same-client-reason` records a same-client transfer; switching clients clears the old reason. | “Give this same delivery to another free reader.” |
| `brief` | Coordinator only: describe the project (`brief --project`) or a task (`brief --task ID`) in plain words, from a UTF-8 file of at most 8192 bytes. | To the coordinator: “Write a plain-words brief of T1: why it exists, for whom, and when it is finished.” |
| `plan` | Record a plan before building, to be read by a non-author. | “Write your plan for T1 and have a non-author read it before you build.” |
| `start` | Mark a confirmed task as being built. | “Confirm your assignment and start building it.” |
| `candidate` | Inspect frozen copies (`status`); coordinator records recovery (`repair`), closed-copy retention (`retire`) or MiB quotas (`limits`). | “Show storage, recover the exact delivery, or retire a closed copy.” |
| `resource` | Reserve or release a shared gate, port or database (`acquire`, `release`, read-only `status` with holder and queue). | “Reserve the test database before you run the gate, and release it when you are done.” |

### Messages

| Command | What it does | Or just ask |
|---|---|---|
| `send` | Write a message to a window, optionally about a task or in reply to another; `--info` marks a notice that needs no ACK (not with `--to-new`). | “Tell the builder that the old keys must stay readable for a month.” |
| `inbox` | Read the messages still waiting for your ACK plus the latest 10 (`--all` for every message, `--message ID` for one in full); `--follow [--since SEQ]` watches repeated `--agent` names read-only and resumes without replaying older mail; `--until-first` exits after the first mail, for a background command that wakes its window. | “Read your messages; keep watching mail for all this window's names, act on arrivals and re-arm using the saved cursor when the watch expires.” |
| `ack` | Confirm a message you actually received; only the recipient can do it. | “Confirm the messages you have actually read.” |
| `transport` | Deliver a message by hand or through the Codex queue (for a seat registered with `--session`), and record the outcome. | “The reviewer has not seen my message: prepare the manual handoff and record that it still has to be forwarded.” |

### Proof, review and closure

| Command | What it does | Or just ask |
|---|---|---|
| `prove` | Run the agreed proof in the builder's checkout on the exact fingerprinted files, before they are frozen, and keep its native result. Without arguments it runs the agreed proof; the local-bind check applies only to the full suite (`tools/parallel_tests.py`), other proofs run with a warning. | “Run the agreed proof on your exact change.” |
| `probe` | Record an independent test, including a negative control that must fail; a reader's probe of a frozen delivery runs on a private copy of the frozen candidate. | To the reviewer: “Run your own test on the candidate, with a negative control that must fail, and record it.” |
| `deliver` | Hand over an immutable packet of the proven candidate to its reviewer. | “Deliver the proven candidate to its reviewer.” |
| `advance` | Reconcile a handoff that was already delivered, without building or approving. | “T1 was already delivered: reconcile the handoff, without building or approving anything.” |
| `review` | Record a non-author verdict on a plan or on the code: accepted, changes required or blocked. | To the reviewer: “Read the frozen candidate of T1 and record your verdict.” |
| `finding` | Record fixed, rejected or deferred for an identified review finding, with a reference and reason. | “Record why N1 was rejected and where N2 was fixed.” |
| `migliora` | Inspect friction; apply and check a project rule and create its local commit. | “Remove repeated steps demonstrated by the evidence.” |
| `check` | Check that proof, review and candidate still match. | “Check that the proof, the review and the candidate of T1 still match.” |
| `close` | Coordinator only: record the end of a checked task. | To the coordinator: “Close T1 if its check passes, then show me the progress table.” |
| `faster` | Coordinator only: record a measured phase (`ack`, `build`, `read` or `fix`) and remedy with `--task`, `--phase`, `--remedy`. After three later assignments close, two recurrences warn of ineffectiveness. | “Use the measured closing advice to improve the next assignments.” |
| `challenge` | Prove a declared fix fails without the change, or run a standalone three-input oracle. | “Show that the fix in T2 matters: its test must fail without the change.” |
| `lesson` | Record what a red taught (errata), mark a lesson ineffective or retire it, or list lessons; brief and start show the matching ones. | “Record what this failed test taught us, so the next briefs show it.” |

### Owner and outputs

| Command | What it does | Or just ask |
|---|---|---|
| `ask` | Coordinator only: record a question for the owner, with options and a recommendation, before showing it. | To the coordinator: “Before you ask me, record the question with its options and your recommendation.” |
| `decision` | Coordinator only: record an answer, a withdrawal, an owner instruction (`--owner-words`, `--channel`) or a reason, linked with `--task` and `--follows`. `--extend-budget TASK --stage plan|code --by N` (N from 1 to 5, with the owner's words) raises that task's review budget, kept by its successors after `supersede` or `replace`. | To the coordinator: “Record my decision on T1, as typed here: ‘Keep the old keys readable for a month.’” |
| `output` | Save one substantive update: text, evidence and the next step. | “Save this update with its evidence and the next step before you show it to me.” |
| `board` | Show progress by window with measured approximate elapsed time, in Italian or English with `--lang`; the coordinator adds labelled estimates of remaining or total task time. | “Show me the progress by window, with the time spent.” |
| `forecast` | Compare an open task with similar completed work: observed elapsed times and a route suggestion; read-only, no figures below three complete samples. | “How long did work like T5 take before, and does the light route suit it?” |
| `balance` | Suggest windows and models by load, quota and similar work, with the numbers behind each suggestion; read-only, assigns nothing, Claude quota only as a labelled estimate. | “Which window or model should take the next task?” |
| `models` | Inspect or enable/disable automatic economy/quality model and effort profiles for this window; show the reason for the choice. [Details](references/models.md). | “Use an economical model for small work and the quality profile for complex work.” |
| `usage` | Read local token usage by window, model and task, with coverage and optional user-priced estimates; [details](references/usage.md). | “How many tokens has each window and model used?” |
| `context` | Prepare a bounded read-only task resume packet for native compaction or a fresh session; [details](references/context.md). | “Give me the essential recorded state for T5 without the conversation history.” |

### Continuity

| Command | What it does | Or just ask |
|---|---|---|
| `pause` | Coordinator only: stop new work, reviews and runs, keeping consultation and recovery. | To the coordinator: “Pause the squad: no new work until I say so.” |
| `resume` | Coordinator only: resume after the owner's explicit word and a reconciliation. | To the coordinator: “Resume the squad: reconcile first, then tell me the next step.” |
| `pickup` | Read `doctor --resume`, the process census, the board and this seat’s pending mail with `--actor`; writes no registry event and confirms no messages. | “Show the checks and pending work for this window.” |
| `checkpoint` | Copy the registry, its artifacts and projections to a new folder; `--actor` records it for retention, `--compact` omits regenerable views, identical bytes of the newest recorded checkpoint are reused. | “Take a compact checkpoint of the registry in a new folder.” |
| `storage` | `status`, `purge` (`--dry-run` by default; `--apply` coordinator only, with a reason), `keep`, `compact` and `adopt` (checkpoints and saves made before 3.13; `compact` also seals legacy writable candidates) of registered recovery points, candidates and archived runs; unknown folders and other registries' points are never removed. | “Use squadra to compact the storage of the registry at /path/to/registry.” |
| `save` | Coordinator only: package the registry with every registered Git repository and its unfinished work; `--repo ROOT --allow-name REL --reason TEXT` records a one-save name exception. | To the coordinator: “Save the registry and the code of every repository, unfinished work included.” |
| `restore-check` | Prove a package by actually restoring it into a new folder; recording the receipt in the live registry is coordinator only. | “Prove the save works by restoring it into a new folder.” |

### Native runners

| Command | What it does | Or just ask |
|---|---|---|
| `run` | Start a non-interactive turn of the registered Codex or Claude client, to read or to build. | “Start a non-interactive Codex turn to read the candidate of T1.” |
| `cancel` | Ask for an owned run to stop; with `--abandon`, `--reason` and `--evidence`, the window that started a run declares it orphaned, with no process and no results; with `--reconcile`, it ends an orphaned run that left a receipt or output, from the receipt or as interrupted with its logs. | “Stop the run you started for T1.” |

### Status and history

| Command | What it does | Or just ask |
|---|---|---|
| `status` | Show tasks, what needs the owner, the grouped waits and the progress tables; `--all` prints every wait and the full detailed table. Accepted tasks idle for 30 minutes are flagged; a parent with open lanes is not. | “Where are we? Show me the progress table and what needs my decision.” |
| `checklist` | Read-only checks for resume, assignment, completed delivery and push; lists unverifiable limits. | “Check the checklist before the next step.” |
| `doctor` | Check the hash chain and the artifacts; report pending ACKs and uncertain runs; with `--resume` also accepted tasks idle for 30 minutes (a parent with open lanes excluded). | “Check that the registry is intact and tell me which ACKs are pending.” |
| `export` | Regenerate complete structured, readable and mail/history exports from the registry. | “Export the registry in readable form, mail history included.” |
| `legacy` | Import old records as historical, unverified copies. | “Import our old records as historical, unverified copies.” |
| `plugin` | List bundled plugins or install one from this release; no download or execution. | To the coordinator: “Which plugins come with this release? Install the Playwright one.” |
| `dash` | Open the local dashboard, read-only except declared settings and selections of installed plugins. | “Open the squadra dashboard for this registry in my browser.” |

### Toolkit checks

| Command | What it does | Or just ask |
|---|---|---|
| `selftest` | Run the synthetic checks of the toolkit (Node.js required), with no model calls. | “Run the Squadra self-test and tell me the result.” |
| `bench-example` | Write the offline comparison example with fake clients. | “Write the offline comparison example, with fake clients.” |
| `bench-run` | Run a preregistered comparison. | “Run the comparison we registered in advance.” |
| `bench-score` | Score a comparison run against its separate oracle. | “Score the comparison run against its separate oracle.” |

</details>

## Operating boundaries

**What Squadra cannot do.**
- **Trusted windows only:** Squadra coordinates trusted local windows.
- **Not guaranteed:** that a window wakes up, a view of every token window, control of unregistered clients, or authenticated identities against an attacker who shares your account.
- **Judgment stays yours:** native bindings do not replace judgment about assertions, correctness or the authority to publish.
- **Not a backup:** local recovery is not an offsite copy.
- **Not acceptance:** synthetic checks are not acceptance for production or for model quality.
- **No dashboard button** publishes anything or runs commands.

<a id="security-scan"></a>
<details>
<summary><strong>What the security scan covers</strong></summary>

Static, behavioral and dependency checks, excluding `tests/`. Passing means no HIGH or CRITICAL findings; lower-severity findings remain in the report. Click the badge for results.

</details>

<a id="news"></a>
## What's new

**3.16.1 — three safety fixes: update every window**

- **Cleanup, export and daily mail stay inside the registry.** `storage purge` only removes folders in their own place: anything else is listed as ignored, with the reason, and is neither opened nor removed. The daily mail is written only in its own folder. `export` checks everything before it writes, so a refusal leaves the previous export whole.
- **Reading a project starts none of its programs.** When Squadra reads a project with Git, the programs named in that project's settings stay off, in the projects inside it too. Git hooks written in the settings stay off as well, yours included, as the ones in a folder already did. Your other Git settings keep working. In a partial clone Squadra no longer downloads missing files while it reads: you see Git's error instead.
- **A read by Claude stays in the delivered copy.** The reading tools work there and in the folders you added to your Claude settings; a request reaches Claude as text only. Your sign-in keeps working.
- **A save gives unfinished work back with more Git preferences.** Before, `restore-check` stopped if you had colours always on, `diff.context=0` or a whitespace check in `apply.whitespace`. Make a new save if an earlier one was made with colours always on or `diff.context=0`.
- **Update every window, then reinstall the Store plugins.** Only an updated window is protected. The journal format is unchanged and 3.16.0 windows still read the registry.

**Watch the two-minute film of what's new in 3.10.2 — turn the sound on in the player:**

https://github.com/user-attachments/assets/6ea747a5-a993-4aa7-a58d-1b2b7f908720

<details>
<summary><strong>Earlier versions</strong></summary>

**3.16.0 — reads that look beyond the code, findings that are settled, lessons that travel**

Code written by agents can pass every test and still be wrong. In 3.16.0 the reader checks magnitudes, history and the actual request; every finding gets an outcome; a requirement's tests must fail without the change; lessons stop repeating themselves and can live with the code; and «faster next time» becomes a measurement.

- **The contesto lens.** Every code read applies contesto next to rasoio: one line per changed constant or unit (old → new, plausible?), recent history, reverts and callers of the touched files, what the diff adds or leaves out against the task, and a signature naming what was verified and what was not. `review --lens rasoio --lens contesto --constants-checked N --constants-suspect M`. Adapted from laulauraluo's MIT-licensed ai-code-review-triage.
- **Every finding gets an outcome.** Findings can carry an id; `squadra finding` records fixed, rejected or deferred with a reference and a reason. `check` lists findings still without an outcome as unverifiable, never as a failure, and a re-read sees the rejected ones with their reason and the open count of each round, so a settled finding is not reopened without new facts.
- **Requirements red first.** With `task --red-first` each requirement names its tests, or a visible exception; `challenge --requirements` runs them on the base and on the exact candidate: they must fail by assertion before and pass after. A test already green on the base proves nothing and is refused; `close` refuses without the challenge or once the candidate has changed.
- **Lessons without twins, lessons that travel.** Recording a lesson names the active lessons its trigger already meets; a twin is only a warning: it is still recorded, and `--despite` with a reason records that it was kept on purpose. A lesson recalled in two tasks and never ineffective can be promoted with `lesson --promote` into the repository's `lessons/promoted.json`, its provenance tied to the registry's identity, and `brief` and `start` show it to the squads that come next. Links and paths leaving the repository are refused.
- **«Faster next time», measured.** `close` names the longest phase (waiting for the ACK, building, waiting for the read, fixes) in minutes; `squadra faster` records the coordinator's remedy and, over the first three closes among tasks assigned after the remedy, warns when the same phase was still the longest in two of them.
- **Model and effort for each window.** Opt in at the first question or from the CLI: economy for bounded small work, quality for complex or uncertain work, with the reason shown in the CLI. The dashboard reports the observed settings. [How it works](references/models.md).
- **How it was checked.** Three lanes built in parallel by two Codex windows and one Claude window, each read by the other model. The reads reproduced two grave defects before release, a link that let a promotion write outside the repository and a registry name that could overwrite another registry's lesson; both were fixed with tests red before and green after, and re-read. More than 2590 tests in the full suite. The ideas behind the lens and the five improvements come from public MIT-licensed skills (laulauraluo, off-grid-ai) and were rewritten as Squadra's own.
- **Upgrade every window together.** Three new event kinds (`finding.outcome`, `lesson.promote`, `faster`) and findings with an id: 3.15 windows refuse them instead of ignoring them. The journal format is unchanged and old events stay readable.


**3.15.1 (includes 3.15.0) — a tired window is replaced without losing anything, and the squad is simpler to run**

A window that runs for hours grows costly and less reliable. It can now be replaced in two commands, the coordinator included, without losing tasks, mail or decisions. Meanwhile Squadra runs with fewer commands, less output and shorter instructions, with no feature removed.

- **Seat handover in two commands.** `squadra handover prepare --from SEAT --to NEW` records the owner's words, the start conditions (`task:ID` closed, `after:TIME`, `confirm:"…"`) and the «state outside the registry»: servers, open sessions, releases in progress, promises to the owner. Without that section the command stops, and it refuses recognisable passwords and tokens, inside Markdown lists and tables too. The new window only needs «resume seat NEW»: `handover accept` inherits tasks, reads, useful mail and the role in a single event, parks the old seat and introduces the new one to every window. `context --seat` writes the resume note for the whole seat.
- **The right moment.** `checklist --moment handover --actor SEAT` answers «not now» while a run is live, a resource is held, a read or a release is half done, changes are uncommitted or conditions are not yet true, and lists what to wait for. A handover decided «but not now» stays visible in `status`, the board and the dashboard until it is done; when everything is ready it reads «Ready now: open a new window and type «resume seat …»».
- **Tired window.** The dashboard, `doctor --resume` and `status` show for every seat how long its session has been running and how much context it holds, read from the Claude and Codex transcripts, and advise «consider restarting» past `tired_hours` (8) or `tired_context_fraction` (0.6). No invented percentages: for Claude the fraction appears only when the model's `context_window` is declared. Advice only, nothing changes by itself.
- **Mail no longer waits unseen.** Whoever follows the mail (`inbox --follow`) leaves a heartbeat and its end, even when interrupted. Every window shows «listening», «stopped X min ago» or «never armed»; every message awaiting an ACK shows how long ago it was delivered and whether its recipient is listening. The coordinator finds «Waiting for you» with the verdicts to close, the handoffs to forward and the messages to acknowledge, each with the command to run.
- **Simpler, with nothing lost.** SKILL.md goes from 55 KB to 20.5 KB (−63%): every rule in one line with a pointer to its home and `references/regole.md` as the inventory; a test compares every clause of every 3.14.0 rule with its home. `squadra assign` does task, brief, delivery and checklist in one command; `squadra join` joins the squad; `squadra pickup` summarises where you left off; a parity test guarantees the same events as the long sequence. Every write answers with one line (61–136 bytes measured on decision, send, transport, ack and ping, at most 200 for every write, instead of the ~3.6 KB board) and `--verbose` shows everything. `decision --round-scope` replaces the text prefix, `squadra project --set PATH` repairs a moved project, `ask --evidence decision:ID` accepts a reference.
- **Fixes.** A lane's builder never reads its parent: the rule now holds through `reassign`, `replace`, pools, seat handovers, the whole chain of successors and at task creation. `doctor --resume` no longer reports as idle a successor that records its inherited plan, nor any task with «.L» in its name.
- **How it was checked.** Every part was read by a different model from the one that wrote it (Codex reads Claude, Claude reads Codex); the final reads found three grave defects, fixed and re-read before release. Every fix has a test that is red before and green after; the full suite has more than 2490 tests.
- **Upgrade every window together.** Seat handovers write journal format 5: 3.14 windows refuse it instead of ignoring it.
- **In 3.15.1.** `access probe` answers with the short line too; the tiredness notice cache is written only when needed; a test no longer trips on Git's automatic maintenance; a probe confirms that declaring yourself ready to read opens no gap in independence; documentation qualified.


**3.14.0 — automatic lanes, per-task budgets and a sharper resume**

- **Automatic lanes.** `task --paths GLOB` (repeatable) analyses the files to change — Git co-changes weigh more than imports, byte-identical copies stay together, shared hubs go to a coordinator contract lane L0 — and, when there are two or more independent groups and free builders, creates the lanes itself: disjoint owned files, a builder per lane chosen by balance in its own checkout of the project, a reader of the other model, dependencies on L0, a brief per lane, one recorded decision and the assignments, all or nothing. Windows silent for two days, in stand-by or reading the parent are never chosen. `lanes --task ID --paths …` previews, `--apply` is coordinator only, `--lanes none` keeps one task. Measured on the real repository: the two lanes of the 3.13 storage round are found again in under a second.
- **Per-task review budget.** `decision --extend-budget TASK --stage plan|code --by N` with the owner's words adds rounds to one task only; spent rounds are never reset and the extension follows supersede and replace. Upgrade every window to 3.14 before using it: older windows refuse the extended reads.
- **Resume sees stalled work.** `status` and `doctor --resume` list tasks accepted 30 minutes ago with no recorded work (a parent with open lanes is not stalled).
- **Proofs and resources.** `prove` without argv runs the agreed proof; the full suite is refused at once, with a clear message, where localhost cannot be bound (sandboxed clients). Reservations name their task: another task of the same identity waits in the normal queue.
- **Storage.** `storage adopt` also adopts old save packages; `storage compact` seals legacy writable candidates read-only so volumes without copy-on-write can share them; purge reads protections once per batch and again only when another writer moves the journal.
- **Checklist.** `checklist --moment push --range A..B` checks the fast-forward without an upstream.
- Found before release by a cross-increment council and code-graph, and fixed with tests: a lane reader that built the code it read, a resource grant an alias could not release, idle advice on integration parents, context packets hiding extensions, and documentation that contradicted the code.

- **For integrators.** `storage_reuse.compact` moved to `storage_compact.compact` (no alias, to keep the storage modules free of import cycles); the CLI `storage compact` is unchanged.

</details>

Full history: [CHANGELOG.md](CHANGELOG.md).

<a id="community"></a>
## Sponsors, supporters and contributors

Squadra is free and open source, and it grows with the people who use it, extend it and talk about it.

<a id="support"></a>
### Support development

If Squadra helps you, [leave a star on GitHub](https://github.com/dagoSte/squadra) ⭐ and support my work with a contribution on Ko-fi.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/J3K52ADG60)

### Featured in

[![XERJ Corpus Hub contributor](https://hub.xerj.org/contributors/dagoSte/badge.svg)](https://hub.xerj.org/contributors/dagoSte)

Squadra is part of the [XERJ Corpus Hub](https://hub.xerj.org/contributors/dagoSte), a public index of open-source code that coding agents search for worked examples, with the author and licence attached.

### Supporters and contributors

Everyone who builds a plugin, reports a problem, improves the docs or helps someone get started is part of Squadra. Code contributors appear on GitHub's [contributors page](https://github.com/dagoSte/squadra/graphs/contributors); each plugin's publisher is named on its Store card, next to its version and licence.

I welcome sponsorships from individuals and organisations that want to support Squadra's development. You can contribute on [Ko-fi](https://ko-fi.com/J3K52ADG60) or [open an issue](https://github.com/dagoSte/squadra/issues) to discuss a collaboration.

### Get involved

Squadra is a community project: it gets better with every plugin, report and shared idea.

- **Build a plugin and offer it to others.** The [plugin authoring guide](references/plugin-authoring.md) builds a working plugin step by step and tests it with the dashboard; [section 9](references/plugin-authoring.md#submitting-your-plugin) explains how to propose it for the Store.
- **Report a problem or suggest an idea** in the [issues](https://github.com/dagoSte/squadra/issues).
- **Improve the code or the docs** with a [pull request](https://github.com/dagoSte/squadra/pulls). Every proposal is read before anything is merged.
- **Help Squadra spread.** Star the repository, share it with your team and tell others how your squad works: a prompt or a short write-up helps someone start.
- **Use it and tell us how it goes.** What works, what gets in the way, what you would add: real use is what shapes the next releases.

## Star history

<a href="https://www.star-history.com/#dagoste/squadra&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=dagoste/squadra&type=Date&theme=dark">
   <img alt="Star history chart for dagoste/squadra" src="https://api.star-history.com/svg?repos=dagoste/squadra&type=Date">
 </picture>
</a>

---

Developed by Stefano D'Agostino · [GitHub](https://github.com/dagoSte/squadra)
