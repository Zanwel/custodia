<p align="center"><img src="web/logo.svg" width="56" alt=""></p>
<h1 align="center">Custodia</h1>
<p align="center"><strong>Supervise coding agents with a model running on your own machine.</strong></p>
<p align="center">
  <a href="README.md">Español</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#try-a-project">Example</a> ·
  <a href="docs/README.md">Operations</a> ·
  <a href="docs/reference/agent-environment.md">Privacy</a>
</p>

Give Custodia a repository, a plan and a test command. OpenCode implements each task with your local model. Custodia runs checks in an isolated copy, saves progress in Git and asks a separate session to review the result. If the review fails, the agent receives feedback and gets another chance to fix it.

The dashboard shows **what passed review, what is blocked and what is running**. Pause a session, reorder projects or pick up where you left off after a restart.

![Custodia overview showing project progress, the active task and model throughput](docs/panel.en.png)

*Actual dashboard with sample projects and simulated measurements. The speeds are illustrative.*

## Quick start

Use **Linux or WSL2**, Python 3.11 or later, Git and Bubblewrap (`bwrap`). To run tasks, install OpenCode and start a local inference server with an OpenAI-compatible chat API. You can open the dashboard while the model is offline. The supervisor uses the Python standard library and serves the interface directly from `web/`.

```bash
git clone https://github.com/Zanwel/custodia.git
cd custodia
./custodia doctor
./custodia serve
```

1. Open the [local dashboard](http://127.0.0.1:4317). Click **Español** in the sidebar to switch to English. Leave the terminal open.
2. Go to **Settings → Local inference** and click **Detect models**. Choose your model, check the context window, output limit and reasoning level, then save.
3. To run inference only on your machine, leave the escalation supervisor off and use OpenCode to generate documentation. The local model always has Internet access and Context7 through the proxy.

Detection checks the OpenCode profile and the usual ports for NInfer, llama.cpp, Ollama, LM Studio and vLLM. Reasoning options and telemetry depend on the server. The [service guide](docs/operations/service-management.md#instalación-y-servicio) covers systemd and custom ports. The detailed guides are in Spanish.

## Try a project

The [sample plan](docs/plan-ejemplo.json) builds a seconds-to-`mm:ss` converter with unit tests and a command-line interface. In another terminal, run the following from the Custodia directory. Choose an unused folder name under your home directory.

```bash
./custodia add "$HOME/custodia-demo" --mode plan \
  --goal "Convert seconds to a duration" \
  --check "python3 -m unittest discover -v" \
  --plan docs/plan-ejemplo.json
```

Custodia creates a Git repository with two tasks and **starts paused**. Open **Projects → custodia-demo**, review the criteria and click **Add to queue** once the engine is online. The first task checks that 65 seconds becomes `01:05`, among other cases. The second checks the command-line interface and rejects negative input.

The tasks have equal weight. Progress reaches 50% once the first task passes its checks and independent review. If the token count keeps rising while progress stays flat, inspect the session or open **Activity → Errors**.

## How it works

Click **New project** and choose a starting point.

Spec-driven development (SDD) links tasks to specific requirements. Quality assurance (QA) reviews each delivery in an independent session.

| Starting point | When to use it | How work proceeds |
| --- | --- | --- |
| **New project** | You have an idea | Claude Code, Codex or OpenCode turns it into [documentation with no open decisions](docs/guides/spec-driven-development.md#documentación-con-agentes). Custodia rejects gaps, asks for a review and adds a final audit. Then the local model implements it |
| **Extend a project** | You want to add a feature to something that already exists | The agent studies the repository and documents only the new work. Approved tasks [are kept](docs/guides/spec-driven-development.md#ampliar-un-proyecto-gestionado) |
| **Import a specification** | You already have an [SDD specification](docs/reference/managed-sdd-contract.md) | Custodia validates it and creates the tasks |
| **Watch a project** | The repository already has instructions and a plan | OpenCode follows the existing documents and may update tracking lists. Each unit is saved in Git. Reporting completion triggers an audit |
| **Manual plan** | You know the tasks and their acceptance criteria | Custodia runs them in order and reviews each one. See the [two-task example](docs/plan-ejemplo.json) |

Create a folder or select an existing one, for example under your home directory or `/mnt`. Choose a path without symlinks or hidden directories, separate from Custodia and other managed projects. Development modifies that folder. Review pending changes before granting permission to create a baseline commit or initialize Git.

**Implementation starts paused.** Documentation has its own queue. If **Start documenting now** is checked, the selected agent can start when you save the project. Before clicking **Add to queue**, review the plan and read what the agent assumed on the project page.

Generated plans start with no approvals. When [importing an existing specification](docs/guides/spec-driven-development.md#importar-una-especificación-existente), review tasks marked as complete before adopting them. When you [reload the plan](docs/guides/spec-driven-development.md#releer-una-especificación), Custodia rechecks affected tasks and their dependents.

For manual and SDD plans, Custodia saves a Git checkpoint, runs the check offline on a temporary copy of the working directory and asks a separate session to review the result. It checks the result again after review. For long checks, of 10 minutes or more, it avoids waiting twice: if the previous run took that long, it asks for the review first and runs the command only after a favorable verdict, and if the check has already passed on the same commit within the last 24 hours, it does not repeat it. After a failure it goes back to checking before the review. No task is approved without a favorable verdict and a passing check, if you have set a command. The final audit always runs it. Progress reflects the weight of approved tasks. In watch mode you can supply a Markdown checklist and an optional validation command.

Diagnostic screenshots have a temporary directory. The history for each development or correction turn reports images included in its checkpoint. [Screenshots and checkpoints](docs/architecture/orchestration.md#imágenes-versionadas-por-checkpoint).

## Pausing and recovery

| Situation | What to expect |
| --- | --- |
| Shutting down NInfer | Click **Pause** and wait for **Paused**. If the specification is being generated, use **Stop** on the project page |
| Local engine offline | The local queue waits. Queued work can start automatically when the engine reconnects. Paused projects stay paused |
| Custodia or computer restarts | Custodia restores the queue and checks the latest checkpoint. It tries to resume the session if it has the session ID |
| The agent fails to deliver or a check fails | Custodia requests another attempt, opens a new session when needed and applies [recovery rounds](docs/architecture/recovery.md#recuperación) |
| A task is blocked | Independent SDD tasks can proceed. A manual plan waits for the blocked task |
| Claude Code or Codex hits a documentation quota limit | Custodia schedules a retry. You can switch agents on the project page |

**Pause** closes the connection to the engine and allows the checkpoint to finish. The engine controls when it releases resources. Click **Resume** to continue. See [Interruptions and restarts](docs/architecture/recovery.md#interrupciones-y-reinicios) before stopping the service.

## Security

The dashboard listens on `127.0.0.1`. Keep access local. **Claude Code and Codex are optional**. If you choose either for documentation or troubleshooting, it can send project content to its provider and use account quota.

- The agent works in `/work` and has a dedicated home directory for each project and role. Git metadata in `.git` is read-only. Custodia makes the commits.
- For Claude Code and Codex, selected configuration files are mounted read-only. Agents can refresh your account credentials.
- All agents reach the Internet through the proxy, including the local model, and this access cannot be turned off. Independent checks have no network.
- The proxy restricts destinations and allows content to be sent to public sites. Keep secrets out of the project, including files ignored by Git. Logs may also contain sensitive information.

See [Agent environment](docs/reference/agent-environment.md) for permissions, network access and isolation limits.

## Panel

- **Overview** shows verified progress, tokens and Prefill and Decode gauges for the project on screen, and lets you pause or resume it. **On screen** selects the project. Alerts link to anything blocked. Click the gauges to open **Telemetry**.
- **Local engine** shows the model, provider, configured reasoning level, context, output limit and active sessions.
- **Projects** shows progress and speeds. The project page starts with tasks in progress and blocked tasks, followed by pending and approved ones, and has a search box. It also includes the live session, timing, tokens, latest checkpoint and history. For manual and SDD plans, **Tracking** adds productivity, cost per approval and measurement coverage.
- **Work queue** lets you change order and priority, check retry times and pause projects.
- **Telemetry** shows engine history, active sessions, usage and average and peak speeds by project. A dash indicates a missing measurement.
- **Activity** groups events by day. The **Errors** and project filters help you locate a failure. See [local logs](docs/guides/troubleshooting.md#diagnóstico) for details.
- **Settings → Local inference → Reasoning** applies when starting or resuming a local session. With **Engine default**, Custodia leaves the request’s reasoning settings unchanged. Supported levels depend on the model and server.
- **Settings** also controls concurrent projects, the policy for blocked projects and the escalation supervisor.

### Adaptive reasoning

Choose **Settings → Local inference → Reasoning → Adaptive** and save. With a complete profile, tasks with weight 1–2 start on **Low**. Weight 3–4, visual tasks, regular QA and the first failure or rejection request at least **High**. Weight 5 or more, final audits, two failures or two rejections request **Extra high**. Open **View session** to see the requested level and the reason. On the project page, **Tracking → Cost by requested level** shows the attempts, time, tokens, rejections and approved weight per active hour for each level. These are observed figures: they do not prove that one level is better.

If the server reports live reasoning counts, Custodia can stop prolonged generation without actions and save progress once per task. The [operations guide](docs/architecture/reasoning.md#razonamiento-del-modelo-local) covers thresholds and missing measurements. To switch back, save a fixed level or **Engine default**. The change applies to the next attempt.

## Commands

The commands below assume `custodia` is on your `PATH`. From the repository you can use `./custodia` instead. For an optional systemd user service, stop the foreground process with `Ctrl+C` and run `./custodia install`. This also creates a link in `~/.local/bin`.

The panel must be running to add, queue or pause a project. Replace `PATH` with the absolute project path and `ID` with the identifier reported when adding it. Relative project paths are resolved from the projects root. Run the manual plan example from the Custodia directory so the command can find the JSON file.

| Command | Effect |
| --- | --- |
| `custodia` or `custodia start` | Report the panel address if already running or start it in the background with the systemd user manager |
| `custodia serve` | Run the panel in the foreground |
| `custodia install` / `custodia uninstall` | Install or remove the user service and command link. Project data is kept |
| `custodia status` | Check whether the panel responds |
| `custodia update --check` | Check GitHub’s `main` branch without changing the working tree or restarting the panel |
| `custodia update` | [Update Custodia](docs/operations/service-management.md#actualizar-custodia) from `main` and restart the user service if it was running and the update applied changes |
| `custodia restart` / `custodia stop` | Restart or stop the user service |
| `custodia add PATH --mode spec --agent opencode --prompt "Create a duration converter"` | Add a project and queue local documentation. You can also use `claude` or `codex` |
| `custodia add PATH --mode spec` | Import an existing valid specification. You can also use `adopt` as an alias for `add` |
| `custodia add PATH --mode watch --goal "Follow AGENTS.md and the plan" --progress docs/TODO.md` | Watch the project and read the optional progress checklist |
| `custodia add PATH --mode plan --goal "Convert seconds to a duration" --check "python3 -m unittest discover -v" --plan docs/plan-ejemplo.json` | Add a project with a manual plan |
| `custodia queue ID` / `custodia pause ID` | Queue implementation or request a pause |
| `custodia display` | Prepare the Xvfb virtual display for WebGL browsers |
| `custodia doctor` | Look for executables and check the configured engine |
| `custodia test` | Run automated tests without requiring real inference |
| `custodia live` / `custodia live-queue` | Run optional [real inference tests](docs/development/testing.md#pruebas-con-inferencia-real) with the panel stopped and an idle engine that reports request activity |

For a nonempty directory without Git, `--init` allows Custodia to initialize the repository. In a repository with pending changes, `--baseline` authorizes a starting commit containing those changes.

Before updating, wait for all sessions to finish and make sure your official Custodia clone is clean and on `main`. If you run `custodia serve`, stop it with `Ctrl+C` and start it again afterward. If your version predates `update`, stop the panel and run `git pull --ff-only origin main` once in the Custodia directory.

## Testing and contributing

Run `./custodia test` with OpenCode and Bubblewrap available. Tests use temporary repositories and a simulated model. The local engine can stay offline. On Ubuntu, `./custodia display` prepares Xvfb for the optional virtual display test.

Read [Contributing](CONTRIBUTING.md), [AGENTS.md](AGENTS.md) and the [project constitution](specs/constitution.md) before proposing a change. For bug reports, include the version, steps to reproduce and expected behavior. Leave out `.local/`, personal configuration, credentials and full logs. For a vulnerability, follow the [security policy](SECURITY.md). Participants accept the [code of conduct](CODE_OF_CONDUCT.md).

## Documentation

- [Docs index](docs/README.md) organizes the documentation by responsibility: architecture, guides, reference, operations, integrations, development and architecture decisions.
- [Backups and migration](docs/operations/backup-and-restore.md#copias-de-seguridad-y-traslado) describes what to save and how to verify a restore.
- [SDD contract](docs/reference/managed-sdd-contract.md) includes the example manifest and validation rules.
- [Agent environment](docs/reference/agent-environment.md) details what each agent can access.
- [Validation record](docs/development/validation.md) lists checks performed and their limits.
- [Changelog](CHANGELOG.md) summarizes the Git history of Custodia.

## License

Custodia is released under the [MIT License](LICENSE).
