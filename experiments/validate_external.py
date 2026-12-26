"""Fail closed on absent/unreviewed contextual data, never infer context from traffic labels."""
import csv, hashlib, json, math, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FIELDS="asset_id asset_name quantity total_devices N P D A H L C M cvss_scores cruciality inventory_source impact_source likelihood_source vulnerability_source cruciality_source".split()
def validate(path):
    with path.open(encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not set(FIELDS)<=set(reader.fieldnames or []): return ["Missing columns"]
        rows=list(reader)
    if not rows: return ["No asset records: dataset not ready"]
    errors=[]; seen=set(); totals=set(); quantities=0
    for n,r in enumerate(rows,2):
        try:
            if any(not (r[k] or "").strip() for k in FIELDS): raise ValueError("Missing required value or provenance")
            if r["asset_id"] in seen: raise ValueError("Duplicate asset ID")
            seen.add(r["asset_id"])
            q,t=int(r["quantity"]),int(r["total_devices"])
            if not 0<q<=t: raise ValueError("Invalid inventory")
            totals.add(t); quantities+=q
            if not all(math.isfinite(float(r[k])) and 0<=float(r[k])<=1 for k in "NPDAHLCM"): raise ValueError("Invalid criteria")
            if not 0<=float(r["cruciality"])<=1: raise ValueError("Invalid cruciality")
            if not all(0<=float(s)<=10 for s in r["cvss_scores"].split(";")): raise ValueError("Invalid CVSS")
        except (ValueError,TypeError) as e: errors.append(f"Row {n}: {e}")
    if len(totals)!=1 or (totals and quantities!=next(iter(totals))): errors.append("Inventory totals inconsistent; all groups must cover declared device count")
    return errors
if __name__=="__main__":
    for p in sorted((ROOT/"data/external").glob("*.csv")):
        errors=validate(p)
        print(p.name, "BLOCKED: "+"; ".join(errors) if errors else "Schema valid; provenance still requires independent manual review")
