<a id="client-nativi-opzionali"></a>

# Optional native clients

The runner starts **new non-interactive turns**: it does not connect two already open
windows on its own or promise to wake them. Register existing windows and use mail/ACK.
Consult the local CLI with `codex exec --help` or `claude --help`; incompatible flags
are a recorded failure, not a reason to remove permissions or invent fallbacks.

**Cursor is never started automatically.** `cursor-agent`, even authenticated with a key
and using an empty HOME, downloads and runs team hooks at startup, as well as user and
enterprise hooks, without a sandbox; no documented option disables them together with MCPs.
For a `cursor` window, a `read` or `build` turn (and a benchmark arm) stops before any source
snapshot, directory or process is created, with “Squadra does not launch cursor-agent:
Cursor runs team, user and enterprise hooks unsandboxed. Cursor seats work interactively”.
Cursor windows work interactively with the squadra CLI under the same rules (a non-author
reviewer, bound proof); `prove` remains available. Squadra does not read or store Cursor
credentials and adds none to a process; a proof, probe or quick check inherits the caller's
environment apart from HOME and TMPDIR, so a credential exported in that shell reaches it
and may appear in its retained logs. This refusal will be reconsidered only when a Cursor version documents
a switch that disables all hooks and MCPs, confirmed by a non-author source review and an
actual capability test.

```sh
squadra run --actor builder --task T1 --mode build --prompt-file /evidence/build.txt --timeout 600
squadra run --actor reviewer --task T1 --mode read --stage code --prompt-file /evidence/read.txt --timeout 180
```

The task must be acknowledged; the builder must own it; the reviewer must have a different
identity from the authors. `--cli /path/to/client` allows an explicit binary.
Prompts are passed from files through stdin, never through shell concatenation.
Without the optional [window model profiles](models.md), `agent --model` remains optional.
After the owner's explicit `models --auto on`, the runner selects the configured economy
or quality model and effort and prints/records its reason. `models --auto off` restores
the existing choice. The toolkit does not estimate unknown costs. These commands consume the
chosen client's quota; `selftest` uses fake clients only and consumes no quota.

Codex: JSONL, a read-only sandbox for reviews/workspace-write for builds,
approval_policy never; reviews ignore user config, require a schema and refuse checkouts
with `.codex/config.toml` to avoid unexamined project MCPs. Reviews run on a clean copy;
native authentication is preserved. Claude: JSON, safe-mode reviews that load user settings only
(`--setting-sources user`, so a delivered copy's `.claude/settings*.json` never applies),
Read/Glob/Grep only and only in the delivered copy (`blockReadsOutsideWorkingDirectories`, Claude
Code 2.1.257 or later; an older one denies what no rule of yours allows), empty and strict MCP,
dontAsk, no Chrome; builds use acceptEdits without a global permission bypass. Folders listed in
`additionalDirectories` of your own Claude settings stay readable. A request reaches Claude as text
only: each at sign is sent as `\u0040`, a first line says so, `input.txt` keeps the original and the
run's `input_sent` records the rule and the digest of what was sent. Codex receives `input.txt`
unchanged, and its read-only sandbox stops writes, not reads of other files. These profiles are not
a security boundary against a hostile user of the same account; do not claim they protect every file
on disk. The reviewer's shell probes run separately in isolated synthetic copies.

A valid result requires a session UUID and an actually completed turn, the expected native
exit code, a non-empty response and, for reviews, well-formed verdict/summary/findings/
coverage/limitations. Exit 0 without a result, a contradictory response or code changed
during the review fails. The actual session, CLI --version, usage and observed model are
separate from the requested model; a model not exposed remains unknown. The full log,
prompt, schema and response are kept locally. Do not put secrets in prompts or in a
dashboard you intend to share.

**A completed turn is not an accepted review.** The coordinator reads the result,
evidence and limits; the reviewer records the review only against the exact candidate.
`changes-required` requires corrections and new proof, within the budget. Native failure,
quota exhaustion, timeouts and unavailable tools preserve the evidence; no endless retries.

`cancel` records a stop request; the runner checks pause/cancel and timeout, terminates
only the process group it started and saves the native result. A forcibly killed runner
process may leave a run `running`: `doctor` reports it without inventing an outcome.
Reconcile the process actually owned before releasing resources.

When the killed command was a precheck, a proof or a model run that left a terminal
receipt or output (for example `deliver` stopped with SIGTERM during its second
precheck), the window that started the run ends it with
`squadra cancel --actor <starter> --run RUN-ID --reconcile`. Under the run's lease it
records `run.end` from the private receipt, or, without a receipt, `interrupted` with no
native result once the recorded process group is gone; every log the run left is
registered as an artifact. A passed proof, probe or model run is recorded as
`interrupted`, because its evidence (final fingerprint, counts, structured reply) was
never recorded; a precheck keeps its receipt's status. A run with neither a receipt nor
output is declared with `cancel --abandon` instead. Once the run is ended, supersession,
promotion to the full route and `doctor` see it as finished.

Synthetic tests cover both clients' formats and argv. Compatibility of a specific version
with a real turn and the value of its results require separate, authorized verification:
fake clients do not demonstrate them.

If the system denies a signal, the result is `cleanup-unknown`: the receipt, available
native exit code and logs remain saved, but the descendants' termination is unverified.
`doctor` and the dashboard keep it among the outcomes to reconcile. Physically check the
owned processes and retain a reconciliation receipt before releasing resources; do not
turn this state green. A POSIX process group does not include children that change sessions.
Windows/taskkill and real model turns require specific qualification: macOS tests do not
qualify them.

<a id="readme-runner-summary"></a>

## Native runners: the README summary

*Moved from the README, word for word.*

```sh
squadra run --actor builder --task T1 --mode build \
  --prompt-file /evidence/build.txt --timeout 600
squadra run --actor reader --task T1 --mode read --stage code \
  --prompt-file /evidence/read.txt --timeout 180
squadra cancel --actor coord --run "RUN-ID"
```

`run` starts a new non-interactive Codex or Claude turn and never attaches to an open window; prompts go through stdin, models are never hardcoded, and real turns spend the client's quota within the agreed budget. **Cursor is refused:** a `cursor` seat's turn stops before any process with «Squadra does not launch cursor-agent: Cursor runs team, user and enterprise hooks unsandboxed. Cursor seats work interactively», until a Cursor release documents a switch that disables all hooks and MCP, confirmed by a non-author read and a real probe. A valid result needs a real session, a completed turn, the expected exit and a structured read: exit 0 alone is not enough, and a client's verdict is not the recorded review. Pause, cancel and timeout act on the owned process group; a refused signal leaves `cleanup-unknown`, to reconcile before releasing resources. Detached descendants, Windows and real-client compatibility are qualified separately. See [runtime contracts](runtime.md) before invoking them automatically.
