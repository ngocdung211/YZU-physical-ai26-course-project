# V11 cup stacking | Reproduction notes

This supplement reports offline analyses. No simulation or training is needed to check the tables. Paths below are relative to the root of the supplement (the directory containing data/ and figures/). In GitHub use docs/v11-evidence/ as the working directory. For the [Recovery results CSV](v11-evidence/data/recovery_matched_s43.csv), see the distinction between counts and bounds below.

## Inputs and offline workflow

1. Download [rollout_results.tar.gz](https://huggingface.co/datasets/oniaaa/cup-stacking-eval-chung-hsi/resolve/63c129ccf9801eaf87f9bd5077104270ad28e6fc/rollout_results.tar.gz) without extracting it. The script checks its SHA-256. The public archive covers the four V11 inference configurations. It does not contain the recovery-only checkpoint sweep.
2. Use Python 3.9 or later. Run `python3 data/analysis.py rollout_results.tar.gz` for the tables. With matplotlib and numpy installed, run `python3 data/stages.py rollout_results.tar.gz` for stage rates and the two example timelines, and `python3 data/plot.py` for the recorded Scratch-40K learning curve and seed comparison. Create figures/ first if absent.
3. To regenerate joint.csv, save [V11 frame data](https://huggingface.co/datasets/DanielDo211/cup-stacking-v11-full/resolve/dc9b1862b09d2f54183c4f7cb75a82136256ab6f/data/chunk-000/file-000.parquet) as data/file-000.parquet, install duckdb, numpy and matplotlib, then run `python3 data/joint.py` before analysis.py. The first recorded frames yield 344 in-range starts from 417 episodes. Each index equals 4 times the y-bin plus the x-bin. The 192 occupied pairs are the basis for exploratory density bins. Marginal out-of-range performance remains unmeasured.
4. Check paired_te.csv against 300 matched starts and coverage_groups.csv against the selected TE policy. The observed row pools all nonzero density bins. Wilson intervals describe proportions without adjusting for seed clustering. Grasp rates use all trials and placement rates use trials reaching transport. Stage errors are the first unmet milestone among failed episodes.

## Recovery sweep | seed 43

The team recorded the following counts in cup-v11-recovery-equal-sweep-s43/OUTCOME.md on 29 December 2026. The CSV transcribes the summary. Raw episode files for this sweep are not bundled. The +20K results reuse the fixed-budget run.

| Additional updates | Training loss | Successes / 100 | Grasp failures | Placement failures |
|---|---|---|---|---|
| 5K | 0.082 | 38 | 32 | 20 |
| 10K | 0.071 | 44 | 20 | 25 |
| 15K | 0.068 | 77 | 16 | 4 |
| 20K | 0.068 | 40 | 51 | 7 |

The common base contains 109 V9 demonstrations. V11 adds 157 nominal variations and 151 recoveries. The matched recovery set adds 374 recoveries to V9 (483 total, 304,607 frames). The matched diversity set adds 262 nominal variations to V9 (371 total, 304,816 frames). See [data construction](https://github.com/ngocdung211/YZU-physical-ai26-course-project/blob/9eeed872c1bc517038f70464f6d2a86d7c2cbaa2/docs/report_outline.md). Training starts at V10 10K with a fresh optimizer, batch 4, learning rate 1e-5 and seed 42. Rollouts used the same 100 seed-43 starts, four environments, TE off, horizon 100, 60 Hz and 20 seconds. The peak was selected on these starts.

For margins a and b in 100 matched starts, each intersection is between max(0,a+b-100) and min(a,b). The cellwise bounds in transition_bounds.csv cannot be combined arbitrarily. possible_pairs.csv enumerates all 24 feasible binary tables and nominal two-sided exact McNemar tests using twice the smaller binomial tail. The largest p is below 0.000060. This is a sensitivity check with a post-selected checkpoint. It does not supply the observed matrix or an independent validation score.

To recover the observed matrix from the original logs, run `python3 data/pair_recovery.py PATH_15K.jsonl PATH_20K.jsonl` with adjacent .stages/stages.jsonl directories. It checks conditions, IDs, factors, instructions and margins. The source files are act-v11-recovery-equal-s43-015000_15k_h100_20261229-171231.jsonl and act-v11-ablation-recovery-equal-s43_20k_h100_20261228-054835.jsonl. Earlier files end in 5k_h100_20261229-153536.jsonl and 10k_h100_20261229-162300.jsonl.

## Released models

[Dataset and checkpoint revisions](https://github.com/ngocdung211/YZU-physical-ai26-course-project/blob/9eeed872c1bc517038f70464f6d2a86d7c2cbaa2/docs/cup_artifacts.md) and [training workflow](https://github.com/ngocdung211/YZU-physical-ai26-course-project/blob/9eeed872c1bc517038f70464f6d2a86d7c2cbaa2/WORKFLOW.md) describe the project setup. Use the [released ACT training configuration](https://huggingface.co/oniaaa/act-cup-stacking-v11-scratch-40k-te/tree/12b02454355b20f75a26f85d31d94cdb4ab02890) for the 40K batch-4 run. For the original evaluation procedure see scripts/eval_te_seeds.sh in the project repository. No rerun is required for the analyses above. Separate V9, V10, V12 and matched subset downloads are not verified.
