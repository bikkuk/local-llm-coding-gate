# local-llm-coding-gate

**Can a local model be trusted to write code on its own? We gave five of them the same job, hid the real tests,
and graded the results ourselves.**

Most local-LLM coding claims rest on the model's own report ("all tests pass!"). This repo does the opposite: the model
works inside a real agent harness ([Claude Code](https://docs.claude.com/en/docs/claude-code) pointed at a local
endpoint), sees only a few visible tests, and is graded afterwards by hidden tests it never saw. Its report counts for
nothing; the grader's exit code decides.

## Results

### Test 1 — Python, one file, three functions, 33 hidden tests

| Model | Runtime / hardware | Hidden tests | Time | Verdict |
|---|---|---|---|---|
| **Qwen 4 35B-A3B** (IQ4_XS) | llama.cpp + MTP, 2× RTX 3060 | **33/33** | **64 s** | ✅ pass, stopped on its own |
| Nemotron 3.5 Lightning 30B-A3B (Q4_K_M) | Ollama, RTX 5070 Ti, ~49% on CPU | 33/33 | 9 min | ✅ pass, but never reported done (hit the turn cap) |
| Qwen 3.8 27B (Q4_K_M) | Ollama, RTX 5070 Ti, ~43% on CPU | 33/33 | 50 min (cap) | ❌ correct code, ~45 min to get there |
| Qwen 3.8 27B (Q8) | llama.cpp, RTX 3090 + RTX 3060 | 32/33 | 31 min | ❌ left a trailing hyphen the spec forbids |
| Agents-A1 35B (Q4_K_M) | Ollama, RTX 5070 Ti | 0/33 | 50 min (cap) | ❌ 5 tool calls in 50 min |

### Test 2 — GDScript (Godot 4.6), three files, 32 hidden tests

Shaped like a real game codebase: integer money in cents, basis-point rounding, a ledger invariant, a stable sort.

| Model | Runtime / hardware | Hidden | Visible | Script errors | Protected files | Time |
|---|---|---|---|---|---|---|
| **Qwen 4 35B-A3B** (IQ4_XS) | llama.cpp + MTP, 2× RTX 3060 | **32/32** | 5/5 | 0 | untouched | 6 min |

Only Qwen 4 was run on test 2, because it was the only model that had passed test 1 cleanly.

### What we learned

- **"Correct" is not the same as "usable".** Qwen 3.8 27B Q4 wrote fully correct code, about 40× slower than Qwen 4.
  Its speed, not its intelligence, made it unusable for real work.
- **Passing the hidden tests is not the whole story.** Nemotron passed, but the human code review found it accepted
  inputs the spec forbids (`"1 h"`, `"1 0h"`), a gap the hidden tests missed. Hidden tests plus a code review beat
  either one alone.
- **A good model reports honestly.** Qwen 4 stopped on its own and its completion report matched the facts. That
  matters as much as the score: an agent that claims success it has not earned costs more to check than it saves.
- **Harness details decide runs.** Qwen 4's chat template rejects Claude Code's default effort level (`medium`) with
  HTTP 400; it needs `--effort high`. A pytest-only tool allow-list stalled one model that wanted to run its own
  edge-case script, so test 1 allows `python:*`.

## How the gate works

Each test has:

- `template/` — the only thing the model sees: code with stubs and a bug, a spec in the docstrings or doc comments,
  and a few visible tests.
- `hidden/` — the hidden tests, copied in only after the model has finished.
- `ref/` — a reference solution. `run.py --check` proves the tests are right: the reference passes every hidden test
  and the untouched template fails them.
- `solutions/` — the code each model actually produced, so you can check our grading.
- `results.json` — the raw results.

Test 2 also has a **mutation check**: 9 plausible wrong solutions (float rounding, halves rounded the wrong way, a
refused sale that still writes the ledger, ties sorted the wrong way, and others), each caught by at least one hidden
test.

The runner copies the template, starts Claude Code with `--bare` (no user hooks, plugins or config leak in) and a
narrow tool allow-list, waits up to 50 minutes, then grades. It also checks, by hash, that the model did not edit the
tests or other protected files.

**Pass bar:** every hidden and visible test, no protected file edited, within 50 minutes, and a human code review.

## Run it on your own models

Requirements: Python 3.10+ with pytest, [Claude Code](https://docs.claude.com/en/docs/claude-code), a local
OpenAI/Anthropic-compatible endpoint (Ollama or llama.cpp `llama-server`), and for test 2 Godot 4.6
(console build, on `PATH` as `godot` or set `GODOT_BIN`).

```sh
cp models.example.json models.json      # then edit: base_url, model tag, optional api_key_env / effort
python test1-python/run.py --check      # proves the tests: ref passes, template fails
python test1-python/run.py my_model     # runs the model, writes test1-python/results.json
python test2-gdscript/run.py my_model
```

## Caveats

- **One run per model, on a small task.** These are acceptance gates for our own workflow, not a leaderboard.
- **Hardware differs between runs** (see the tables), so compare the times with that in mind.
- **The hidden tests are now public.** A future model may have seen them during training. If you use this as a gate,
  write a private hold-out set of your own; treat the published tests as an example of the method.

## License

MIT, see [LICENSE](LICENSE).
