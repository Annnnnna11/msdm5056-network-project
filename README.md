# MSDM 5056 Project — Football and Facebook

## Deliverables
- report.pdf: six-page English report using the official Springer LNCS class (v2.25).
- report.tex: editable report source; llncs.cls is the official class.
- Project.ipynb: executed notebook with all analysis and figures.
- analysis.py: standalone equivalent computation.
- results/: vector PDF and PNG figures, summary.json, exact distributions, CSV memberships, GraphML community aggregate, and full attack curves.

## Sources
- Football metadata: https://websites.umich.edu/~mejn/netdata/
- Football archive: https://websites.umich.edu/~mejn/netdata/football.zip
- Facebook metadata: https://snap.stanford.edu/data/ego-Facebook.html
- Facebook file: https://snap.stanford.edu/data/facebook_combined.txt.gz
- LNCS template landing page: https://link.springer.com/series/558/information-for-authors-and-editors
- Official template archive: template/lncs-official.zip (downloaded 1 December 2026).

Football represents games between Division IA college teams during the autumn 2000 regular season. Facebook represents the friendship structure in ten combined anonymized ego networks collected from survey participants. The full published datasets are retained: 115 nodes / 613 edges and 4,039 nodes / 88,234 edges. Both are connected simple undirected graphs.

## Reproduce
From this directory:
```
.venv/bin/python analysis.py
.venv/bin/python execute_notebook.py
pdflatex -interaction=nonstopmode -halt-on-error report.tex
pdflatex -interaction=nonstopmode -halt-on-error report.tex
```
For a new environment, create a Python 3.12 virtual environment and install requirements.txt. Run `python download_data.py` to download the original data. Select that Python environment when opening Project.ipynb. The notebook can be run top to bottom from this directory. execute_notebook.py executes the same cells sequentially and records stdout and inline figures.

## Choices
- Exact shortest-distance distributions over distinct unordered pairs; mean local clustering over all nodes.
- Football: complete Girvan–Newman hierarchy, maximum original-graph modularity; compare conference labels via adjusted Rand index.
- Facebook: Louvain, resolution 1, seed 21365817; aggregate all community links. Area, border width, and edge width scale linearly with their stated counts.
- Random attack: 50 independent uniform permutations, mean and sample SD.
- Targeted attack: highest current degree, updated after every deletion; smallest original ID breaks ties.
- Largest component divided by original N, evaluated after every deletion using reverse union-find; selected checkpoints cross-checked with NetworkX connected components.

The author field is currently the course-project label, ready to be replaced with the student's submission details.
