from pathlib import Path
import nbformat
p=Path(__file__).resolve().parent
src=(p/'analysis.py').read_text().split('# %% ')
nb=nbformat.v4.new_notebook()
nb.cells=[nbformat.v4.new_markdown_cell('''# MSDM 5056 Project: Football and Facebook

Complete published networks: Football (115 nodes, 613 edges) and Facebook combined (4,039 nodes, 88,234 edges). Sources and citations are in README.md and report.tex. Run all cells in order from this directory. Figures and numerical results are written to `results/`.

All shortest paths are evaluated exactly. Community detection uses the full Girvan–Newman hierarchy for Football and Louvain (resolution 1, seed 21365817) for Facebook. Random attacks use 50 trials; targeted attacks adapt to current degree after each deletion.''')]
images={'(a) Exact distributions':'distributions','(b.i) Full Girvan-Newman hierarchy':'football_communities','(b.ii) Facebook community aggregation':'facebook_communities','(c) Resilience, exact after every node removal':'resilience'}
for section in src:
 if not section.strip():continue
 title,code=section.split('\n',1)
 nb.cells.append(nbformat.v4.new_markdown_cell('## '+title))
 code=code.replace("ROOT = Path(__file__).resolve().parent if '__file__' in globals() else Path.cwd()","ROOT = Path.cwd()")
 if title in images:code+='\nfrom IPython.display import display, Image\ndisplay(Image(filename=str(OUT / "'+images[title]+'.png")))\n'
 nb.cells.append(nbformat.v4.new_code_cell(code))
nb.metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'}}
nbformat.write(nb,p/'Project.ipynb')
