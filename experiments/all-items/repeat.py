"""Independently grade a fixed, score-blind sample again. Never replace the primary scores."""
from grades import parse
from analyze import mean, out
from collect import (arms, here, save, packs, read, validate, all_reports, grade_tasks,
                     blind, Path, sys, hard)

def review_text(n,reports):
    return grade_tasks(packs(n),reports,repeat=True)

def prepare(dest):
    scores=validate(all_reports())
    for n in range(30,34):
        (dest/'grade'/str(n)).write_text(review_text(n,scores))

def analyze(rows):
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        for n in range(30,34):
            group=[g for g in rows if int(g['blind_batch'])==n]
            content=''.join(f"{g['blind_key'][:2]} {g['blind_key'][2]} {''.join(map(str,g['criteria']))} {','.join(x[2:] for x in g['ce'])or '-'} {g['note']}\n" for g in group)
            f=Path(tmp)/str(n)
            f.write_text(content)
            assert list(parse(f,n))==group
    primary={(r['item_id'],r['arm']):r for r in read(here/'grades.jsonl')}
    second={(r['item_id'],r['arm']):r for r in rows}
    ids=sorted({k for k,a in second})
    assert len(ids)==60 and len(rows)==len(second)==240
    assert all(a!=b for k in ids for a,b in zip(blind(k),blind(k,True)))
    def direction(n):
        return int(n>0)-int(n<0)
    def compare(kind,subset):
        changes=[]
        flags=[]
        directions=[]
        effects=[]
        for k in subset:
            for a in arms:
                g,h=primary[k,a],second[k,a]
                changes.append(h['score']-g['score'])
                flags.append(bool(g['ce'])==bool(h['ce']))
            for a,b in [('sa','sb'),('la','lb')]:
                x,y=[t[k,b]['score']-t[k,a]['score'] for t in (primary,second)]
                directions.append(direction(x)==direction(y))
                effects.append(abs(x-y))
        return dict(subset=kind, responses=len(changes),exact=changes.count(0),
                    within_one=sum(abs(d)<=1 for d in changes),
                    mean_abs_change=mean(map(abs,changes)),mean_shift=mean(changes),
                    ce_status_agree=sum(flags),pairs=len(directions),direction_agree=sum(directions),
                    paired_mean_abs_change=mean(effects))
    out('repeat_summary.csv',[compare('all_sampled',ids),compare('new900',[k for k in ids if k not in hard]),
                              compare('prior100',[k for k in ids if k in hard])])

if __name__=='__main__':
    if sys.argv[1:2]==['prepare']:
        prepare(Path(sys.argv[2]))
    else:
        if len(sys.argv)>1:
            rows=[r for n in range(30,34) for r in parse(Path(sys.argv[1])/str(n),n)]
            assert len(rows)==240
            save(here/'repeat.jsonl',rows)
        analyze(read(here/'repeat.jsonl'))
