# 3D Spleen Segmentation on CT

A Colab project for segmenting the spleen in portal-venous CT using a 3D U-Net trained with PyTorch and MONAI. The workflow starts with NIfTI images and manual masks, trains on 3D patches, and returns predictions on each scan’s original voxel grid.

## Run in Google Colab

1. Open the [segmentation notebook](notebooks/msd_spleen_segmentation_colab.ipynb) and download it. In Google Colab, choose **File → Upload notebook** and upload the file. [Google Colab](https://colab.research.google.com/)
2. Select a GPU under **Runtime → Change runtime type**.
3. Leave `QUICK_RUN = True` and run the cells in order. The notebook downloads the Task09 archive (about 1.6 GB), checks CT and mask alignment, and trains for two epochs on four training scans with two validation scans.
4. Set `QUICK_RUN = False` and rerun from **Choose a run** for the 30-epoch baseline. To evaluate the internal holdout, first freeze your training choices, then set `EVALUATE_HOLDOUT = True` in the scoring section.
5. Run the final code cell to create a results ZIP and download it from Colab’s **Files** panel. Follow the [results guide](results/README.md) to publish the metrics and run settings.

The notebook installs pinned versions of MONAI and NiBabel and uses the Colab runtime’s CUDA-enabled PyTorch. [requirements.txt](requirements.txt) lists the direct notebook dependencies for reference. Each run records the software versions, GPU, seed, and scan IDs.

## Data and method

The Medical Segmentation Decathlon Task09 dataset contains 61 portal-venous CT scans from Memorial Sloan Kettering Cancer Center. The public archive provides 41 spleen masks and 20 challenge test scans with withheld labels. The full run splits the 41 labeled scans by scan ID into 25 training, 8 validation, and 8 internal holdout cases. The dataset is distributed under CC BY-SA 4.0. [MSD study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9287542/) · [Official data downloads](https://medicaldecathlon.com/dataaws/) · [Dataset license](https://medicaldecathlon.com/)

| Stage | Baseline |
| --- | --- |
| Preprocessing | RAS+ orientation, 1.5 × 1.5 × 2.0 mm spacing, and CT clipping to −100 to 250 HU |
| Training | 3D U-Net on 96 × 96 × 64 voxel patches with foreground and background sampling and Dice plus cross-entropy loss |
| Model selection | Highest mean whole-scan spleen Dice on the validation split |
| Inference | Overlapping windows with Gaussian blending, followed by nearest-neighbor resampling of the binary mask to the native CT grid |
| Evaluation | Per-scan foreground Dice and normalized surface Dice (NSD) at a 3 mm tolerance |

## Results and limitations

The 30-epoch Colab run selected the epoch-27 checkpoint with a mean validation Dice of **0.779** on eight scans. On the eight-scan internal holdout, that checkpoint achieved a mean **Dice of 0.720** and a mean **NSD at 3 mm of 0.484**. [Full results and per-scan scores](results/colab-baseline/README.md)

![Training loss and validation Dice across 30 epochs, with the selected checkpoint highlighted](results/colab-baseline/training-curves.png)

Dice measures volumetric overlap. NSD at 3 mm measures the fraction of predicted and reference surface area within the tolerance. Inspect low-scoring scans to distinguish a missed spleen, leakage into adjacent structures, and boundary errors. A small, single-center holdout measures performance within this dataset. Generalization across hospitals and acquisition protocols requires external validation. [MSD evaluation method](https://pmc.ncbi.nlm.nih.gov/articles/PMC9287542/) · [MONAI metric reference](https://monai.readthedocs.io/en/1.5.2/metrics.html#surface-dice)

## References

- Antonelli et al. *The Medical Segmentation Decathlon*. Nature Communications, 2022. [Paper](https://doi.org/10.1038/s41467-022-30695-9)
- Çiçek et al. *3D U-Net: Learning Dense Volumetric Segmentation from Sparse Annotation*. MICCAI, 2016. [Paper](https://arxiv.org/abs/1606.06650)
- Project MONAI. *3D spleen segmentation tutorial*. [Notebook and download checksum](https://colab.research.google.com/github/Project-MONAI/tutorials/blob/main/3d_segmentation/spleen_segmentation_3d.ipynb)
