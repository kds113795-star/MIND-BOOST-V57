import json
import re
from pathlib import Path

DETS = set("le la les un une des du au aux ce cet cette ces mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs".split())
ADJ = set("faux vrai petit grand nouveau jeune ancien premier dernier".split())

def stamp(ms):
    return '%02d:%02d:%02d,%03d' % (
        ms//3600000, ms//60000%60,
        ms//1000%60, ms%1000)

def linked(a,b):
    x=a.lower().split()[-1].strip(",")
    y=b.lower().split()[0].strip(".,?!")
    return (x in DETS or x in ADJ
            or x in {"à","pour","en","d'autres"}
            or (x,y)==('mind','boost')
            or (x,y) in {
                ('qr','code'),
                ('pièges','numériques'),
                ('intelligence','artificielle')})

def layout(parts):
    s=' '.join(parts)
    if len(s)<=28:
        return [s]
    options=[]
    for i in range(1,len(parts)):
        a=' '.join(parts[:i])
        b=' '.join(parts[i:])
        if max(len(a),len(b))<=28:
            options.append([a,b])
    return min(options,key=lambda p:abs(len(p[0])-len(p[1]))) if options else None

def subtitles(words,end):
    items=[]
    for w in words:
        t=w['word'].strip()
        if not t:
            continue
        t=t.replace('’',"'")
        t=re.sub(r'\bMinBoost\b','MIND BOOST',t,flags=re.I)
        t=re.sub(r"\s+(['-])(?=\w)",r'\1',t)
        a=max(0,round(w['start']*1000))
        b=min(end,round(w['end']*1000))
        if items and (t.startswith(("'",'-')) or items[-1][2].endswith("'")):
            items[-1][2]+=t
            items[-1][1]=max(items[-1][1],b)
        elif items and t in ('?','!',':',';',',','.'):
            items[-1][2]+=(' ' if t in '?!:;' else '')+t
            items[-1][1]=max(items[-1][1],b)
        else:
            items.append([a,b,t])
    atoms=[]
    for a,b,t in items:
        if atoms and linked(atoms[-1][2],t):
            atoms[-1][2]+=' '+t
            atoms[-1][1]=max(atoms[-1][1],b)
        else:
            atoms.append([a,b,t])
    groups=[]
    for a,b,t in atoms:
        if not layout([t]):
            raise ValueError('Groupe trop long: '+t)
        if groups:
            g=groups[-1]
            p=g[2]+[t]
            if (layout(p) and b-g[0]<=2400
                and a-g[1]<=350
                and not g[2][-1].endswith(('.','!','?'))):
                g[1]=max(g[1],b)
                g[2]=p
                continue
        groups.append([a,b,[t]])
    result=[]
    for i,(a,b,p) in enumerate(groups):
        if i+1<len(groups):
            b=min(b,groups[i+1][0])
        assert b>a,'Horodatage a verifier'
        lines=layout(p)
        assert lines and len(lines)<=2
        result.append(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n'+'\n'.join(lines))
    assert ' '.join(' '.join(layout(g[2])) for g in groups)==' '.join(x[2] for x in items)
    return '\n\n'.join(result)+'\n\n'

if __name__=='__main__':
    w=json.loads(Path('mindboost-words-corrected.json').read_text())
    s=subtitles(w,57367)
    for t in ('abonne-toi',"d'autres",'MIND BOOST','pièges numériques'):
        assert t in s, 'A verifier: '+t
    with Path('mindboost-smart-preview.srt').open('x',encoding='utf-8') as f:
        f.write(s)
    print('SMART_SUBTITLES_OK')
