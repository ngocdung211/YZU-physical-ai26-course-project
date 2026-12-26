# Cup stacking failure analysis | Diffusion Policy V2 (30K)

**The robot failed to pick up the blue cup in all 20 episodes. The median horizontal offset at the first gripper-close command was 14.21 cm.** Grasp alignment is the first issue to investigate. The root cause remains unconfirmed.

This diagnostic covers only the V2 checkpoint trained on script-v8 for 30,000 updates. It does not estimate performance on unseen scenes or compare V2 with V11 ACT.

## Evaluation

- Isaac Sim 5.1 on an NVIDIA L4, one environment, front and wrist cameras. Each evaluation seed from 42 through 61 contributed one completed episode. An interrupted attempt at seed 43 was excluded.
- The policy used two observations, predicted 64 actions and executed 16 before replanning. The episode limit was 20 seconds.
- The simulator registered success when the blue cup's root was within 2 cm of the pink cup's root on each horizontal axis and 8–10 cm above it. The check did not require stability after release.

## Failure classification

Each failed episode received one label for the earliest failure supported by video and trajectory data. In all 20, the gripper closed but the blue cup did not rise and travel with the arm. The largest rise after the first close command was **5.14 mm** relative to the cup height at 2 seconds.

| Primary failure | Episodes | Share of failures |
|---|---:|---:|
| Missed grasp | 20 | 100% |
| Slip during transport | 0 | 0% |
| Misaligned placement | 0 | 0% |
| Collapse after release | 0 | 0% |
| Timeout with no earlier confirmed failure | 0 | 0% |
| Insufficient evidence | 0 | 0% |

No episode reached stable transport, so these runs cannot assess placement or release reliability.

## Representative episodes

Times refer to video frames. The trajectory records the command time at 60 Hz, while the video samples at 20 fps.

| Seed | Video time (mm:ss.ss) | Observation |
|---:|---|---|
| 46 | 00:03.05–00:05.80 | The gripper closed 231.59 mm from the cup and moved away empty. Even its closest approach was 204.13 mm away. |
| 45 | 00:02.80–00:05.55 | The wrist camera showed the cup. The offset was 53.87 mm at closure and reached its minimum of 21.86 mm later, at 3.52 s. The cup rose only 1.11 mm. |
| 44 | 00:09.85–00:12.60 | The first close command came unusually late. The gripper still missed the cup by 138.07 mm. |

## What to check next

In 13 of 20 episodes, the first-close offset was at least 100 mm. In all 13, the cup's net horizontal displacement from 2 seconds to closure was under 1 mm. These cutoffs describe the sample and do not define a successful grasp.

First, check whether the approach point follows changes in cup position across scenes. Verify camera and joint-state alignment against the recorded cup coordinates. For close approaches like seed 45, compare gripper height and closure timing with the instant of minimum horizontal offset.

## Checking the numbers

The [episode table](episodes.csv) preserves the original numerical precision. Take the median of `close_xy_mm`, the XY distance between the finger midpoint and the blue cup's root immediately before the first negative gripper command. The result is 142.06 mm, or 14.21 cm rounded. Use `max_rise_after_close_mm` for the peak rise relative to the 2-second reference. Seed 42 comes from a prior recording with a summary log but no original episode JSONL. Seeds 43–61 come from the additional evaluation.
