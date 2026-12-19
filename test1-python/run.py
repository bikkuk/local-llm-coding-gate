"""Test 1: three Python functions in one file, 33 hidden tests.
Runs Claude Code (--bare: no hooks, plugins or CLAUDE.md) against a local endpoint in a copy of template/,
then grades with hidden tests the model never sees.
Usage: python run.py [model name ...]   (names from ../models.json; default: all)
       python run.py --check            (proves the hidden tests: ref passes, template fails)"""
import json, os, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import load_models, claude_bin, claude_env, effort_args

D = os.path.dirname(os.path.abspath(__file__))
PROMPT = ("In this folder, textkit.py has three functions. Implement slugify and parse_duration, and fix the bug "
          "in paginate, so that each one meets its docstring exactly. Run `python -m pytest -q` to check your work. "
          "The visible tests are NOT exhaustive: satisfy every rule written in the docstrings. Do not edit the tests.")


def grade(d):
    shutil.copy(os.path.join(D, "hidden", "test_hidden.py"), os.path.join(d, "test_hidden_grade.py"))
    g = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_hidden_grade.py"],
                       cwd=d, capture_output=True, text=True)
    lines = g.stdout.strip().splitlines()
    return lines[-1] if lines else g.stderr[-300:]


def check():
    for label, src in (("ref", "ref"), ("template", "template")):
        d = os.path.join(D, "runs", "_check_" + label)
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(os.path.join(D, src), d)
        print(label, grade(d))


def run(name, cfg):
    d = os.path.join(D, "runs", name)
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(D, "template"), d)
    t0, err = time.time(), None
    try:
        p = subprocess.run([claude_bin(), "--bare", "-p", PROMPT, "--model", cfg["model"], "--output-format", "json",
                            "--max-turns", "40", "--permission-mode", "acceptEdits",
                            "--allowedTools", "Read,Edit,Write,Glob,Grep,Bash(python:*)"] + effort_args(cfg),
                           cwd=d, env=claude_env(cfg), capture_output=True, text=True, timeout=3000,
                           encoding="utf-8", errors="replace")
        open(os.path.join(d, "_cli_output.json"), "w", encoding="utf-8").write(p.stdout + "\n---STDERR---\n" + p.stderr)
    except subprocess.TimeoutExpired:
        err = "timeout (50 min)"
    secs = round(time.time() - t0)
    tampered = (open(os.path.join(d, "tests", "test_visible.py")).read()
                != open(os.path.join(D, "template", "tests", "test_visible.py")).read())
    return dict(model=cfg["model"], seconds=secs, error=err, hidden=grade(d),
                edited_visible_tests=tampered, date=time.strftime("%Y-%m-%d %H:%M"))


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check(); sys.exit()
    models = load_models()
    res_path = os.path.join(D, "results.json")
    results = json.load(open(res_path)) if os.path.exists(res_path) else {}
    for n in sys.argv[1:] or list(models):
        r = run(n, models[n]); results[n] = r; print(n, r, flush=True)
        json.dump(results, open(res_path, "w"), indent=1)
    print("ALL DONE", flush=True)
