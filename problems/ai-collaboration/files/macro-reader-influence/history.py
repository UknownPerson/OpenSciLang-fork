"""Post hoc analysis of the published macro-review-16 data, stdlib Python 3.10+.
Run from the repository root with -I -B. Optional --details prints exact JSON.
Reads only protocol.json and responses.json of the cited historical record.
Source: UknownPerson, OpenSciLang PR 152, CC BY 4.0.
https://github.com/ai-native-research/OpenSciLang/tree/c30e2f236ec71045f86794b45a03196dd6153864/problems/ai-collaboration/files/macro-review-16
protocol.json: first, firstB, review. responses.json: attempts for all readers.
Results below are a retrospective reanalysis, not a new sample.
Bit 24*r+j is the response of reader r+1 on item j+1. No model calls or writes.
"""
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from math import comb, lcm, prod
from pathlib import Path
from random import Random
import sys

ROOT = Path("problems/ai-collaboration/files/macro-review-16")
R, J = range(16), range(24)
FULL = (1 << 384) - 1
ROWS = [((1 << 24)-1) << (24*r) for r in R]
COLS = [sum(1 << (24*r+j) for r in R) for j in J]
BLOCKS = [[[(1 << (24*r+j)) for j in range(v,v+4)] for r in range(u,u+4)]
          for u,v in product(range(0,16,4),range(0,24,4))]
PERM = list(permutations(range(4)))
MASS = 9**24
count = int.bit_count


def difference(left,right):
    pairs = [tuple(map(int,f.split('/'))) for f in left+right]
    assert len(left)==len(right)==3 and all(0<a<b for a,b in pairs)
    scale = lcm(*(b for a,b in pairs))
    numerator = sum((1 if i<3 else -1)*a*(scale//b) for i,(a,b) in enumerate(pairs))
    value = Q(numerator,3*scale)
    assert value == (sum(map(Q,left))-sum(map(Q,right)))/3
    return value


def decode(line,symbols='YN'):
    v = line.split()
    assert len(v)==24 and set(v)<=set(symbols)
    return v


def load():
    meta = {}
    def source(file):
        raw = (ROOT/file).read_bytes().replace(b'\r\n',b'\n')
        meta[file] = sha256(raw).hexdigest()
        return json.loads(raw)
    p = source('protocol.json')
    raw = source('responses.json')
    assert meta["protocol.json"]=="b22052c9e3a0eca95218d022bf371743c69ba2f5ad3551f1289309db15fcef07"
    assert meta["responses.json"]=="b77a4882f23c040ae2bf60dcf7c3ca9847815fe9bcb6f73e6278abcf1c657726"
    assert len(raw)==len(p['review'])==16
    meta['published_settings'] = [p['model'],p['reasoning_effort'],p['fork_context']]
    meta['failed_429'] = []
    records = []
    for r,record in enumerate(raw,1):
        assert record['reader']==r
        success = []
        for a in record['attempts']:
            assert a['round']==1+len(success)
            if 'errored' in a:
                assert '429' in a['errored'] and 'completed' not in a
                meta['failed_429'].append([r,a['round']])
            else:
                success.append(a['completed'])
        assert len(success)==3 and len(success[2].splitlines())==2
        records.append(list(map(decode,success[:2]+success[2].splitlines())))
    tables = []
    for t,suffix in enumerate(['','B']):
        gaps = []
        for j,row in enumerate(p['first'+suffix].splitlines()[2:],1):
            idx,*a,bar,b,c,d = row.split()
            assert int(idx)==j and bar=='|'
            gaps.append(difference(a,[b,c,d]))
        key = ''.join('Y' if g>0 else 'N' for g in gaps)
        assert len(key)==24 and key==p['key'+suffix] and all(gaps)
        arms = dict.fromkeys('CWO',0)
        pre = post = 0
        for r in R:
            seen = decode(p['review'][r].splitlines()[2+2*t],'YN-')
            for j in J:
                bit = ROWS[r] & COLS[j]
                a = '-' if seen[j]=='-' else 'C' if seen[j]==key[j] else 'W'
                assert a==p['arms'+suffix][r][j]
                arms['O' if a=='-' else a] |= bit
                if records[r][t][j]!=key[j]:
                    pre |= bit
                if records[r][t+2][j]!=key[j]:
                    post |= bit
        rng = Random(170913+t)
        for block in BLOCKS:
            u,v = (rng.sample(range(4),4) for _ in range(2))
            labels = rng.sample('CWOO',4)
            for i,j in product(range(4),repeat=2):
                assert block[i][j] & arms[labels[(u[i]+v[j])%4]]
        assert sum(arms.values())==FULL and list(map(count,arms.values()))==[96,96,192]
        meta['AB'[t]+'_key'] = key
        meta['AB'[t]+'_absolute_gap_range'] = [min(map(abs,gaps)),max(map(abs,gaps))]
        tables.append((pre,post,arms))
    return meta,tables


def original(pre,post,arms):
    def gain(mask):
        return count(pre&mask)-count(post&mask)
    delta = [gain(arms['C']&mask)-gain(arms['W']&mask)
             for mask in (sum(map(sum,b)) for b in BLOCKS)]
    weights = [v for v in delta if v]
    statistic = sum(weights)
    tail = sum(abs(sum(z*w for z,w in zip(signs,weights)))>=abs(statistic)
               for signs in product((1,-1),repeat=len(weights)))
    return dict(errors=[count(pre),count(post)],losses=count(post&~pre),
                fixes=count(pre&~post),C_minus_W=Q(statistic,96),
                p=Q(tail,2**len(weights)))


def options(arms,mobile):
    fixed = arms['C' if mobile=='W' else 'W']
    for b in BLOCKS:
        # Assign one row to each column. Reject overlaps with the fixed type.
        candidates = [sum(b[r][j] for j,r in enumerate(p)) for p in PERM]
        valid = [mask for mask in candidates if not mask&fixed]
        assert len(valid)==9 and sum((m&arms[mobile])==m for m in valid)==1
        yield valid


def polynomial(choices,risk,events):
    """The coefficient of z**(97*x+k) counts layouts with k eligible, x events.
    Evaluate at z=2**80: no carry since every coefficient <= 9**24.
    """
    assert MASS<2**80 and not (events&~risk)
    packed = prod(sum(1 << (80*(97*count(m&events)+count(m&risk))) for m in block)
                  for block in choices)
    data = packed.to_bytes((packed.bit_length()+79)//80*10,'little')
    law = {}
    for i in range(0,len(data),10):
        weight = int.from_bytes(data[i:i+10],'little')
        if weight:
            x,k = divmod(i//10,97)
            law[k,x] = weight
    assert sum(law.values())==prod(map(len,choices))
    return law


def exact(choices,mobile,blank,risk,events,keep):
    # Omission changes only scoring. All 16 original rows still constrain layouts.
    allowed = (mobile|blank)&keep
    risk = risk&allowed
    events = events&risk
    n,m = count(risk),count(events)
    k0,x0 = count(mobile&risk),count(mobile&events)
    slots = count(mobile&keep)
    assert 2*slots==count(blank&keep)
    law = polynomial(choices,risk,events)
    def effect(k,x):
        assert 0<k<n and 0<=x<=k and 0<=m-x<=n-k
        return Q(x,k)-Q(m-x,n-k)
    obs = effect(k0,x0)
    assert law[k0,x0]>0
    tail = same = size = all_slots = 0
    for (k,x),weight in law.items():
        extreme = abs(effect(k,x))>=abs(obs)
        tail += weight*extreme
        if k==k0:
            size += weight
            same += weight*extreme
        all_slots += weight*(abs(3*x-m)>=abs(3*x0-m))
    if all(count(sum(map(sum,b))&events)<=1 for b in BLOCKS):
        for x in range(m+1):
            assert sum(w for (j,h),w in law.items() if h==x)*3**m == MASS*comb(m,x)*2**(m-x)
    return dict(exposed=[x0,k0],blank=[m-x0,n-k0],difference=obs,
                by_slot=Q(3*x0-m,2*slots),states=len(law),
                tail_counts=[tail,MASS,same,size,all_slots],
                risk_p=Q(tail,MASS),fixed_k_p=Q(same,size),slot_p=Q(all_slots,MASS))


def opportunities(mobile,blank,risk,events):
    # Descriptive only. The eligible intersection depends on the allocation.
    rows = []
    for row in ROWS:
        rows.append([[count(row&arm&risk&events),count(row&arm&risk)] for arm in (mobile,blank)])
    both = [i for i,p in enumerate(rows) if min(n for x,n in p)>0]
    diffs = [Q(*rows[i][0])-Q(*rows[i][1]) for i in both]
    avgs = [sum(Q(*rows[i][s]) for i in both)/len(both) for s in (0,1)]
    pooled = [[sum(rows[i][s][k] for i in both) for k in (0,1)] for s in (0,1)]
    support = [[r for r,p in enumerate(rows,1) for _ in range(p[s][0])] for s in (0,1)]
    return dict(event_eligible_by_reader=rows,eligible_readers=[sum(z[s][1]>0 for z in rows) for s in (0,1)],
                contributors=[sorted(set(z)) for z in support],common=[r+1 for r in both],
                common_counts=pooled,common_pooled_diff=Q(*pooled[0])-Q(*pooled[1]),
                common_rates=avgs,common_diff=avgs[0]-avgs[1],
                signs=[sum(x>0 for x in diffs),sum(x==0 for x in diffs),sum(x<0 for x in diffs)],
                readers_per_five=dict(Counter(len(set(z)) for z in combinations(support[0],5))))


def tests(pre,post,arms):
    results = {}
    maxima = {}
    for name,risk in [('W',FULL^pre),('C',pre)]:
        choices = list(options(arms,name))
        a,o = arms[name],arms['O']
        events = pre^post
        out = {'opportunities':opportunities(a,o,risk,events)}
        for axis,removals in [('full',[0]),('reader',ROWS),('item',COLS)]:
            rows = [exact(choices,a,o,risk,events,FULL^drop) for drop in removals]
            out[axis] = rows
            for p in ['risk_p','fixed_k_p','slot_p']:
                high = max(x[p] for x in rows)
                ids = [i for i,x in enumerate(rows,1) if high==x[p]] if axis!='full' else []
                maxima[name,axis,p] = (high,ids)
        results[name] = out
    # Show alternative Bonferroni families, never a correction for undisclosed searches.
    adjusted = {}
    for (a,axis,p),(v,ids) in maxima.items():
        z = dict(raw=v,omissions=ids,family18=min(1,18*v))
        if axis=='reader':
            z['family6'] = min(1,6*v)
            if p=='risk_p':
                z['family2'] = min(1,2*v)
        adjusted[f'{a}_{axis}_{p}'] = z
    assert len(adjusted)==18
    return results,adjusted


def pairs(pre,post,mask):
    """Count shared errors, including those made by one persister and one new error."""
    total = kept = added = removed = both = 0
    new = []
    for j,col in enumerate(COLS,1):
        c = col&mask
        old,end = c&pre,c&post
        persisted = count(old&end)
        losses = count(end&~old)
        total += comb(count(c),2)
        kept += comb(persisted,2)
        added += persisted*losses+comb(losses,2)
        both += comb(losses,2)
        removed += comb(count(old),2)-comb(persisted,2)
        for s,t in combinations([r for r in R if ROWS[r]&end],2):
            if not (ROWS[s]&old and ROWS[t]&old):
                new.append([j,s+1,t+1])
    assert len(new)==added
    return dict(total=total,before=kept+removed,after=kept+added,kept=kept,
                new=added,resolved=removed,two_losses=both,new_id=new)


def overlap(pre,post,arms,keep):
    """Two descriptive references, independently shuffling errors for each reader.
    Either preserve just each reader's count, or preserve counts by cue as well.
    """
    columns = [col&keep for col in COLS if col&keep]
    readers = [row&keep for row in ROWS if row&keep]
    assert all(count(row)==len(columns) for row in readers)
    def stage(errors):
        amounts = [count(row&errors) for row in readers]
        p = sum(comb(count(col&errors),2) for col in columns)
        uniform = Q(sum(x*y for x,y in combinations(amounts,2)),len(columns))
        # An entry is its reader's error fraction on the same kind of cue.
        means = {}
        for row in readers:
            for mask in arms.values():
                occupied = row&mask
                if occupied:
                    q = Q(count(errors&occupied),count(occupied))
                    for col in columns:
                        if col&occupied:
                            means[col,row] = q
        by_cue = Q()
        for col in columns:
            ps = [means[col,r] for r in readers]
            by_cue += (sum(ps)**2 - sum(q*q for q in ps))/2
        return dict(errors=sum(amounts),pairs=p,baseline=uniform,cue_baseline=by_cue,
                    excess=p-uniform,cue_excess=p-by_cue)
    a,b = stage(pre),stage(post)
    return dict(before=a,after=b,change={k:b[k]-a[k] for k in a})


def involvement(pre,post,arms):
    """Pairs are identified by (item, unordered readers). Endpoints are not causes."""
    out = []
    for r,row in enumerate(ROWS,1):
        def companions(errors):
            return {(j,s) for j,col in enumerate(COLS,1) if row&col&errors
                    for s,peer in enumerate(ROWS,1) if s!=r and peer&col&errors}
        old,now = companions(pre),companions(post)
        moves = {}
        for a,arm in arms.items():
            inside = row&arm
            moves[a] = [count(inside&pre),count(inside&post),
                        count(inside&post&~pre),count(inside&pre&~post)]
        added = Counter(j for j,s in now-old)
        via_own_loss = sum(n for j,n in added.items() if not pre&row&COLS[j-1])
        out.append(dict(reader=r,individual=[count(row&pre),count(row&post)],
                        arms=moves,old_pairs=len(old),final_pairs=len(now),
                        added=len(now-old),removed=len(old-now),added_on_loss=via_own_loss,
                        added_by_item=dict(sorted(added.items()))))
    return out


def shared(pre,post,arms):
    out = {a:pairs(pre,post,mask) for a,mask in list(arms.items())+[('all',FULL)]}
    out['readers'] = involvement(pre,post,arms)
    out['by_item'] = [dict(item=j,initial=count(col&pre),final=count(col&post),
                           losses=count(col&post&~pre),fixes=count(col&pre&~post))
                      for j,col in enumerate(COLS,1)]
    for var,key in [('added','new'),('removed','resolved'),('old_pairs','before'),('final_pairs','after')]:
        assert sum(row[var] for row in out['readers'])==2*out['all'][key]
    out['moves_by_cue'] = {a:[sum(row['arms'][a][i] for row in out['readers'])
                             for i in range(4)] for a in arms}
    out['omit13'] = {a:pairs(pre,post,arms[a]&~ROWS[12]) for a in 'WO'}
    # Two different denominators: share of incident pairs touching a reader
    # vs frequency of incident pairs among all eligible same-item pairs.
    focal = {tuple(q) for q in out['all']['new_id'] if 13 in q[1:]}
    wrong = {tuple(q) for q in out['W']['new_id']}
    assert wrong <= {tuple(q) for q in out['all']['new_id']}
    assert len(focal)==out['readers'][12]['added']
    assert len(wrong-focal)==out['omit13']['W']['new']
    out['scope'] = dict(
        reader13_in_all_new=[len(focal),out['all']['new']],
        reader13_in_W_new=[len(focal&wrong),out['W']['new']],
        all_new_rate=[out['all']['new'],out['all']['total']],
        W_new_rate=[out['W']['new'],out['W']['total']],
        new_W_minus_O_pp=[100*(Q(w['new'],w['total'])-Q(o['new'],o['total']))
                          for w,o in [(out['W'],out['O']),(out['omit13']['W'],out['omit13']['O'])]])
    out['overlap'] = [overlap(pre,post,arms,FULL^drop) for drop in [0]+ROWS+COLS]
    return out


def screening(pre,post,arms):
    """Selection diagnostics. Do not interpret the overlapping splits as trials."""
    mistakes = [count(pre&c) for c in COLS]
    loss = post&~pre
    def metrics(mask):
        return [[count(mask&arms[a]&loss), count(mask&arms[a]&~pre)] for a in 'WO']
    same = []
    for h in range(16):
        chosen = sum(c for c,z in zip(COLS,mistakes) if z>=h)
        # Other-reader error count is z-e for a focal reader with error flag e.
        leave = sum(row&c for row in ROWS for c,z in zip(COLS,mistakes)
                    if z-bool(row&c&pre)>=h)
        assert (leave&~pre)==(chosen&~pre)
        assert leave&pre==pre&sum(c for c,z in zip(COLS,mistakes) if z>=h+1)
        same.append(dict(threshold=h,items=count(chosen)//16,rate_counts=metrics(chosen),
                         full=[count(pre&chosen),count(chosen)],other=[count(pre&leave),count(leave)]))
    # Ordered split: choose eight screeners, evaluate only the complement.
    # Store +/- counts with one vote per split, and separate pooled totals.
    totals = [[0]*7 for _ in range(9)]
    signs = [[0]*4 for _ in range(9)]
    by_block = []
    whole_blocks = {sum(ROWS[4*i:4*i+4])|sum(ROWS[4*j:4*j+4]) for i,j in combinations(range(4),2)}
    for s in combinations(ROWS,8):
        screen = sum(s)
        first_errors = pre&screen
        bins = [0]*9
        for col in COLS:
            bins[count(first_errors&col)] |= col
        chosen = 0
        for h in range(8,-1,-1):
            chosen |= bins[h]
            test = chosen&~screen
            (x,n),(y,m) = metrics(test)
            delta = x*m-y*n
            k = 3 if n*m==0 else 0 if delta>0 else 1 if delta==0 else 2
            signs[h][k] += 1
            inc = [count(test),count(first_errors&chosen),count(pre&test),x,n,y,m]
            totals[h] = [a+b for a,b in zip(totals[h],inc)]
            if h in (2,4) and screen in whole_blocks:
                by_block.append(dict(screen=[i+1 for i in range(4) if ROWS[4*i]&screen],
                                     threshold=h,exposed=[x,n],blank=[y,m]))
    # Independent hypergeometric count. Fix a reader on either side and
    # choose the other screeners from the 15 remaining readers.
    def ways(b,k,t):
        return sum(comb(b,j)*comb(15-b,k-j) for j in range(max(0,t),k+1))
    for h,v in enumerate(totals):
        check = [0]*7
        for c,z in zip(COLS,mistakes):
            for row in ROWS:
                bit = c&row
                e = int(bool(bit&pre))
                out = ways(z-e,8,h)
                inside = ways(z-e,7,h-e)
                check[0] += out
                check[1] += e*inside
                check[2] += e*out
                if not e:
                    for i,a in enumerate('WO'):
                        if bit&arms[a]:
                            check[3+2*i] += out*bool(bit&loss)
                            check[4+2*i] += out
        assert check==v and sum(signs[h])==comb(16,8)
    return dict(same=same,split_totals=totals,split_signs=signs,by_block=by_block)


def controls():
    half,third = ['1/2']*3,['1/3']*3
    assert [difference(a,b) for a,b in [(half,third),(third,half),(half,half)]]==[Q(1,6),Q(-1,6),0]
    # Count all 24*24*12 ordered row/column/symbol permutations with fixed diagonal.
    mass = Counter()
    for u,v in product(PERM,repeat=2):
        for c in range(4):
            if all((x+y)%4==c for x,y in zip(u,v)):
                for w in range(4):
                    if c!=w:
                        mass[tuple(v.index((w-x)%4) for x in u)] += 1
    assert len(mass)==9 and set(mass.values())=={32}
    assert polynomial([[1,2,4],[8,16,32]],63,9)=={(2,0):4,(2,1):4,(2,2):1}
    # No changes: exact null. One designated event in a
    # three-cell toy block: extreme right tail 1/3, smaller left tail 1.
    assert polynomial([[1,2,4],[8,16,32]],63,0)=={(2,0):9}
    mass = polynomial([[1,2,4]],7,1)
    for observed,expected in [(Q(1),1),(Q(-1,2),3)]:
        assert sum(n for (k,x),n in mass.items() if abs(Q(x,k)-Q(1-x,3-k))>=abs(observed))==expected
    a,b,c = [COLS[0]&row for row in ROWS[:3]]
    q = pairs(a,a|b|c,a|b|c)
    assert (q['new'],q['two_losses'],q['resolved'])==(3,1,0)
    assert pairs(a|b|c,a,a|b|c)['resolved']==3
    # Two readers each err once on two questions. Same vs different error locations.
    keep = (ROWS[0]|ROWS[1])&(COLS[0]|COLS[1])
    d = ROWS[1]&COLS[1]
    test = overlap(a|b,a|d,{'O':keep},keep)
    assert test['before']['excess']==Q(1,2) and test['after']['excess']==Q(-1,2)
    assert test['change']['cue_excess']==-1


def calculate():
    controls()
    meta,tables = load()
    pre,post,arms = tables[1]
    rows,adj = tests(pre,post,arms)
    return dict(inputs=meta,original=[original(*t) for t in tables],diagnostics=rows,
                families=adj,shared=shared(pre,post,arms),screen=screening(pre,post,arms))


def report(x):
    print('controls passed; input hashes and settings:',x['inputs'])
    for name,z in zip('AB',x['original']):
        print(name,z)
        print('absolute gap min/max',*(format(float(q),'.10g') for q in x['inputs'][name+'_absolute_gap_range']))
        print('pre/post accuracy',*(f'{384-e}/384' for e in z['errors']))
    for a,z in x['diagnostics'].items():
        print(a,'event/opportunity by reader and common support',z['opportunities'])
        q = z['opportunities']
        print('common readers pooled / equal-reader differences (pp)',
              *(f'{float(q[k])*100:.6f}' for k in ('common_pooled_diff','common_diff')))
        for axis in ('full','reader','item'):
            rows = z[axis]
            lo,hi = min(y['difference'] for y in rows), max(y['difference'] for y in rows)
            print(a,axis,'difference range (pp)',f'{100*float(lo):.6f}',f'{100*float(hi):.6f}')
            m = max(rows,key=lambda y:y['risk_p'])
            print('at maximum risk p:',m['exposed'],m['blank'],'tail counts',m['tail_counts'])
    print('absolute tails: unadjusted and Bonferroni for indicated families; omitted IDs')
    for name,record in x['families'].items():
        print(name,*(f'{k}={float(v):.9f}' for k,v in record.items() if k!='omissions'),record['omissions'])
    for name,z in x['shared'].items():
        if name=='readers':
            print('Most new pairs touching one reader:',max(z,key=lambda row:row['added']))
        elif name=='by_item':
            print('Item with most final errors:',max(z,key=lambda row:row['final']))
        elif name!='overlap':
            print('pairs',name,z)
    print('new_W_minus_O_pp: full, then omit reader 13. Counts are item-specific unordered pairs.')
    print('moves_by_cue columns: initial errors, final errors, losses, fixes')
    print('new_id columns: item, reader, reader. overlap[0] full; [1..16] omit reader; [17..40] omit item.')
    for i in [0,13,20]:
        print('overlap',('full' if i==0 else 'omit reader 13' if i==13 else 'omit item 4'),
              x['shared']['overlap'][i])
    for h in [0,4,8]:
        print('same cohort',x['screen']['same'][h])
    print('8/8 split: threshold, pooled denominator, screening/held-out errors, W loss & eligible,',
          'O loss & eligible, signs positive/zero/negative/undefined')
    for i,vals in enumerate(x['screen']['split_totals']):
        print(i,*vals,x['screen']['split_signs'][i])
    print('Use --details for complete exact values, including every omitted reader and item.')


if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--details']):
        raise SystemExit('Use python -I -B path/to/history.py [--details] without -O')
    results = calculate()
    if len(sys.argv)>1:
        print(json.dumps(results,default=str,indent=2))
    else:
        report(results)
