# a part of film.py: film.py runs it, it does not run alone
# ---- the soil after the walk, as it stands at 60 s. Not in the near views
fx={}
for k in w['keys']:
    if k['who'].startswith('g4-') and 'part' not in k and k['t']<60:
        for c in('move','scale','fade'):
            if c in k:fx.setdefault(k['who'],{})[c]=k[c]
for m in [m for m in w['cast'] if m['name'].startswith('g4-')]:
    q=fx.get(m['name'],{})
    if q.get('fade',1)<=0 or 'move' not in q:continue
    n='z-'+m['name'];D.append(dict(m,name=n));out+=[dict(t=0,who=n,fade=0,ease='step'),dict(t=60,who=n,fade=1,move=q['move'],scale=q['scale'],ease='step'),dict(t=A,who=n,fade=0,ease='step')]
