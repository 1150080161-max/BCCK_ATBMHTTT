"""MADM paper reproduction and explicitly separate monotonic extension."""
from math import prod, isfinite
IW = (.30, .25, .30, .15)
PW = (.20, .30, .35, .15)

def score(i, p, cvss, c, q, method, iw=IW, pw=PW):
    if len(i) != 4 or len(p) != 4 or not cvss:
        raise ValueError("Missing criteria or vulnerability data")
    if not all(isfinite(x) and 0 <= x <= 1 for x in [*i, *p, c, q]):
        raise ValueError("Criteria, cruciality and ratio weight must be in [0,1]")
    if not all(isfinite(x) and 0 <= x <= 10 for x in cvss):
        raise ValueError("CVSS must be in [0,10]")
    for weights in (iw,pw):
        if len(weights)!=4 or any(not isfinite(w) or w<=0 for w in weights) or abs(sum(weights)-1)>1e-8:
            raise ValueError("Weights must be positive and sum to 1")
    if method == "SAW":
        agg = lambda x,w: sum(a*b for a,b in zip(x,w))
        v = sum(c*s/10 for s in cvss)
    elif method in ("WP", "MADM-Mono"):
        agg = lambda x,w: prod(a**b for a,b in zip(x,w))
        # Original WP is reproduced verbatim on the one-CVSS case.
        # Do not silently change it. The proposed variant is separate:
        # max severity is bounded and cannot decrease when severity increases.
        v = prod(c**(s/10) for s in cvss) if method=="WP" else c*max(cvss)/10
    else:
        raise ValueError("Unknown method")
    I,P,V = q*agg(i,iw), q*agg(p,pw), q*v
    return I,P,V,I*P*V
