# Initial study · reproducibility notes

[Source notices and attribution](../NOTICE.md) apply to these historical aggregates. The current release includes the full decision study at the [repository root](../README.md).

This archive contains author-created code and derived summaries for a fixed-output study. It includes no input logs, answer text, reconstructed vote rows, benchmark prompts, private participant records or model credentials. Obtain third-party data only if you are authorized to access and process the pinned releases for your purpose. This supplement grants no rights to redistribute those releases. No inference API, GPU or new model generation is needed.

## Check the supplied results without a network connection

Extract into a new directory. In the directory containing this README, run the following with Python 3.12 and assertions enabled.

~~~text
python verify_release.py
~~~

This checks the file and protocol digests, arithmetic in the 77 saved block records, aggregate endpoints, margin regrets, certificates and constructed examples. It does not reconstruct source votes. The complete source-dependent check below goes further. The archived statistics are in **archive/**. The full six-by-six matrix is intentionally absent.

For Figure 1, install Matplotlib and run the following from the same directory.

~~~text
python code/plot_figure.py archive/contrasts.csv Figure_1.pdf
~~~

The script uses Arial where installed, with DejaVu Sans as a fallback. Font and PDF renderer versions can affect layout. The original rendering used Matplotlib 3.11.2. The figure shows all nonconstant identification ranges in the two primary archives. Each line joins finite extrema, a diamond gives the realized value, and zero is marked with a dashed line. No population intervals are plotted.

## Independent theory checks

In a fresh copy of **code/**, install the dependencies in requirements.txt in an isolated Python 3.12 environment. Use a fresh copy for each new run, since completed evidence is protected against accidental overwrites. With the working directory set to **code/**, the following runs on CPU without any inputs or network access.

~~~text
python theory_check.py
~~~

The result is theory.json. Run this once in the copy used for the optional reconstruction as well. If it already exists there, keep it and proceed. The count checks cover all 297,200 feasible tables, all 7,570 labeled templates, 67 distinct summaries times 64 columns, the 20 assignment classes and direct permutations of four constructed examples. This does not imply a Cartesian scan of all tables, columns and templates.

## Optional source-dependent reconstruction

These steps download public research files. The two access programs have distinct scopes. JudgeBench JSON Lines records are decoded transiently to verify source keys, the ordered answers and reference alignment. Only signatures, categories and decision codes are persisted. RewardBench uses a data prefix with IDs, model metadata, numeric columns and task names. The text fields beyond that prefix are excluded. Only HEP Python score pairs and hashed IDs are retained. Keep all intermediate projections in protected storage. Do not redistribute the generated code/cache directory, rb_qualified.json, blocks.json, or individual decisions.

Use the pinned revisions and an empty working copy as above. The source programs require certificate-verified HTTPS. Never bypass certificate checks. If an upstream file becomes unavailable, use the supplied offline results and document the failure. Do not replace a judge, change the split, or interpret a failed fetch as a zero.

~~~text
cd code
python get_jb.py
python transport_rb.py
python ../verify_release.py --sources
python make_blocks_v2.py
python study.py
python crosscheck.py
python ../verify_release.py --reconstructed
~~~

Run theory_check.py once in the same code directory before the final verification. For an additional independent structural check after source acquisition, **verify_prefix.py** reads the same pinned numeric prefix through its recorded byte length, compares the recorded digest and validates the JSON shape against every retained HEP pair. The authors ran this check on the original projection. No source text is saved by this check.

**References and provenance**

* [JudgeBench](https://github.com/ScalerLab/JudgeBench/tree/e2c52c284e735e139b3daa61c206ee208f36c461/outputs) from Tan et al., [ICLR 2025](https://arxiv.org/abs/2410.12784). Source order, paths, byte counts and blob identifiers appear in code/sources.json. archive/jb_coverage.json provides independent digests of the bytes and frequencies of resolution codes. The first archived judgment is in display order. Relabel the second before comparison. The published overall leaderboard resolution is outside this analysis.
* [RewardBench evaluation scores](https://huggingface.co/datasets/allenai/reward-bench-results/tree/96302cc604e4f257dc526272c803c4eff27e3469/eval-set-scores) from Lambert et al., [Findings of NAACL 2025](https://doi.org/10.18653/v1/2025.findings-naacl.96). [Base database](https://huggingface.co/datasets/allenai/reward-bench) by Allen Institute for AI, available under [ODC-BY](https://opendatacommons.org/licenses/by/1-0/). The results repository is separate. See archive/rb_coverage2.json for the exact prefixes. A digest of a read prefix is not a whole-file digest.
* Both sources were accessed on 19 December 2026. Consult their current conditions before reuse. The respective dataset cards, output archives, underlying benchmarks and source software can have different terms.

**Programs and protocol**

The actual execution used CPython 3.12.12, NumPy 2.5.3 and SciPy 1.18.1 on a research CPU host with one thread per library. Requests was used for secure file acquisition. One HF numeric projection was transported over SSH from a machine with working TLS. Only the research host computed scientific outcomes. The exact optimization certificate is independent of the solver tolerances. Tiny floating-point differences can occur for changed library versions. To reproduce on Linux use one thread each for OMP, OpenBLAS and MKL. The study script passes the threads option to HiGHS through SciPy, which may issue a forwarding warning.

The internal plan and missing-ID correction are in protocol/. There was no external registration. issue.lock predates inspection of the vote rows. before_results.lock is a second timestamp for the corrected key procedure and original scoring code. The original scoring file in protocol/ is an inactive snapshot. study.py adds a missing math import, the two coverage-driven order checks, and a block checkpoint. The initial block program conflated null identifiers. Its three helper functions are imported through make_blocks.py, a compatibility module re-exporting the identical helpers from make_blocks_v2.py. Only the corrected block constructor is supplied for execution. The completed program digests and source signatures are supplied to prevent silent substitutions. The initial nested-score parser and an early failing enumeration assert were corrected before obtaining the reported results. The role rotation and all-binary completion checks in crosscheck.py were added after the primary evaluation.

**Reading the files**

* archive/selection.json gives counts in the order available, complete, full blocks and remaining eligible items. The reversal subset reuses 48 cases. The five-seat subset reuses the original archive. None of these are extra independent observations.
* archive/contrasts.csv gives one row per six-item block and condition. A denotes primary JudgeBench, B denotes RewardBench HEP Python, five denotes the five-seat extension, and sameF and sameR are the two presentations of common items. Block numbers start at zero within strata. Columns base, post, paired and twocov correspond to original variance, new variance, paired variance and twice the covariance. Suffixes U and P denote rules and the unsuffixed columns are P minus U. Divide all these numerators by den. A sign flag of one under bad means a strict decrease for the paired variance and a strict increase for the new-panel variance. opposite indicates the other strict reversal.
* g450 and d450 multiply post and paired differences by 450. loG, hiG, loD, hiD use the same scale. compatible counts labeled tables. The robustP probability and bound, realized and coin regret entries are exact fractions in unscaled units. Empty fields mean inapplicable. A zero is an actual zero.
* archive/summary.json gives block and whole-batch statistics. pp is the standard deviation change of the corresponding count divided by the number of items and multiplied by 100. Use this interpretation for base, post and paired only. twocov stores an auxiliary numerical transform with no standard deviation interpretation.
* archive/policies.json stores the histogram order, multiplicities, policy vectors, development objective and all evaluation sets. Worst and minimum changes take arbitrary replacement bits separately by block. The exact mixture and independent moment checks are in archive/crosscheck.json. Each role record gives index, two disagreement counts and batch contrasts G and D multiplied by 450. Completion extrema are separate by target.
* archive/theory.json and archive/enumeration.json give the synthetic checks and selected direct-enumeration comparisons in the order original, new and paired variance. archive/input_fingerprints.json permits local verification of private intermediates. The frozen archive contains no completed reanalysis of a different study.
