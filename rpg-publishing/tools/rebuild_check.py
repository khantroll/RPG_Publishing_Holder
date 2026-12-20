"""Run a deterministic build twice in fresh directories and compare file trees."""
from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess
import tempfile


def file_tree(root: str | Path) -> dict[str, str]:
    root = Path(root)
    result = {}
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        result[path.relative_to(root).as_posix()] = digest
    return result


def run_clean_rebuild(command, workdir: str | Path, timeout: int = 300) -> dict:
    """Run command twice, replacing the literal {output} token each time."""
    command = list(command)
    if not any("{output}" in part for part in command):
        raise ValueError("command must contain an {output} token")
    workdir = Path(workdir)
    with tempfile.TemporaryDirectory(prefix="rpg-rebuild-") as folder:
        root = Path(folder)
        outputs = []
        for index in (1, 2):
            output = root / f"output-{index}"
            output.mkdir()
            rendered = [part.replace("{output}", str(output)) for part in command]
            completed = subprocess.run(
                rendered, cwd=workdir, capture_output=True, text=True,
                timeout=timeout, check=False,
            )
            if completed.returncode:
                raise RuntimeError({
                    "returncode": completed.returncode,
                    "stdout": completed.stdout[-4000:],
                    "stderr": completed.stderr[-4000:],
                })
            outputs.append(file_tree(output))
        first, second = outputs
        if not first or not second:
            raise ValueError("clean rebuild produced no files")
        differences = sorted(set(first) | set(second))
        differences = [path for path in differences if first.get(path) != second.get(path)]
        return {
            "passed": not differences,
            "files": len(first),
            "differences": differences,
        }


def assert_clean_rebuild(command, workdir: str | Path, timeout: int = 300) -> dict:
    report = run_clean_rebuild(command, workdir, timeout)
    if not report["passed"]:
        raise ValueError(report)
    return report
