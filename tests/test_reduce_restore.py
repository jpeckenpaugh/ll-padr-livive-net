import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_reduce_restore_commit_event_round_trip(tmp_path: Path) -> None:
    input_json = REPO_ROOT / "examples" / "commit_event" / "commit_event.min.json"
    out_dir = tmp_path / "pact_out"

    proc = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "tools" / "reduce_restore.py"),
            str(input_json),
            "--out",
            str(out_dir),
        ],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=True,
    )

    assert "ROUND_TRIP_OK= True" in proc.stdout
    assert "Byte-for-byte rebuilt == canonical input: True" in proc.stdout
    assert (out_dir / "commit_event.pact").is_file()
    assert (out_dir / "sha_sidecar.bin").is_file()
    assert (out_dir / "manifest.json").is_file()


def test_fixtures_exist() -> None:
    assert (REPO_ROOT / "fixtures" / "commit_event.min.json").is_file()
    assert (REPO_ROOT / "fixtures" / "random_1024.txt").is_file()
