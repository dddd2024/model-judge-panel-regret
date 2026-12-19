# Data sources and reuse

## Scope of this release

This repository publishes study-specific analysis programs, reproducibility documentation and newly computed statistics. These include block summaries, uncertainty ranges, optimization results, sensitivity distributions and verification records. The data files do not contain the source answer pairs, judgments, prompts, individual model scores, model weights, ballot rows or per-item IDs. Source manifests retain file paths, registry names and digests to identify the inputs. All results are conditional on the specified archive versions and selection rules.

The code was prepared for this analysis with assistance from OpenAI Codex. External software is imported as dependencies. No upstream dataset or software license is assigned to the entire repository. The authors have not granted a separate blanket open-source or open-data license for the original material in this deposit. Applicable statutory rights, upstream terms and GitHub platform rights remain unaffected. Seek the appropriate permission before any reuse that requires it.

## Attribution

This work contains information from [RewardBench](https://huggingface.co/datasets/allenai/reward-bench/tree/168d848cdbbea9764fae4a544dc9ca1e6cca4931) and [RewardBench 2](https://huggingface.co/datasets/allenai/reward-bench-2/tree/7ff08853b0d5686e79b13fda8677024f566a104a), published by the Allen Institute for AI and made available under the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). The computations here use machine comparisons, with additional eligibility, assignment, aggregation and perturbation rules. The Precise IF comparisons are binary projections of an originally multi-answer task.

- [Lambert et al., RewardBench](https://doi.org/10.18653/v1/2025.findings-naacl.96) and the separate [score archive](https://huggingface.co/datasets/allenai/reward-bench-results/tree/96302cc604e4f257dc526272c803c4eff27e3469/eval-set-scores).
- [Malik et al., RewardBench 2](https://openreview.net/forum?id=fb0G86Dewb) and the separate [score archive](https://huggingface.co/datasets/allenai/reward-bench-2-results/tree/b19c7033e964187d12e74a43a07f2d727a3d37e5/eval-set-scores).
- [Tan et al., JudgeBench](https://arxiv.org/abs/2410.12784), [ScalerLab dataset card](https://huggingface.co/datasets/ScalerLab/JudgeBench) and [machine-judgment archive](https://github.com/ScalerLab/JudgeBench/tree/e2c52c284e735e139b3daa61c206ee208f36c461/outputs). The dataset card lists MIT. Check the separate terms for source tasks and model outputs.

The base database notices above do not confer additional rights over separate score logs or third-party content. Obtain source files independently where permitted. Keep reconstructed private input projections outside public version control. The aggregate statistics were computed by this project and do not constitute official benchmark scores. Source revisions are pinned in the manifests. Access dates and calculation receipts are included for provenance.
