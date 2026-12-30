"""List formulas whose SUMIFS/COUNTIFS criterion is a whole range: Google Sheets returns a different answer from LibreOffice. Prints nothing when all specs are fine."""
import json,glob,re,os
# conditional-count functions whose criterion is a range or array => needs array handling in Google
fn=re.compile(r"(SUMIFS?|COUNTIFS?|AVERAGEIFS?)\(")
def args(s,i):
    d=0;q=None;a=[];st=i
    for j in range(i,len(s)):
        c=s[j]
        if q:
            if c==q:q=None
        elif c in '"\'':q=c
        elif c in '({':d+=1
        elif c in ')}':
            if d==0:a.append(s[st:j]);return a
            d-=1
        elif c==',' and d==0:a.append(s[st:j]);st=j+1
    return a
R=re.compile(r"^(?:'[^']+'!|\w+!)?\$?[A-Z]+\$?\d+:\$?[A-Z]+\$?\d+$")
for p in sorted(glob.glob('/home/user/business-os/spreadsheets/*.spec.json')):
    hit={}
    for t in json.load(open(p))['tabs']:
        for f in t.get('formulas',[])+t.get('kpi_cards',[]):
            s=str(f.get('formula') or f.get('value') or '')
            if s[:1]!='=':continue
            for m in fn.finditer(s):
                a=args(s,m.end());n=m.group(1)
                cr=a[1:2] if n in('SUMIF','COUNTIF','AVERAGEIF') else a[1::2] if n.startswith('COUNT') else a[2::2]
                if any(R.match(c.strip()) or c.strip().startswith('{') for c in cr):
                    hit.setdefault((t['name'],re.sub(r'\d+','#',s)[:230]),[]).append(f.get('cell') or f.get('value_cell') or f.get('range'))
    for k,v in hit.items(): print(os.path.basename(p),k[0],len(v),v[:2],k[1])
