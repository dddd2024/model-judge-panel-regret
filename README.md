# Model-judge panel regret

**Aggregate data and reproducible analysis · v1.0.0**

How often do error totals leave a benchmark designer without a provably optimal panel assignment? The programs compare workload-constrained majority panels under different levels of information. They separate worst-case regret across compatible vote tables from regret on the recorded table.

| Start here | Contents |
| --- | --- |
| [Aggregate estimates](archive/panel_stats.json) | Estimates by task, policy and sensitivity condition |
| [Block-level statistics](archive/frontiers.json) | Bounds, template weights, class counts and regrets |
| [Partition checks](archive/repartition.json) | Frequency of positive decision cost after regrouping |
| [Verification](verify.py) | Local consistency checks using the Python standard library |
| [Methods and input manifests](protocol/) | Selection, roles, version pins and timing |
| [Source terms and attribution](NOTICE.md) | Upstream credits and scope of release |

This release contains scientific code and aggregate results. It excludes original logs and texts, input judgments and reconstructed per-item data. The initial results and the follow-up use the same original evidence where possible. Repeating a partition or changing a roster does not add independent items. For the exact release use the v1.0.0 tag or the corresponding commit. Citation metadata are in [CITATION.cff](CITATION.cff).

**Attribution.** This work contains information from [RewardBench](https://huggingface.co/datasets/allenai/reward-bench) and [RewardBench 2](https://huggingface.co/datasets/allenai/reward-bench-2), made available under the [ODC Attribution License](https://opendatacommons.org/licenses/by/1-0/). We also use recorded evaluations from [JudgeBench](https://github.com/ScalerLab/JudgeBench/tree/e2c52c284e735e139b3daa61c206ee208f36c461/outputs). See [NOTICE.md](NOTICE.md) before any source-dependent reproduction.

## Offline verification

Extract to a new directory. Use Python 3.12 with assertions enabled. The following command reads only the release and uses the standard library.

~~~text
python verify.py
~~~

It checks file digests, calls the original archive verifier, verifies group summaries against saved block statistics, checks the two types of optimality bounds, the closed form for the matched lottery, numerical ranges over optima and the sensitivity summaries. These checks do not recover the omitted input data. The original protocol and analysis are preserved in original/. Its README refers to the initial single-figure version. For the current analysis use the top-level documentation, both figures and the follow-up archive.

Use Matplotlib 3.11.2 and NumPy to render the two current vector PDFs into an existing output directory. Arial was used for reference rendering, with a DejaVu Sans fallback elsewhere. The plotting scripts use the repository account for PDF creator attribution by default. The optional PANEL_PDF_AUTHOR environment variable controls the author metadata only.

~~~text
python code/figures.py archive .
~~~

**Figure 1.** Per-block regrets of a fixed class and a randomized class choice under the same oracle. Horizontal values are thousandths of squared errors and smaller values are preferable. Squares and circles encode the rules independently of color. The dashed divider separates two additional pool comparisons.

**Figure 2.** Empirical cumulative distributions over 1,000 partitions of the same used items in each original stratum. The original Python comparison lies on the other side of zero from the median. These are conditional design perturbations, with distinct axis ranges, not population intervals.

## Source provenance and conditions

The original source cards and references are also in original/README.md. Consult current upstream usage conditions before acquisition. Nothing in this archive licenses third-party outputs or authorizes distribution of generated intermediates.

- [JudgeBench](https://github.com/ScalerLab/JudgeBench/tree/e2c52c284e735e139b3daa61c206ee208f36c461/outputs), Tan et al., [ICLR 2025](https://arxiv.org/abs/2410.12784). GPT-4o response pairs, Arena-Hard judgments. The original extraction reads the upstream JSON transiently to check identities, ordering and references. It retains digests and decision codes without storing source answers or rationales.
- [RewardBench](https://huggingface.co/datasets/allenai/reward-bench), Allen Institute for AI, Lambert et al., [Findings of NAACL 2025](https://doi.org/10.18653/v1/2025.findings-naacl.96). [Versioned per-prompt scores](https://huggingface.co/datasets/allenai/reward-bench-results/tree/96302cc604e4f257dc526272c803c4eff27e3469/eval-set-scores) for HEP Python and PRM Math.
- [RewardBench 2](https://huggingface.co/datasets/allenai/reward-bench-2), Allen Institute for AI, Malik et al., [ICLR 2026](https://openreview.net/forum?id=fb0G86Dewb). [Versioned score files](https://huggingface.co/datasets/allenai/reward-bench-2-results/tree/b19c7033e964187d12e74a43a07f2d727a3d37e5/eval-set-scores) for Precise IF. Both base databases list [ODC-BY 1.0](https://opendatacommons.org/licenses/by/1-0/). The separate results repositories and their contents can have different conditions.
- Accessed 19 December 2026. The projection reads metadata, IDs, results, numeric arrays for mixed tasks and the subset labels, stopping before text. Only the selected targets are retained locally. The original and follow-up score receipts hash the exact read prefixes. A prefix digest is not a whole-file digest. The original Starling registry alias in the first archive is recorded. Five of seven template labels differ across versions. Matching names does not ensure matching checkpoints.

## Optional reconstruction

Run only if authorized to acquire the upstream inputs. Use an isolated Linux CPython 3.12.12 environment with NumPy 2.5.3, SciPy 1.18.1 and Requests 2.33.1. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to 1. Keep the work directory private. Preparation refuses to overwrite an existing working tree. Run the commands in order. Only the source retrieval steps need network access. They require certificate-verified HTTPS. A missing source is a failure, never a vote. Do not bypass certificate checks. If an external resource is unavailable, the supplied results remain available for offline verification.

~~~text
python prepare.py
cd work/prior
python get_jb.py
python transport_rb.py
python make_blocks_v2.py
cd ..
python project_scores.py
python ../compare.py
python rosters.py
python theory2.py
python decisions.py
python sensitivity.py
python tiecheck.py
python repartition.py
python ../compare.py --results
~~~

The original outcomes including the LP and primary comparison are reused from original/archive. Only the original input preparation is shown above for a fresh machine. On the research host the existing projections and blocks were reused directly, without rerunning earlier programs. Numeric prefix acquisition used a workstation with verified HTTPS, followed by SSH transfer of the restricted projection. Scientific computations were done on the research CPU host. Some HiGHS versions show a forwarding message for the thread limit. Exact recovery in audit_core.py checks lower and upper bounds. Floating-point optimizer choices on nonunique faces may differ across versions. A changed solution must still satisfy the constraints and bounds. compare.py is strict about the archived optimizer choices and tolerates only numerical roundoff in floating quantities.

Archive outputs are protected against accidental replacement. A fresh reproduction is intended to start with prepare.py. The directories work/prior/cache, work/projections, work/moments_cache and files containing scores, votes or regenerated blocks must remain private. They are not components of this supplement.

## Files and units

- protocol/ADDENDUM.md and design.lock document an internal follow-up. No external preregistration. The numerical endpoints of the original study were known. The alias correction, optimal-face tie check and the S13.1 positive-cost repartition diagnostic are described separately. The latter two are post hoc. The original protocol uses common class probabilities in the development problem. The two-action archive also uses margin-adapted block probabilities, as clarified in the article.
- protocol/sources2.json pins the data and results versions, the original roster and the common-name priority list. archive/coverage2.json records schema, digests, registry strings, templates and selected candidates. It excludes raw scores. archive/cohorts.json identifies strict-case counts, the jointly complete subsets and encoded unresolved categories. In unresolved, the two flags mean at least one draw and at least one other unresolved decision on that item.
- A is JudgeBench, B is HEP Python, C is PRM Math using the B roster. D1, D2 and D3 are Precise IF comparing the preferred answer to each alternative in turn, with D1 the designated comparison. E and F repeat PRM Math and Python using the D registry names. The suffix _shared fixes common cases for B and F, C and E, or all D alternatives. The suffix _cross fixes the common JudgeBench intersection. j5_9, j10_6 and j10_9 encode sixth original judge and incoming judge by S1 roster index. A is the 5,6 combination. In dev and held, even and odd block indices are defined within each source stratum.
- archive/frontiers.json holds aggregate block records. Tables are labeled binary matrices. Grams counts distinct shared-error signatures. Vectors counts distinct class-regret vectors. lo, hi, loG, hiG, paired450 and post450 are in units of 1/450 squared errors. Full lower and upper are exact, unscaled bounds. Support maps the class index to the primal weight. Dual weights for positive-cost blocks are checked during the run and not serialized. Each values pair gives observed and worst regret in unscaled squared errors. Keys ending in _2 use the restricted two-action oracle. All other keys use the informed comparator over all classes. Full means optimal randomized choice and pure means deterministic class choice. Lower index breaks pure class ties. An optimal class can contain many templates.
- archive/panel_stats.json includes group counts, means, maxima and medians, batch contrasts and SD differences in percentage points. Frozen and adaptive changes are relative to uniform labeled templates. The latter sees target original votes and is not a frozen transfer estimate. Original lists original variances at U, Q and Z. Gate uses the better of the fixed mixture and uniform, given original votes. Paired and post use P minus U. Common regret values apply to an entire batch when both the rule and informed comparator are restricted to one two-action probability.
- archive/tiecheck.json gives independent table checks and numerical ranges of mean recorded regret over optimal solutions. archive/theory2.json contains finite-slope, overlap and derangement certificates. archive/abstain.json gives mean and variance for each tally under the separate nondecision rule.
- archive/sens_*.json contains per-replication summaries and signed contrasts. Each partition uses keyed digest order within stratum. Only the first 100 of 1,000 partitions are used for two-action ambiguity. archive/repartition.json contains the later full-family common-minimizer diagnostic. Six fixed sets and two eligible sets each use 100 partitions. The new test stops when no common optimizer remains. Their counts are not independent observations.
- The release contains no upstream score files. Checksums cover exact bytes. Source rights and attribution details are recorded in NOTICE.md.
