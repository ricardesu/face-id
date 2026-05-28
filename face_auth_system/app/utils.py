from pathlib import Path


def ensure_directories(*paths: Path) -> None:
    for path in paths:
        path.mkdir(parents=True, exist_ok=True)


def remove_file(path: str | Path | None) -> None:
    if not path:
        return
    Path(path).unlink(missing_ok=True)
