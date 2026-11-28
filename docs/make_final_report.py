"""Build a grounded report PDF from measured Phase-II results.csv.

Only factual measurements present in the input CSV are reported. The report
identifies whether the experiments are sample or full-50-case scope.
"""
import argparse
import csv
import json
from pathlib import Path
from statistics import median
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, KeepTogether, PageBreak)

TITLES = {'A':'0/1 relief inventory', 'B':'Closure-aware routes',
          'C':'Rescue scheduling', 'D':'Emergency priority queue',
          'E':'Radio logs and coding', 'F':'Cable network',
          'G':'Matrix chains and drum cuts', 'H':'Hard planning',
          'I':'Nearest sites and checksums'}
THEORY = {'A':'O(nW) exact knapsack; ratio-greedy baseline',
          'B':'O((V+E) log V) Dijkstra; BFS for hops',
          'C':'O(n log n) greedy count and weighted DP',
          'D':'O(m log m) stable heap queue',
          'E':'O(N+P) KMP per pattern; O(ab) edit DP; Huffman O(N + sigma log sigma)',
          'F':'O(E log E) Kruskal/DSU',
          'G':'O(n^3) matrix chain, O(L^2) drum cutting',
          'H':'Exponential exact small TSP/cover; bounded DPLL; heuristics large',
          'I':'O(n log n) closest pair; Karatsuba ~O(d^1.585)'}


def build(csv_path, output):
    csv_path=Path(csv_path); output=Path(output)
    with csv_path.open(newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    if not rows: raise ValueError('No actual measurements found')
    meta_file=csv_path.parent/'environment.json'
    meta=json.loads(meta_file.read_text(encoding='utf-8')) if meta_file.exists() else {}
    caseids=sorted({r['case_id'] for r in rows}); sample=len(caseids)<50
    failures=[r for r in rows if r['status'].startswith('ERROR')]
    output.parent.mkdir(parents=True,exist_ok=True)
    doc=SimpleDocTemplate(str(output),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,
                          topMargin=18*mm,bottomMargin=17*mm)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='ReportTitle',parent=styles['Title'],fontSize=18,leading=21,spaceAfter=9))
    styles.add(ParagraphStyle(name='ReportSub',parent=styles['BodyText'],fontSize=9,leading=13,spaceAfter=7))
    styles.add(ParagraphStyle(name='TableSmall',parent=styles['BodyText'],fontSize=7,leading=9))
    story=[]
    def H(x): story.append(Spacer(1,5*mm));story.append(Paragraph(escape(x),styles['Heading2']))
    def P(x):story.append(Paragraph(x,styles['ReportSub']))
    def T(header,data,widths=None):
        content=[[Paragraph(escape(str(c)),styles['TableSmall']) for c in header]]
        content += [[Paragraph(escape(str(c)),styles['TableSmall']) for c in row] for row in data]
        table=Table(content,colWidths=widths,repeatRows=1,hAlign='LEFT')
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce4eb')),
                                   ('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.25,colors.grey),
                                   ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
                                   ('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        story.append(table)
    story.append(Paragraph('LIFELINE: Algorithmic Relief-Command Engine',styles['ReportTitle']))
    P('<b>Phase II implementation and experimental evaluation | Group 18, AI-B</b>')
    P('Saneed Ullah (23I-2568), Hasnat Ahmed (23I-2652), Ibrahim Hussain (23I-2626). '
      'Division of work is proposed in the handoff packages; actual Git contributions must reflect real work.')
    P('<b>Experiment scope:</b> '+ ('Cross-tier sample, NOT all 50 cases' if sample else 'All 50 cases') +
      f'; cases: {escape(", ".join(caseids))}; {len(rows)} per-module run records; '+
      f'{len(failures)} execution errors. Python: {escape(meta.get("python", "not recorded").splitlines()[0])}.')
    H('1. Objective and implementation')
    P('The Phase-I seed-18, 20-sheet workbook provides 50 synthetic case studies. We implement nine decision modules '
      'with input validation, independent decision functions, a campaign coordinator, and a deterministic logistics recommendation. '
      'The workbook is not edited. Road closure wave 0 is the default; each active road has directional travel cost '
      '<i>minutes + penalty(destination)</i>, whereas cable planning uses the separate cable field.')
    T(['Module','Decision algorithm / predicted complexity'],[(k+' - '+TITLES[k],THEORY[k]) for k in TITLES],[57*mm,117*mm])
    H('2. Correctness and verification')
    P('The test suite checks six stated tier-S optimality claims over all 20 small cases, with independent '
      'test instances for routing, interval compatibility, priority ties, KMP overlap, Huffman prefix-free codes, '
      'SAT infeasibility, ration selection, closest pair, and multiplication. Run '
      '<font face="Courier">python -m unittest discover -s tests_phase2 -p "test_*.py" -v</font> '
      'on the submission machine and record the actual result. This statement describes available test coverage, '
      'not a claim of successful tests on every platform.')
    H('3. Experiment methodology')
    P('Each case and module is timed with perf_counter_ns, excluding workbook loading. '
      'Memory is measured as the sampled process resident-set size (RSS) using psutil at roughly 10 ms intervals. '
      'Timing may be affected by Python tracing overhead, CPU load and memory management. '
      'The results CSV contains case, tier, scenario, module, repeat number, elapsed seconds, RSS bytes, '
      'status, objective and baseline where applicable. Repeats per case: '+str(meta.get('repeats','not recorded'))+'.')
    groups={}
    for r in rows:
        if r['status'].startswith('ERROR'):continue
        groups.setdefault((r['module'],r['tier']),[]).append(r)
    tiers=['S','M','L','X']
    table=[]
    for key in TITLES:
        row=[key]
        for tier in tiers:
            observations=groups.get((key,tier),[])
            row.append(f'{median(float(x["seconds"]) for x in observations):.6f}' if observations else '--')
        table.append(row)
    H('4. Observed runtime by tier')
    P('Table 2. Median measured algorithm execution time (seconds) for available cases/repeats. '
      'A dash indicates an unmeasured tier, not zero cost.')
    T(['Module','S (s)','M (s)','L (s)','X (s)'],table,[36*mm]+[34.5*mm]*4)
    for imgname,caption in [('runtime_by_tier.png','Figure 1. Actual runtime medians by module and tier.'),
                            ('memory_by_tier.png','Figure 2. Actual sampled process resident memory (RSS) (MiB).')]:
        path=csv_path.parent/imgname
        if path.is_file():
            story.append(Spacer(1,4*mm)); story.append(Image(str(path),width=168*mm,height=76*mm,kind='proportional'))
            P(escape(caption))
    H('5. Prediction-to-measurement interpretation')
    P('Prediction log: <font face="Courier">prediction_log.md</font>. Compare A with nW, C with n log n, '
      'G with n cubed, and E with log length. For compact module-I multiplication and constant-factor results, '
      'large asymptotic differences may not dominate small instances. Sparse graphs aid B and F. '
      'The evidence here is the measured table and plots, not invented speedup claims. '
      'Repeated measurements on the same hardware and greater case coverage are needed to estimate variability.')
    gaps={}
    for key in ('A','E','G','H'):
        obs=[r for r in rows if r['module']==key and r['gap_percent'] and not r['status'].startswith('ERROR')]
        if obs:gaps[key]=median(float(r['gap_percent']) for r in obs)
    if gaps:
        P('Median absolute percentage differences from selected baselines (not a universal optimality gap): '+
          ', '.join(f'Module {k}: {v:.2f}%' for k,v in gaps.items())+'. '
          'For H outside tier S the tour is a heuristic upper bound, not a certified optimum.')
    H('6. Integrated operational recommendation')
    P('The coordinator runs each algorithm on a common case and closure wave. It ranks the three specified '
      'reachable relief destinations by minimum current network cost, chooses exact knapsack cargo, '
      'exports compatible rescue windows and the urgency queue, and reports cable and feasibility plans. '
      'This is a <b>logistics-only</b> recommendation: the workbook contains no clinical triage weights '
      'for prioritising patients, and no daily value or storm multipliers. An unreachable target is explicitly marked.')
    H('7. Limitations, interpretation and next work')
    P('The 3-SAT solver uses a finite search budget; budget exhaustion is unknown, never UNSAT. '
      'On large tiers, nearest-neighbour plus 2-opt for the tour and greedy sensor cover return valid '
      'candidates without global optimality guarantees. Failing to find a cover of size k is NOT proof that none exists. '
      'The checksum rule builds the two factors from consecutive halves of crate_id-sorted serials; '
      'this interpretation is explicit because the course brief does not prescribe a split.')
    if failures:
        P('<b>Recorded errors:</b> '+escape('; '.join(f'{r["case_id"]}/{r["module"]}: {r["status"]}' for r in failures[:10])))
    P('For submission, run the full 50-case experiments where feasible, repeat on a specified machine, '
      'retain actual CSV/plots and environment metadata, verify the final ZIP, and ensure all teammates '
      'can explain and modify their code. Do not conflate sample observations with 50-case findings.')
    H('References')
    P('Course Project Phase I: LIFELINE, FAST-NUCES Islamabad, 2026 (problem definitions and data specification). '
      'Cormen, Leiserson, Rivest, Stein, <i>Introduction to Algorithms</i>, 4th ed., MIT Press, 2022 '
      '(standard algorithms and complexity analysis). GitHub Actions Python documentation '
      '(https://docs.github.com/en/actions/tutorials/build-and-test-code/python).')
    def number_page(canvas, document):
        canvas.saveState();canvas.setFont('Helvetica',8);canvas.setFillColor(colors.grey)
        canvas.drawRightString(A4[0]-18*mm,10*mm,f'Page {document.page}')
        canvas.restoreState()
    doc.build(story,onFirstPage=number_page,onLaterPages=number_page)
    print(f'Generated {output} from {len(rows)} actual measurements covering {len(caseids)} cases')


def main():
    p=argparse.ArgumentParser();p.add_argument('--results',required=True);p.add_argument('--out',required=True)
    args=p.parse_args();build(args.results,args.out)

if __name__=='__main__':main()
