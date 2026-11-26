# Colab baseline results

The 3D U-Net was trained for 30 epochs on a Tesla T4 with seed 42. The best mean validation Dice was **0.7791 at epoch 27** on eight scans. The checkpoint from that epoch was used to score the eight-scan internal holdout.

| Evaluation split | Scans | Mean Dice | Median Dice | Mean NSD at 3 mm | Median NSD at 3 mm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Internal holdout | 8 | 0.7195 | 0.7553 | 0.4838 | 0.4543 |

Holdout Dice ranged from 0.531 to 0.883. Predicted spleen volume exceeded the reference volume in seven of eight scans. That pattern suggests over-segmentation worth inspecting alongside the boundary scores.

- [Holdout scores by scan](internal_holdout_per_scan.csv)
- [Training loss and validation Dice by epoch](history.csv)
- [Run settings](settings.json) and [scan assignments](splits.json)

The Colab run also generated predictions for 20 official test scans. The public archive withholds their annotations, so the table reports the labeled internal holdout.
