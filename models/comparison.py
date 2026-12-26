"""Exploratory rank comparisons, NOT replicas of fuzzy-AHP or LDF-MARCOS papers."""
import numpy as np
from models.madm import score, IW, PW
METHODS = ("SAW","WP","MADM-Mono","Traditional","AHP_adapted","MARCOS_adapted")

def scores(rows, method, iw=IW, pw=PW):
    if not rows: raise ValueError("Empty asset matrix")
    if method in ("SAW","WP","MADM-Mono"):
        return np.array([score(a["i"],a["p"],a["cvss"],a["c"],a["q"],method,iw,pw)[-1] for a in rows])
    if method=="Traditional":
        return np.array([sum(v*w for v,w in zip(a["i"],iw))*sum(v*w for v,w in zip(a["p"],pw)) for a in rows])
    # Same source inputs. Four benefit-oriented dimensions (higher = higher priority).
    # Group weights equal by design, not obtained from expert judgments.
    x=np.array([[sum(v*w for v,w in zip(a["i"],iw)),sum(v*w for v,w in zip(a["p"],pw)),a["c"]*max(a["cvss"])/10,a["q"]] for a in rows])
    w=np.full(4,.25)
    if method=="AHP_adapted":
        pair=w[:,None]/w[None,:]
        priorities=(pair/pair.sum(axis=0)).mean(axis=1)
        # Direct-rating alternative priorities, not elicited comparisons.
        sums=x.sum(axis=0)
        norm=np.divide(x,sums,out=np.zeros_like(x),where=sums>0)
        return norm@priorities
    if method=="MARCOS_adapted":
        ideal=x.max(axis=0)
        norm=np.divide(x,ideal,out=np.zeros_like(x),where=ideal>0)
        s=norm@w
        # Anti-ideal is a synthetic reference of columnwise minima, not a real asset.
        anti=(np.divide(x.min(axis=0),ideal,out=np.zeros_like(ideal),where=ideal>0)@w)
        best=(ideal>0)@w
        if anti<=0 or best<=0:
            raise ValueError("MARCOS anti-ideal undefined for this matrix")
        km=s/anti; kp=s/best
        with np.errstate(divide="ignore",invalid="ignore"):
            total=km+kp
            fm=np.divide(kp,total,out=np.zeros_like(kp),where=total>0)
            fp=np.divide(km,total,out=np.zeros_like(km),where=total>0)
            return np.divide(total,1+(1-fm)/fm+(1-fp)/fp,out=np.zeros_like(total),where=total>0)
    raise ValueError("Unknown method")

def compare(rows,iw=IW,pw=PW):
    return [dict(asset=a["asset"],method=m,risk=float(v)) for m in METHODS for a,v in zip(rows,scores(rows,m,iw,pw))]
