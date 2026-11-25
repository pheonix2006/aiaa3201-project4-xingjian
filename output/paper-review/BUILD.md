# Building the course paper

The English manuscript uses the CVPR 2026 LaTeX style from the [official author kit](https://github.com/cvpr-org/author-kit/tree/12909ae437f6dbc7435069cfdb4ca44c18e6a02f). The supplied cvpr.sty is the unmodified style from that revision.

Run pdflatex -halt-on-error paper.tex twice in this directory. TeX Live or MiKTeX with the standard CVPR dependencies and microtype is sufficient. The source archive contains paper.tex, generation.tex, discussion.tex, references.tex and all referenced figures from figs and paper-assets.

The three original experiment tables are in results/part1_four_methods_64_all, results/part2_full_sparse_clean_v1, and results/part3_geoquery_all_20261114 under the project root. The indoor budget diagnosis is in results/part2_re10k_budget_threshold_20261114. Later paired supervision, geometry and repeated-seed results are in evidence/peer. The additional Truck geometry run is tracked in evidence/truck.

The repository URL in the abstract identifies the current team repository. Its public release and Canvas submission require team authorization. The source archive is for manuscript editing and contains only the figure panels used in the paper.
