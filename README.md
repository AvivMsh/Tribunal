# Tribunal

Seven AI agents examine one hard decision from *Game of Thrones*: was Jon Snow justified in
killing Daenerys Targaryen? Four advocates argue the case, and three judges with different
principles rule on it separately. Their verdicts are never combined.

**Live application:** https://tribunal.amazonlightsail.com. No sign-in or setup is needed.
It is online until grading is finished.

## Graded deliverables
| Deliverable | Where |
|---|---|
| Charge sheet written as a specification | [SPECIFICATION.md](SPECIFICATION.md) and the [charge sheet](charge_sheet/trb-js-001.md) the agents receive |
| Seven versioned prompts | [Jon Snow](prompts/jon-snow.md), [Tyrion Lannister](prompts/tyrion-lannister.md), [Daenerys Targaryen](prompts/daenerys-targaryen.md), [Grey Worm](prompts/grey-worm.md), [Judge A](prompts/judge-a.md), [Judge B](prompts/judge-b.md), [Judge C](prompts/judge-c.md) |
| Three verdicts side by side | [Protocol of the final run](runs/20261226-180428-f5c1/protocol.md) |
| Tokens and cost | [Budget of the final run](runs/20261226-180428-f5c1/budget.json) |
| From one model toward several | [Model progression](docs/progression.md), from one model to four |

## Run it locally
Needs Python 3.11 or later. On Linux and macOS, use `.venv/bin/python`.

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
```

**Demo with made-up answers**, free and without a key. Open http://127.0.0.1:8001:

```
.venv/Scripts/python -m tests.simulate
```

**Real runs** need an [OpenRouter](https://openrouter.ai) key with a low spending cap. The
page starts with the paid models of the final run, about $0.20 per run; free models can be
chosen instead. In PowerShell 7, then open http://127.0.0.1:8000:

```
$env:OPENROUTER_API_KEY = Read-Host -MaskInput "OpenRouter key"
.venv/Scripts/python -m tribunal
```

**Tests**, offline and free: `.venv/Scripts/python -m unittest`

## Repository
| Folder | Content |
|---|---|
| `tribunal/` | The application: Python backend, web page and default model |
| `charge_sheet/`, `prompts/` | What the agents receive |
| `runs/` | Protocol and budget of every real run |
| `tests/` | Offline tests |
| `deploy/` | Service file for the server |
| `experiments/` | A compliance checker that was tried and removed |
| `docs/` | Detailed documentation |

## Documentation
- [Guide](docs/guide.md): how a run works, evidence rules, architecture and setup
- [Model progression](docs/progression.md): every run with its models, cost and results
- [Known limitations](docs/limitations.md): the models do not follow every content rule of
  the case, and the faults found are listed openly
- [Reviews](docs/reviews.md): the full audits
- [Deployment](docs/deployment.md): how it is put online
- [CLAUDE.md](CLAUDE.md): context file for coding agents
