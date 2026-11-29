"""Generate factual LaTeX tables from the measured results CSV; no synthetic numbers."""
from pathlib import Path
import csv, statistics, collections
root=Path(__file__).resolve().parent.parent
rows=list(csv.DictReader((root/'results/phase2_final/results.csv').open(newline='',encoding='utf-8')))
assert len(rows)==1350 and len({(r['case_id'],r['module'],r['run']) for r in rows})==1350
assert not any(r['status'].startswith('ERROR') for r in rows)
assert len(set(r['case_id'] for r in rows))==50
p=root/'docs/final_report_tables.tex'
with p.open('w',encoding='utf-8') as f:
 f.write('% Auto-generated from results/phase2_final/results.csv by tools/create_report_tables.py\n')
 f.write('\\begin{tabular}{lrrrr}\\toprule\n')
 f.write('Module & S (ms) & M (ms) & L (ms) & X (ms)\\\\\\midrule\n')
 for m in 'ABCDEFGHI':
  vals=[statistics.median(float(r['seconds'])*1000 for r in rows if r['module']==m and r['tier']==t) for t in 'SMLX']
  f.write(f'{m} & '+' & '.join(f'{v:.3f}' for v in vals)+'\\\\\n')
 f.write('\\bottomrule\\end{tabular}\n')
 (root/'docs/final_report_baselines.tex').write_text('% Auto-generated from same measured CSV\n',encoding='utf-8')
rows2=[]
for m in 'ABCEGH':
 rs=[r for r in rows if r['module']==m and r['baseline'] not in ('','None') and r['objective'] not in ('','None') and float(r['baseline'])>0]
 case_avg={}
 for r in rs:
  value=float(r['objective']); base=float(r['baseline'])
  improvement=100*(value-base)/base if m in 'AC' else 100*(base-value)/base
  case_avg.setdefault(r['case_id'],[]).append(improvement)
 med=statistics.median(statistics.mean(a) for a in case_avg.values())
 wins=sum(statistics.mean(a)>1e-8 for a in case_avg.values())
 rows2.append((m, f'{wins}/{len(case_avg)}',f'{med:.2f}\\%'))
with (root/'docs/final_report_baselines.tex').open('a',encoding='utf-8') as f:
 f.write('\\begin{tabular}{lrr}\\toprule\nModule & Cases outperforming baseline & Median improvement\\\\\\midrule\n')
 for row in rows2:f.write(' & '.join(row)+'\\\\\n')
 f.write('\\bottomrule\\end{tabular}\n')
print('Generated factual comparison tables in',p.parent)
