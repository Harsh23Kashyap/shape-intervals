"""Save equal-size row and geometry partitions without fitting or inspecting outcomes."""
from pathlib import Path
from collections import Counter
import hashlib,json,random
R=Path(__file__).resolve().parent
p=R/'SPLITS.json';assert not p.exists();data=json.loads((R/'data.json').read_text());rows=data['rows'];groups=sorted({r['x'][0] for r in rows});assert len(groups)==12 and set(Counter(r['x'][0] for r in rows).values())=={64};runs=[]
for seed in range(20261216,20261226):
 for mode in ['row','geometry']:
  rng=random.Random(seed if mode=='row' else seed^0xC0712018)
  if mode=='row':
   order=list(range(768));rng.shuffle(order);parts={'train':order[:448],'calibration':order[448:576],'test':order[576:]}
  else:
   order=groups[:];rng.shuffle(order);group_parts={'train':order[:7],'calibration':order[7:9],'test':order[9:]};parts={name:[i for i,r in enumerate(rows) if r['x'][0] in chosen] for name,chosen in group_parts.items()}
  assert [len(parts[k]) for k in ['train','calibration','test']]==[448,128,192]
  assert set(parts['train'])|set(parts['calibration'])|set(parts['test'])==set(range(768))
  assert len(set().union(*(set(v) for v in parts.values())))==sum(map(len,parts.values()))
  gp={name:sorted({rows[i]['x'][0] for i in indices}) for name,indices in parts.items()}
  if mode=='geometry':assert all(not(set(gp[a])&set(gp[b])) for a,b in [('train','calibration'),('train','test'),('calibration','test')])
  runs.append({'id':f'{seed}-{mode}','seed':seed,'mode':mode,'indices':parts,'compactness_groups':gp})
result={'source_data_sha256':hashlib.sha256((R/'data.json').read_bytes()).hexdigest(),'master_scope':'10seeds×2splitmodes; same fixed simulated dataset, not independent populations','seeds':list(range(20261216,20261226)),'row_seed':'seed','geometry_seed':'seed XOR0xC0712018','runs':runs,'model_fits_or_calibration_outcomes_computed':False}
p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'prepared_runs':20,'rows_per_partition':[448,128,192],'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'outcomes_used':False}))
