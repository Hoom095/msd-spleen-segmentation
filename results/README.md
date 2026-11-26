# Run results

The [30-epoch Colab baseline](colab-baseline/README.md) includes a holdout summary, per-scan scores, training history, and the recorded settings and split.

To add another run, import the ZIP created by the notebook’s final cell. From the repository root, run the following command with the path to your downloaded ZIP. Use `python3` if your system uses that command for Python 3.

```sh
python -B scripts/import_colab_results.py /path/to/your_colab_results.zip
```

The script creates a directory under `results/` containing a Markdown summary, `settings.json`, `splits.json`, `history.csv`, and any available per-scan evaluation tables. Review the summary, then commit that directory with the project. Keep the full Colab ZIP in your own storage for access to the checkpoint and NIfTI outputs.

The summary labels the run as a pipeline check or a full baseline and lists validation and internal holdout scores on separate rows. Only the splits evaluated in Colab appear in the table. To report a full run, include the number of scans and report the holdout separately from the validation scores used for checkpoint selection.
