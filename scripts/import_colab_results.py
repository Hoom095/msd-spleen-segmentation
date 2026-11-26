"""Create a shareable results folder from the notebook's Colab export."""

import argparse
import csv
import io
import json
from pathlib import Path
import statistics
import tempfile
import zipfile


METRIC_FILES = {
    "validation": "validation_per_scan.csv",
    "internal_holdout": "internal_holdout_per_scan.csv",
}
RUN_FILES = ("settings.json", "splits.json", "history.csv")


def summarize_split(contents, expected_ids):
    rows = list(csv.DictReader(io.StringIO(contents.decode("utf-8"))))
    scan_ids = [row["case_id"] for row in rows]
    if not rows or sorted(scan_ids) != sorted(expected_ids):
        raise ValueError("Per-scan scores must match the IDs for their evaluation split.")

    summary = []
    for field in ("dice", "nsd_at_3mm"):
        values = [float(row[field]) for row in rows]
        if not all(0.0 <= value <= 1.0 for value in values):
            raise ValueError(f"Expected finite {field} scores in [0, 1].")
        summary.extend((statistics.mean(values), statistics.median(values)))
    return len(rows), *summary


def import_results(archive_path, results_root):
    with zipfile.ZipFile(archive_path) as archive:
        filenames = set(archive.namelist())
        missing = set(RUN_FILES) - filenames
        if missing:
            raise ValueError(f"Missing notebook export files: {', '.join(sorted(missing))}.")
        files = {name: archive.read(name) for name in RUN_FILES}
        settings = json.loads(files["settings.json"])
        splits = json.loads(files["splits.json"])
        summaries = {}
        for split, name in METRIC_FILES.items():
            if name in filenames:
                files[name] = archive.read(name)
                summaries[split] = summarize_split(files[name], splits[split])
        if not summaries:
            raise ValueError("Rerun the scoring and final ZIP cells in Colab before importing.")

    run_type = "Quick run (pipeline check)" if settings["quick_run"] else "Full baseline"
    tolerance = float(settings["surface_tolerance_mm"])
    history = list(csv.DictReader(io.StringIO(files["history.csv"].decode("utf-8"))))
    lines = [
        "# Colab run results",
        "",
        f"**{run_type}** · {len(splits['train'])} training scans · "
        f"{len(history)} completed epochs · seed {settings['seed']}",
        "",
        f"| Evaluation split | Scans | Mean Dice | Median Dice | "
        f"Mean NSD at {tolerance:g} mm | Median NSD at {tolerance:g} mm |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for split, (count, dice_mean, dice_median, nsd_mean, nsd_median) in summaries.items():
        label = split.replace("_", " ").capitalize()
        lines.append(
            f"| {label} | {count} | {dice_mean:.4f} | {dice_median:.4f} | "
            f"{nsd_mean:.4f} | {nsd_median:.4f} |"
        )
    lines.extend((
        "",
        "Validation scores come from the split used for checkpoint selection. "
        "Internal holdout scores, when present, describe another sample from the MSD dataset.",
        "",
        "See the accompanying per-scan tables, settings, split IDs, and training history.",
        "",
    ))

    destination = results_root / f"run-{archive_path.stem}"
    if destination.exists():
        raise ValueError(f"Run folder already exists: {destination}")
    with tempfile.TemporaryDirectory(dir=results_root) as staging:
        prepared = Path(staging) / "report"
        prepared.mkdir()
        for name, contents in files.items():
            (prepared / name).write_bytes(contents)
        (prepared / "README.md").write_text("\n".join(lines), encoding="utf-8")
        prepared.rename(destination)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="ZIP created by the final Colab cell")
    args = parser.parse_args()
    results_root = Path(__file__).resolve().parents[1] / "results"
    try:
        destination = import_results(args.archive, results_root)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Could not import Colab results: {error}\n")
    print(f"Imported results into {destination}")


if __name__ == "__main__":
    main()
