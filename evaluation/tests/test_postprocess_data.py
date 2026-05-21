import importlib.util
import sys
import types
from pathlib import Path


def load_postprocess_module(monkeypatch):
    repo_root = Path(__file__).resolve().parents[2]
    monkeypatch.syspath_prepend(str(repo_root / "evaluation" / "agentless"))

    patch_info_stub = types.ModuleType("get_repo_structure.get_patch_info")
    patch_info_stub.parse_patch = lambda patch: []
    monkeypatch.setitem(sys.modules, "get_repo_structure", types.ModuleType("get_repo_structure"))
    monkeypatch.setitem(sys.modules, "get_repo_structure.get_patch_info", patch_info_stub)

    module_path = repo_root / "evaluation" / "agentless" / "util" / "postprocess_data.py"
    spec = importlib.util.spec_from_file_location("postprocess_data", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_lint_code_invokes_flake8_without_shell(tmp_path, monkeypatch):
    module = load_postprocess_module(monkeypatch)
    calls = []

    class CompletedProcess:
        stdout = b""

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        return CompletedProcess()

    monkeypatch.setattr(module.subprocess, "run", fake_run)

    ok, prev_errors, errors = module.lint_code(
        str(tmp_path),
        "candidate.py",
        "print('new')",
        "print('old')",
    )

    assert ok is True
    assert prev_errors == set()
    assert errors == set()
    assert len(calls) == 2
    for cmd, kwargs in calls:
        assert cmd[:3] == [
            "flake8",
            "--select=E9,F821,F823,F831,F406,F407,F701,F702,F704,F706",
            "--isolated",
        ]
        assert kwargs.get("shell") is not True
    assert not any(tmp_path.iterdir())
