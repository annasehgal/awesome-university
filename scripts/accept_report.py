"""Validate a downloaded weekly report before proposing it for review."""
import os
from pathlib import Path


def accept_report(folder: Path, revision: str, target: Path) -> None:
    report = folder / "LINK_REPORT.md"
    if list(folder.iterdir()) != [report] or report.is_symlink() or not report.is_file():
        raise ValueError("Unexpected report artifact")
    if report.stat().st_size > 5_000_000:
        raise ValueError("Report too large")
    text = report.read_text(encoding="utf-8")
    lines = text.splitlines()
    if (not text.startswith("# Link review\n") or "\x00" in text
            or f"Source revision: `{revision}`." not in lines[:6]):
        raise ValueError("Invalid report or revision")
    if target.is_symlink():
        raise ValueError("Unexpected destination")
    target.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    accept_report(Path(os.environ["RUNNER_TEMP"]) / "review",
                  os.environ["GITHUB_SHA"], Path("docs/LINK_REPORT.md"))
