"""Read only the teacher-provided archive (no extraction, no network)."""
import csv, hashlib, json, zipfile
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'data/raw/oscal-content-main.zip'
CATALOG='oscal-content-main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json'
EXPECTED='66bb808564e9222d4eeb69ddc9221d986ddfae8a6ee9ae075f8c617ee6058247'
def prepare():
    digest=hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    if digest!=EXPECTED: raise ValueError('OSCAL archive does not match supplied SHA-256')
    with zipfile.ZipFile(ARCHIVE) as z:
        raw=z.read(CATALOG); cat=json.loads(raw)['catalog']
        (ROOT/'data/raw/LICENSE_OSCAL.md').write_bytes(z.read('oscal-content-main/LICENSE.md'))
    meta=cat['metadata']; rows=[]
    def visit(family,control,parent=''):
        status=next((p['value'] for p in control.get('props',[]) if p['name']=='status'),'')
        rows.append(dict(control_id=control['id'],family_id=family['id'],family_title=family['title'],control_title=control['title'],parent_id=parent,control_type='enhancement' if parent else 'base',status=status,source_version=meta['version']))
        for child in control.get('controls',[]): visit(family,child,control['id'])
    for group in cat['groups']:
        for control in group.get('controls',[]): visit(group,control)
    counts=Counter(r['control_id'] for r in rows)
    if any(v>1 for v in counts.values()): raise ValueError('Duplicate control ID')
    out=ROOT/'data/processed/oscal_controls.csv'
    out.parent.mkdir(exist_ok=True,parents=True)
    with out.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    manifest=dict(source='Teacher-supplied oscal-content-main.zip',source_repository='https://github.com/usnistgov/oscal-content',archive_bytes=ARCHIVE.stat().st_size,sha256=digest,catalog_path=CATALOG,catalog_sha256=hashlib.sha256(raw).hexdigest(),version=meta['version'],oscal_version=meta['oscal-version'],catalog_last_modified=meta['last-modified'],local_verification_date='2026-12-26',original_download_date='not provided',license_file='data/raw/LICENSE_OSCAL.md',families=len(cat['groups']),controls=len(rows),duplicates=0,types=dict(Counter(r['control_type'] for r in rows)),status=dict(Counter(r['status'] or 'not marked withdrawn' for r in rows)),role='Control catalog; not ground truth for MADM risk scores')
    (ROOT/'results/oscal_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('OSCAL:',len(rows),'unique controls; SHA-256 verified')
    return manifest
if __name__=='__main__': prepare()
