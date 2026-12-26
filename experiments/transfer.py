"""Separate reduced-input benchmark on three published case matrices.

No missing original MADM field is imputed. I and P are aggregate quantities;
c is a fixed experimental parameter, not observed cruciality. q is omitted.
Reference scores are published model outputs rather than real-world truth.
"""
from pathlib import Path
import sys,hashlib,json,itertools,time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from scipy.stats import spearmanr,kendalltau
from models.madm import IW,PW

METHODS=("Traditional","SAW_reduced","WP_reduced","MADM-Mono_reduced","AHP_reduced","MARCOS_reduced")
SCENARIOS=(.25,.5,.75)
DATA=ROOT/"data/published"
OUT=ROOT/"results"

def sha256(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def datasets():
    original=ROOT/"data/reproduction/paper_assets.csv"
    p=pd.read_csv(original)
    pframe=pd.DataFrame({
      "source_id":p.asset,
      "impact":p[list("NPDA")].to_numpy()@np.array(IW),
      "likelihood":p[list("HLCM")].to_numpy()@np.array(PW),
      "vulnerability":p.cvss/10,
      "reference_risk":p.ref_WP,
    })
    yield "waqdan2025",pframe,dict(doi="10.5220/0013081700003899",source="ICISSP 2025 Table 8–11",data_type="published case",vulnerability_kind="CVSS",raw_sha256=sha256(original),reference_formula="published WP risk, full framework; SAW has same rank",rows=len(pframe),normalization="weighted mean of four I and four P criteria, CVSS/10",duplicate_value_rows=int(pframe[["impact","likelihood","vulnerability"]].duplicated().sum()))
    sources=json.loads((DATA/"sources.json").read_text())
    for name,s in sources.items():
        path=DATA/s["file"]
        raw=pd.read_csv(path)
        needed=["source_id","impact","likelihood","vulnerability","reference_risk"]
        if list(raw.columns)!=needed or len(raw)!=s["rows"]: raise ValueError(name+" schema or row count")
        if raw.isna().any().any() or raw.source_id.duplicated().any(): raise ValueError(name+" missing or duplicate source ID")
        for col in needed[1:]:
            if not np.isfinite(raw[col]).all() or (raw[col]<0).any(): raise ValueError(name+" invalid numeric field")
        ref=raw.impact*raw.likelihood
        if name=="huda2024": ref*=raw.vulnerability
        if not np.allclose(ref,raw.reference_risk): raise ValueError(name+" source reference products inconsistent")
        frame=raw.copy()
        for col in needed[1:4]:
            d=s[col+"_divisor"]
            if (frame[col]>d).any(): raise ValueError(name+" value exceeds normalization bound")
            frame[col]=frame[col]/d
        yield name,frame,dict(**s,raw_sha256=sha256(path),normalization="divide I/P/V by documented experimental divisors",duplicate_value_rows=int(raw[["impact","likelihood","vulnerability"]].duplicated().sum()))

def score(frame,method,c=.5,weights=(1/3,1/3,1/3)):
    x=frame[["impact","likelihood","vulnerability"]].to_numpy(float)
    if not len(x) or not np.isfinite(x).all() or (x<0).any() or (x>1).any(): raise ValueError("Invalid normalized matrix")
    if not 0<c<1: raise ValueError("c must be a fixed experimental scalar in (0,1)")
    i,p,v=x.T
    if method=="Traditional": return i*p
    if method in ("SAW_reduced","MADM-Mono_reduced"): return i*p*c*v
    if method=="WP_reduced": return i*p*(c**v)
    w=np.array(weights,float)
    if w.shape!=(3,) or not np.isfinite(w).all() or (w<=0).any() or abs(w.sum()-1)>1e-8: raise ValueError("Invalid weights")
    if method=="AHP_reduced":
        # Consistent pairwise ratios from equal weights; direct rating normalization.
        matrix=w[:,None]/w[None,:]
        pri=(matrix/matrix.sum(axis=0)).mean(axis=1)
        sums=x.sum(axis=0)
        return np.divide(x,sums,out=np.zeros_like(x),where=sums>0)@pri
    if method=="MARCOS_reduced":
        ideal=x.max(axis=0)
        normalized=np.divide(x,ideal,out=np.zeros_like(x),where=ideal>0)
        a=np.divide(x.min(axis=0),ideal,out=np.zeros_like(ideal),where=ideal>0)@w
        b=(ideal>0)@w
        if a<=0 or b<=0: raise ValueError("Undefined anti-ideal")
        weighted=normalized@w; km=weighted/a; kp=weighted/b; total=km+kp
        fm=np.divide(kp,total,out=np.ones_like(kp),where=total>0)
        fp=np.divide(km,total,out=np.ones_like(km),where=total>0)
        return total/(1+(1-fm)/fm+(1-fp)/fp)
    raise ValueError(method)

def rank(values):
    # Avoid floating-point tie artefacts; normalized/relative scores compared to 12 decimals.
    return pd.Series(np.round(values,12)).rank(ascending=False,method="average").to_numpy()

def pair_stats(ref,values):
    a=np.asarray(ref);b=np.asarray(values)
    counts=dict(concordant=0,discordant=0,tied_prediction=0,tied_reference=0)
    for i,j in itertools.combinations(range(len(a)),2):
        r=np.sign(round(float(a[i]-a[j]),12));s=np.sign(round(float(b[i]-b[j]),12))
        if r==0: counts["tied_reference"]+=1
        elif s==0: counts["tied_prediction"]+=1
        elif r==s: counts["concordant"]+=1
        else: counts["discordant"]+=1
    return counts

def run():
    OUT.mkdir(exist_ok=True)
    all_scores=[]; summaries=[]; diagnostics=[]; audit=[]; normalized=[]; runtime=[]; eda=[]
    for dataset,frame,meta in datasets():
        audit.append(dict(dataset=dataset,**meta))
        eda.append(dict(dataset=dataset,n=len(frame),missing_cells=int(frame.isna().sum().sum()),duplicate_source_ids=int(frame.source_id.duplicated().sum()),same_score_tuple_rows=int(frame[['impact','likelihood','vulnerability']].duplicated().sum()),impact_min=float(frame.impact.min()),impact_max=float(frame.impact.max()),likelihood_min=float(frame.likelihood.min()),likelihood_max=float(frame.likelihood.max()),severity_min=float(frame.vulnerability.min()),severity_max=float(frame.vulnerability.max())))
        normalized.extend(dict(dataset=dataset,**r) for r in frame.to_dict("records"))
        ref=frame.reference_risk.to_numpy(float);rr=rank(ref)
        for c in SCENARIOS:
            for method in METHODS:
                values=score(frame,method,c)
                pred=rank(values)
                pairs=pair_stats(ref,values)
                summary=dict(dataset=dataset,method=method,c=c,n=len(frame),
                    spearman=float(spearmanr(rr,pred).statistic),kendall_tau_b=float(kendalltau(rr,pred).statistic),
                    exact_average_rank_agreement=float(np.mean(rr==pred)),**pairs)
                summaries.append(summary)
                for j,id in enumerate(frame.source_id):
                    all_scores.append(dict(dataset=dataset,source_id=id,c=c,method=method,score=values[j],rank=pred[j],reference_risk=ref[j],reference_rank=rr[j]))
                if c==.5:
                    for rep in range(100):
                        t=time.perf_counter_ns();score(frame,method,c)
                        runtime.append(dict(dataset=dataset,method=method,repeat=rep,ms=(time.perf_counter_ns()-t)/1e6))
            for idx,r in frame.iterrows():
                grid=np.linspace(0,1,21)
                changed=pd.DataFrame({"impact":r.impact,"likelihood":r.likelihood,"vulnerability":grid})
                for method in ("SAW_reduced","WP_reduced","MADM-Mono_reduced"):
                    values=score(changed,method,c)
                    for step,v in enumerate(values):
                        diagnostics.append(dict(dataset=dataset,source_id=r.source_id,c=c,method=method,severity=grid[step],score=v,is_first=step==0,violation=int(step>0 and v<values[step-1]-1e-12)))
    pd.DataFrame(eda).to_csv(OUT/'transfer_data_quality.csv',index=False)
    pd.DataFrame(normalized).to_csv(OUT/"transfer_normalized.csv",index=False)
    pd.DataFrame(all_scores).to_csv(OUT/"transfer_scores.csv",index=False)
    summary=pd.DataFrame(summaries)
    summary.to_csv(OUT/"transfer_rank_summary.csv",index=False)
    diag=pd.DataFrame(diagnostics);diag.to_csv(OUT/"transfer_monotonicity_raw.csv",index=False)
    diag[~diag.is_first].groupby(["dataset","c","method"]).agg(violations=("violation","sum"),comparisons=("violation","size")).reset_index().to_csv(OUT/"transfer_monotonicity_summary.csv",index=False)
    rt=pd.DataFrame(runtime);rt.to_csv(OUT/"transfer_runtime_raw.csv",index=False)
    rt.groupby(["dataset","method"]).ms.agg(["median","mean","min","max"]).reset_index().to_csv(OUT/"transfer_runtime.csv",index=False)
    (OUT/"transfer_manifest.json").write_text(json.dumps(dict(datasets=audit,transfer_cases=len(audit),cases_with_full_original_MADM_fields=1,experimental_c=list(SCENARIOS),q="omitted in reduced benchmark; not imputed",reference="author-calculated reference ranks, not empirical ground truth"),indent=2,ensure_ascii=False),encoding="utf-8")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    frame=pd.DataFrame(normalized)
    fig,axes=plt.subplots(1,3,figsize=(10,4),sharey=True)
    for ax,(name,group) in zip(axes,frame.groupby('dataset',sort=False)):
        ax.boxplot([group.impact,group.likelihood,group.vulnerability],tick_labels=['I','P','V'])
        ax.set_title(f'{name} (n={len(group)})',fontsize=10)
        ax.set_ylim(0,1.05)
    axes[0].set_ylabel('Normalized input (0 to 1)')
    fig.suptitle('Published case matrices — not pooled');fig.tight_layout();fig.savefig(OUT/'transfer_eda.png',dpi=150);plt.close(fig)
    view=summary[summary.c==.5].pivot(index="dataset",columns="method",values="kendall_tau_b")
    ax=view.plot.bar(figsize=(11,5));ax.set_ylabel("Kendall tau-b vs published rank");ax.set_xlabel("");ax.set_ylim(-1,1.05);ax.axhline(0,color="gray",linewidth=.8);ax.legend(fontsize=8,loc="lower left");ax.figure.tight_layout();ax.figure.savefig(OUT/"transfer_rank.png",dpi=150);plt.close(ax.figure)
    view=pd.read_csv(OUT/"transfer_monotonicity_summary.csv");view=view[view.c==.5].copy();view["rate"]=view.violations/view.comparisons*100
    ax=view.pivot(index="dataset",columns="method",values="rate").plot.bar(figsize=(9,4))
    ax.set_ylabel("Monotonicity violations (%)");ax.set_xlabel("");ax.set_ylim(0,105);ax.figure.tight_layout();ax.figure.savefig(OUT/"transfer_monotonicity.png",dpi=150);plt.close(ax.figure)
    print("Reduced benchmark:",len(audit),"published case matrices;",sum(x["rows"] for x in audit),"rows. Full source reproduction remains 1 case.")
if __name__=="__main__": run()
