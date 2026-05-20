# Reinforcement Learning Dataset Guide

This directory documents the public SWE-Swiss repair RL dataset and a small
inspection entrypoint for reproducing the existing-dataset training setup.

## Dataset

The released repair RL dataset is:

- Hugging Face: `SWE-Swiss/SWESwiss-Repair-RL-SWEGym-SWESmith-12K`
- Task: repair
- Sources: SWE-Gym and SWE-smith issues
- Prompt contents: oracle files that need a patch plus distractor files selected
  to make the repair task non-trivial

The dataset is intended for the RL stage after multi-task SFT. It does not
replace the Docker-based SWE environment needed for online reward execution.

## Inspect the Dataset

Create a lightweight environment:

```bash
python3 -m venv .venv-rl
source .venv-rl/bin/activate
pip install -r RL/requirements.txt
```

Preview the dataset schema and a few examples:

```bash
python RL/inspect_rl_dataset.py --rows 2
```

This command streams rows by default, so it can inspect examples without
downloading the full dataset. Pass `--download` only if you explicitly want a
local map-style dataset slice.

The current dataset schema includes `prompt`, `reward_model`, `extra_info`,
`data_source`, and `ability`. The `reward_model.ground_truth` payload contains
the SWE instance id, repository name, oracle patch, and original context needed
to connect rollouts to a repair verifier.

## Training Configuration Starting Point

The maintainers shared the following public RL recipe details in
`zhenyuhe00/SWE-Swiss#1`:

- `prompt_batch_size`: 128
- `rollouts_per_prompt`: 8
- `ppo_mini_batch_size`: 128
- `learning_rate`: `1e-6`, constant, with 10 warmup steps
- `max_prompt_length`: 65536
- `max_response_length`: 32768
- `kl_coef`: 0
- `clip_high`: 0.28
- dynamic batch size
- token-level policy gradient loss

For an existing-dataset run, start by wiring the Hugging Face dataset above into
your RL framework, then attach reward execution through the SWE-Gym/SWE-smith
Docker environment. The repository-level evaluation pipeline in
`evaluation/README.md` can be used after training to score generated patches.

## Boundary of This Guide

This guide covers the public dataset entrypoint and reproducibility parameters.
The full auto-generation pipeline for new repair tasks is a separate, larger
piece of work.
