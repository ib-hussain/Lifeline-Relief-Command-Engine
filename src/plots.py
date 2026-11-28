"""Build labelled, reproducible performance plots from real benchmark CSV output."""
import argparse
import csv
from pathlib import Path
from statistics import median


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--csv', default='results/phase2/results.csv')
    p.add_argument('--out', default='results/phase2')
    args=p.parse_args()
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError as e:
        raise SystemExit('Install matplotlib: python -m pip install matplotlib') from e
    with Path(args.csv).open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
    clean=[r for r in rows if not r['status'].startswith('ERROR')]
    groups={}
    for r in clean: groups.setdefault((r['tier'],r['module']),[]).append(float(r['seconds']))
    tiers=['S','M','L','X']; mods=sorted({m for _,m in groups})
    dest=Path(args.out); dest.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(11,5))
    for module in mods:
        values=[median(groups[(tier,module)]) if (tier,module) in groups else float('nan') for tier in tiers]
        ax.plot(tiers, values,marker='o',label=f'Module {module}')
    ax.set_xlabel('Case tier (S, M, L, X)')
    ax.set_ylabel('Median algorithm execution time (seconds)')
    ax.set_title('LIFELINE: measured runtime by tier and module')
    ax.legend(ncol=3,fontsize=8)
    ax.grid(True,alpha=.25)
    fig.text(.5,.01,'Figure 1. Algorithm-only timings; input loading excluded; machine-dependent.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.035,1,1))
    fig.savefig(dest/'runtime_by_tier.png',dpi=160);plt.close(fig)
    groups={}
    for r in clean: groups.setdefault((r['tier'],r['module']),[]).append(int(r['peak_rss_bytes'])/1048576)
    fig,ax=plt.subplots(figsize=(11,5))
    for module in mods:
        values=[median(groups[(tier,module)]) if (tier,module) in groups else float('nan') for tier in tiers]
        ax.plot(tiers,values,marker='o',label=f'Module {module}')
    ax.set_xlabel('Case tier (S, M, L, X)')
    ax.set_ylabel('Median sampled process peak RSS (MiB)')
    ax.set_title('LIFELINE: measured process RSS by tier and module')
    ax.legend(ncol=3,fontsize=8); ax.grid(True,alpha=.25)
    fig.text(.5,.01,'Figure 2. Sampled process RSS; includes workbook loading and interpreter memory.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.035,1,1))
    fig.savefig(dest/'memory_by_tier.png',dpi=160);plt.close(fig)
    print('Wrote runtime_by_tier.png and memory_by_tier.png')

if __name__=='__main__':main()
