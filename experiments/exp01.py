import csv, sys, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from models.madm import score
def main():
    with (ROOT/'data/reproduction/paper_assets.csv').open() as f: assets=list(csv.DictReader(f))
    out=[]
    for variant in ('c10','c7'):
        for method in ('SAW','WP'):
            group=[]
            for a in assets:
                I,P,V,R=score([float(a[k]) for k in 'NPDA'],[float(a[k]) for k in 'HLCM'],[float(a['cvss'])],float(a[variant]),float(a['q']),method)
                ref=float(a['ref_'+method])
                group.append(dict(variant=variant,method=method,asset=a['asset'],impact=I,likelihood=P,vulnerability=V,risk=R,reference=ref,error=abs(R-ref)))
            for rank,r in enumerate(sorted(group,key=lambda x:-x['risk']),1): r['rank']=rank
            out.extend(group)
            print(variant,method,'MAE',sum(r['error'] for r in group)/len(group),'ranking',[r['rank'] for r in group])
    with (ROOT/'results/exp01.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
if __name__=='__main__':main()
