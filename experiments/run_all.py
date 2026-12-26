import csv,sys,time,json,platform,tracemalloc,hashlib,importlib.metadata as md
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy.stats import kendalltau
from models.comparison import compare,scores,METHODS
from models.madm import score,IW,PW
from experiments.exp01 import main as reproduce
from experiments.validate_external import validate
from experiments.prepare_oscal import prepare

def load_paper():
    with (ROOT/'data/reproduction/paper_assets.csv').open() as f:
        assets=list(csv.DictReader(f))
    assert len({a['asset'] for a in assets})==len(assets)
    return [dict(asset=a['asset'],i=[float(a[k]) for k in 'NPDA'],p=[float(a[k]) for k in 'HLCM'],c=float(a['c10']),q=float(a['q']),cvss=[float(a['cvss'])]) for a in assets]

def ranked(rows,iw=IW,pw=PW):
    result=pd.DataFrame(compare(rows,iw,pw))
    result['rank']=result.groupby('method').risk.rank(ascending=False,method='min').astype(int)
    return result

def run():
    dest=ROOT/'results';dest.mkdir(exist_ok=True)
    cfg=json.loads((ROOT/'configs/experiment.json').read_text())
    prepare();reproduce()
    rows=load_paper()
    source=ROOT/'data/reproduction/paper_assets.csv'
    raw=pd.read_csv(source)
    eda=dict(source='ICISSP 2025 Tables 7–11; EXP01 transcription',sha256=hashlib.sha256(source.read_bytes()).hexdigest(),asset_groups=len(raw),inventory_devices=int(raw.quantity.sum()),missing_cells=int(raw.isna().sum().sum()),duplicate_rows=int(raw.duplicated().sum()),duplicate_asset_ids=int(raw.asset.duplicated().sum()),cvss_min=float(raw.cvss.min()),cvss_max=float(raw.cvss.max()),note='Published case, not independent ground truth')
    (dest/'paper_data_audit.json').write_text(json.dumps(eda,indent=2),encoding='utf-8')
    result=ranked(rows);result.to_csv(dest/'comparison_paper.csv',index=False)
    pivot=result.pivot(index='asset',columns='method',values='risk')
    pivot.corr(method='spearman').to_csv(dest/'spearman.csv')
    pivot.corr(method='kendall').to_csv(dest/'kendall.csv')
    # Reuse exactly the same weight perturbation for all methods in each draw.
    records=[]
    for seed in cfg['seeds']:
        rng=np.random.default_rng(seed)
        for draw in range(cfg['weight_draws_per_seed']):
            def perturb(w):
                weights=np.array(w)*rng.uniform(1-cfg['relative_weight_perturbation'],1+cfg['relative_weight_perturbation'],len(w))
                return weights/weights.sum()
            iw,pw=perturb(IW),perturb(PW)
            for r in ranked(rows,iw,pw).to_dict('records'):
                records.append(dict(seed=seed,draw=draw,impact_weights=';'.join(map(str,iw)),likelihood_weights=';'.join(map(str,pw)),**r))
    sens=pd.DataFrame(records);sens.to_csv(dest/'weight_sensitivity_raw.csv',index=False)
    base=result.set_index(['method','asset'])['rank']
    sens['original_rank']=[base.loc[(m,a)] for m,a in zip(sens.method,sens.asset)]
    sens['same_rank']=sens['rank']==sens['original_rank']
    summ=sens.groupby(['seed','method']).agg(rank_agreement=('same_rank','mean'),n=('same_rank','size')).reset_index()
    summ.to_csv(dest/'weight_sensitivity_summary.csv',index=False)
    # Diagnostic counterfactuals, NOT new observed datasets.
    diag=[]
    for a in rows:
        for m in ('SAW','WP','MADM-Mono'):
            prev=None
            for cv in np.linspace(0,10,21):
                r=score(a['i'],a['p'],[float(cv)],a['c'],a['q'],m)[-1]
                diag.append(dict(asset=a['asset'],method=m,cvss=cv,risk=r,violation=int(prev is not None and r<prev-1e-12),is_first=prev is None))
                prev=r
    d=pd.DataFrame(diag);d.to_csv(dest/'monotonicity_raw.csv',index=False)
    msum=d[~d.is_first].groupby('method').agg(violations=('violation','sum'),comparisons=('violation','size')).reset_index()
    msum.to_csv(dest/'monotonicity_summary.csv',index=False)
    pd.DataFrame([dict(asset=a['asset'],method=m,full=R,without_v=I*P) for a in rows for m in ('SAW','WP','MADM-Mono') for I,P,V,R in [score(a['i'],a['p'],a['cvss'],a['c'],a['q'],m)]]).to_csv(dest/'ablation.csv',index=False)
    times=[]
    for method in METHODS:
        scores(rows,method)
        for repeat in range(cfg['runtime_repeats']):
            t=time.perf_counter_ns();scores(rows,method);ms=(time.perf_counter_ns()-t)/1e6
            times.append(dict(method=method,repeat=repeat,ms=ms))
    tt=pd.DataFrame(times);tt.to_csv(dest/'runtime_raw.csv',index=False)
    rt=tt.groupby('method').ms.agg(['median','mean','min','max']).reset_index()
    mem=[]
    for method in METHODS:
        tracemalloc.start()
        try:
            scores(rows,method)
            _,peak=tracemalloc.get_traced_memory()
        finally:
            tracemalloc.stop()
        mem.append(dict(method=method,python_peak_bytes=peak))
    rt.merge(pd.DataFrame(mem),on='method').to_csv(dest/'runtime.csv',index=False)
    paths=sorted((ROOT/'data/external').glob('*.csv'))
    pd.DataFrame([dict(dataset=p.stem,status='BLOCKED' if validate(p) else 'REVIEW_REQUIRED',details='; '.join(validate(p)) or 'Provenance needs review; not scored') for p in paths]).to_csv(dest/'external_status.csv',index=False)
    meta=dict(python=sys.version,platform=platform.platform(),libs={x:md.version(x) for x in ('numpy','pandas','scipy','matplotlib')},config=cfg,published_case_datasets=3,full_original_madm_datasets=1,reduced_external_evaluated=2,traffic_evaluated=0)
    (dest/'run_manifest.json').write_text(json.dumps(meta,indent=2))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    def save(ax,name):
        ax.figure.tight_layout();ax.figure.savefig(dest/name,dpi=150);plt.close(ax.figure)
    ax=result.pivot(index='asset',columns='method',values='rank').plot.bar(figsize=(9,5));ax.set_ylabel('Rank (1 = highest risk)');ax.set_yticks([1,2,3]);save(ax,'ranking.png')
    for method in ('SAW','WP'):
        frame=pd.read_csv(dest/'exp01.csv');frame=frame[(frame.variant=='c10')&(frame.method==method)].set_index('asset')
        ax=frame[['reference','risk']].plot.bar(figsize=(8,4),rot=0);ax.set_ylabel('Risk score');save(ax,method+'_comparison.png')
    a=d[d.asset==rows[0]['asset']]
    ax=a.pivot(index='cvss',columns='method',values='risk').plot(marker='o',figsize=(8,4));ax.set_ylabel('Risk score');ax.set_xlabel('CVSS changed (diagnostic only)');save(ax,'monotonicity.png')
    catalog=pd.read_csv(ROOT/'data/processed/oscal_controls.csv')
    ax=catalog.groupby('family_id').size().sort_values().plot.barh(figsize=(8,6)); ax.set_xlabel('Base controls + enhancements');save(ax,'oscal_families.png')
    from experiments.transfer import run as transfer
    transfer()
    from experiments.make_report import build
    build()
    print('Completed full reproduction, 3 sensitivity seeds, diagnostics, reduced benchmark on 3 published cases, and OSCAL audit.')
if __name__=='__main__':run()
