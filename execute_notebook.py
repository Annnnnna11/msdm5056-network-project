from pathlib import Path
import os,io,contextlib,base64
import nbformat
p=Path(__file__).resolve().parent;os.chdir(p)
nb=nbformat.read('Project.ipynb',as_version=4);scope={'__name__':'__main__'};count=0
for cell in nb.cells:
 if cell.cell_type!='code':continue
 count+=1;buf=io.StringIO();code=cell.source.split('from IPython.display import display, Image')[0]
 with contextlib.redirect_stdout(buf):exec(compile(code,'Project.ipynb','exec'),scope)
 cell.execution_count=count;cell.outputs=[]
 if buf.getvalue():cell.outputs.append(nbformat.v4.new_output('stream',name='stdout',text=buf.getvalue()))
 if 'display(Image' in cell.source:
  import re
  file=re.search(r'OUT / "([^"]+)"',cell.source).group(1)
  cell.outputs.append(nbformat.v4.new_output('display_data',data={'image/png':base64.b64encode((p/'results'/file).read_bytes()).decode(),'text/plain':'<Figure>'},metadata={}))
 nbformat.write(nb,'Project.ipynb')
print('Executed',count,'cells without errors')
