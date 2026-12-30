Additional Cup Stacking Demonstrations
Method
Collected demonstrations in Isaac Lab on Glows.ai using the v10b scripted teacher, with nominal stacking and three recovery scenarios. Only successful demonstrations were exported.
Scenario	Seed	Attempts	Saved episodes
Normal	6225	100	89
Miss pilot	6226	8	7
Miss recovery	6227	50	40
Slip recovery	6228	50	40
Placement recovery	6229	50	38
Total		258	214
Dataset
The 214 additional demonstrations (140,831 frames) were merged with the team's V11 dataset (417 episodes), resulting in 631 episodes and 445,557 frames at 60 FPS.
- Dataset: https://huggingface.co/datasets/kenpai/cup-stacking-v12
- Dataset revision: 042928520958ebddfd5e0a900503bb48efb500f7
- Source V11 revision: dc9b1862b09d2f54183c4f7cb75a82136256ab6f
- Merge provenance: [merge_manifest.json](merge_manifest.json)
This is a separate dataset from the team's other V12 experiment.
Verification
- All three team_v1 coverage checks passed.
- Numeric audit (assisted by ChatGPT): no missing or non-finite numeric values, no exact duplicate action/state trajectories, and consistent episode/frame indices across the merged dataset.
- The 214 additional episodes ended with a median horizontal cup-center distance of 6.6 mm and a maximum of 22.5 mm.
- Front-camera frames from four sampled episodes showed stacked cups near the end.
ACT training and preliminary evaluation
The best Kenpai V12 configuration in this five-episode test stacked the cups twice. The V11 reference succeeded on all five starts. These runs used the 631-episode Kenpai V12 dataset for V12 training, distinct from the team's 617-episode V12 release.
Training setup and artifacts
- Kenpai V12 training data includes 89 new nominal demonstrations and 125 new recovery demonstrations alongside V11.
- ACT V12 40K weights and processors at model revision 00d4e2af35b39ce38db450f093ebedeb9ea83733. The 20K run used a local intermediate checkpoint.
- Training configuration used an ImageNet-pretrained ResNet-18 backbone, 40,000 updates, batch size 4, seed 42, four data workers and a learning rate of 1e-5 for both the backbone and policy head. ACT predicted 100 actions per chunk. Training saved a checkpoint every 5,000 updates.
- V11 reference with temporal ensembling used the team's 417-episode dataset.
Rollout results
Each configuration ran five episodes with seed 42 and one environment. The table shows the first unmet milestone for each failed episode, in rollout order. These are local runs, separate from the team's [300-episode evaluation](../cup_artifacts.md).
Checkpoint	Temporal ensembling	0	1	2	3	4	Successful stacks
V11 40K	On	Success	Success	Success	Success	Success	5/5 (100%)
Kenpai V12 20K	On	Approach	Placement	Approach	Approach	Approach	0/5 (0%)
Kenpai V12 40K	Off	Approach	Grasp	Approach	Placement	Success	1/5 (20%)
Kenpai V12 40K	On	Approach	Success	Success	Approach	Approach	2/5 (40%)
To repeat the 40K evaluation, download the linked checkpoint into a local directory and pass it to [rollout.py](../../scripts/rollout.py) with --policy_checkpoint_path. Use --task=eval/cup_stacking_eval.py, --policy_type=lerobot-act, --device=cuda, --enable_cameras, --eval_rounds=5, --num_envs=1, --seed=42 and --cup-stages. The 20K run also used --headless.

With temporal ensembling (TE) off, the policy executed 100 actions before predicting again. For TE, copy the checkpoint, set temporal_ensemble_coeff to 0.01 and n_action_steps to 1 in the copy's config.json, and omit the action-horizon override. This uses the same weights and combines overlapping predictions at every step.
Failure analysis and limitations
Across the 12 failed V12 rollouts, [stage diagnostics](../../packages/simulator/src/simulator/utils/stage_diagnostics.py) identified approach as the first unmet milestone 9 times (75%), placement twice and grasp once. Approach is the first stage to inspect in the saved trajectories. The stage label alone cannot explain why the policy missed the cup.

At 40K, enabling TE changed episodes 1 and 2 from failures to successes, while episode 4 changed from success to failure. The net difference was one successful stack. Five starts from one seed are too few to establish a reliable TE effect or attribute the gap with V11 to the additional demonstrations. A stronger comparison would evaluate both policies on the same starts across multiple seeds and test nominal and recovery additions separately.
