from pathlib import Path
import sys,csv,json
import numpy as np
from concurrent.futures import ProcessPoolExecutor
root=Path(__file__).resolve().parents[1]
def run(task):
 folder,pot=task;sys.path.insert(0,str(root/folder/'simulation'))
 import importlib.util
 spec=importlib.util.spec_from_file_location(folder.replace('-','_'),root/folder/'simulation'/'simulate.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 t,v,meta=m.transient(pot=pot);q=m.metrics(t,v,meta)
 return {'variant':folder,'pot_ohm':pot,**q}
if __name__=='__main__':
 tasks=[(m,pot) for m in ('01-ua741','02-tl071') for pot in (0,50000,100000)]
 with ProcessPoolExecutor(max_workers=4) as ex: results=list(ex.map(run,tasks))
 print(json.dumps(results,indent=2));out=root/'comparison';out.mkdir(exist_ok=True)
 with (out/'nominal-preflight.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
