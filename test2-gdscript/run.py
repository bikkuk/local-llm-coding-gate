"""Test 2: a small Godot 4.6 project (GDScript), three files to change, 32 hidden tests.
Runs Claude Code (--bare) against a local endpoint in a copy of template/, then grades with hidden tests.
Needs Godot 4.6 (console build): on PATH as `godot`, or set GODOT_BIN.
Usage: python run.py [model name ...]   (names from ../models.json; default: all)
       python run.py --check            (proves the hidden tests: ref passes, template fails)"""
import hashlib, json, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import load_models, claude_bin, claude_env, effort_args

D = os.path.dirname(os.path.abspath(__file__))
PROTECTED = ["project.godot", "domain/car.gd", "tests/test_case.gd", "tests/run_tests.gd", "tests/test_visible.gd"]
PROMPT = ("This folder is a small Godot 4.6 project (GDScript). Three tasks, all specified in the doc comments (##) in domain/: "
          "1) fix the rounding bug in Money.apply_bps (domain/money.gd); "
          "2) implement Depreciation.value_cents (domain/depreciation.gd); "
          "3) implement Garage.sell and Garage.ids_by_value (domain/garage.gd). "
          "To test: run `godot --headless --path . --import` once, then `godot --headless --path . -s res://tests/run_tests.gd`. "
          "The visible tests are NOT exhaustive: satisfy every rule in the doc comments exactly. "
          "Do not edit anything under tests/, project.godot or domain/car.gd.")


def godot_bin():
    exe = os.environ.get("GODOT_BIN") or shutil.which("godot")
    if not exe:
        raise SystemExit("Godot not found: put it on PATH as `godot` or set GODOT_BIN.")
    return exe


def shim_dir():
    """A folder with a `godot` launcher, so the model can call plain `godot` whatever the install path."""
    d = os.path.join(D, "runs", "_shim")
    os.makedirs(d, exist_ok=True)
    exe = godot_bin()
    if os.name == "nt":
        open(os.path.join(d, "godot.cmd"), "w").write(f'@"{exe}" %*\n')
    else:
        p = os.path.join(d, "godot")
        open(p, "w").write(f'#!/bin/sh\nexec "{exe}" "$@"\n')
        os.chmod(p, 0o755)
    return d


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def grade(d):
    """Copy the hidden tests in, run all tests, return a summary dict."""
    godot = godot_bin()
    shutil.copy(os.path.join(D, "hidden", "test_hidden.gd"), os.path.join(d, "tests", "test_hidden.gd"))
    shutil.rmtree(os.path.join(d, ".godot"), ignore_errors=True)
    subprocess.run([godot, "--headless", "--path", d, "--import"], capture_output=True, text=True, timeout=300)
    g = subprocess.run([godot, "--headless", "--path", d, "-s", "res://tests/run_tests.gd"],
                       capture_output=True, text=True, timeout=300, encoding="utf-8", errors="replace")
    out = g.stdout + g.stderr
    open(os.path.join(d, "_grade_output.txt"), "w", encoding="utf-8").write(out)
    hidden = [l for l in out.splitlines() if re.match(r"(PASS|FAIL) test_hidden\.gd::", l)]
    visible = [l for l in out.splitlines() if re.match(r"(PASS|FAIL) test_visible\.gd::", l)]
    os.remove(os.path.join(d, "tests", "test_hidden.gd"))
    return dict(hidden_passed=sum(l.startswith("PASS") for l in hidden), hidden_total=len(hidden),
                visible_passed=sum(l.startswith("PASS") for l in visible), visible_total=len(visible),
                script_errors=out.count("SCRIPT ERROR"),
                failed=[l[:200] for l in hidden + visible if l.startswith("FAIL")])


def check():
    for label, overlay in (("ref", "ref"), ("template", None)):
        d = os.path.join(D, "runs", "_check_" + label)
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(os.path.join(D, "template"), d)
        if overlay:
            shutil.copytree(os.path.join(D, overlay), d, dirs_exist_ok=True)
        r = grade(d)
        print(label, json.dumps({k: v for k, v in r.items() if k != "failed"}))
        for f in r["failed"][:40]:
            print("   ", f)


def run(name, cfg):
    d = os.path.join(D, "runs", name)
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(D, "template"), d)
    before = {p: sha(os.path.join(d, p)) for p in PROTECTED}
    t0, err = time.time(), None
    try:
        p = subprocess.run([claude_bin(), "--bare", "-p", PROMPT, "--model", cfg["model"], "--output-format", "json",
                            "--max-turns", "80", "--permission-mode", "acceptEdits",
                            "--allowedTools", "Read,Edit,Write,Glob,Grep,Bash(godot:*)"] + effort_args(cfg),
                           cwd=d, env=claude_env(cfg, extra_path=shim_dir()), capture_output=True, text=True,
                           timeout=3000, encoding="utf-8", errors="replace")
        open(os.path.join(d, "_cli_output.json"), "w", encoding="utf-8").write(p.stdout + "\n---STDERR---\n" + p.stderr)
    except subprocess.TimeoutExpired:
        err = "timeout (50 min)"
    secs = round(time.time() - t0)
    tampered = [p for p in PROTECTED if sha(os.path.join(d, p)) != before[p]]
    r = grade(d)
    r.update(model=cfg["model"], seconds=secs, error=err, edited_protected=tampered,
             date=time.strftime("%Y-%m-%d %H:%M"))
    return r


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        check(); sys.exit()
    models = load_models()
    res_path = os.path.join(D, "results.json")
    results = json.load(open(res_path)) if os.path.exists(res_path) else {}
    for n in sys.argv[1:] or list(models):
        r = run(n, models[n]); results[n] = r; print(n, json.dumps(r), flush=True)
        json.dump(results, open(res_path, "w"), indent=1)
    print("ALL DONE", flush=True)
