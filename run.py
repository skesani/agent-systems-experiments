"""Five independent experiments. Run from the repository root."""
from pathlib import Path
from collections import OrderedDict, Counter, defaultdict
import itertools, random, json, math, statistics, time, sys, platform
out=Path('results')
out.mkdir(exist_ok=True)
def pct(x,p=.99):
    return sorted(x)[math.ceil(p*len(x))-1]
def memory(cutoff=.85):
    # External versions change even when the agent reads them frequently.
    r=random.Random(731)
    rates=[.15,.03,.003]
    history=[[r.random()<p for p in rates] for _ in range(10500)]
    truth=[0]*3
    tasks=[]
    for i,row in enumerate(history):
        truth=[v+flag for v,flag in zip(truth,row)]
        if i>=500: tasks.append((truth[:],r.sample(range(3),2)))
    results={}
    for policy in ['TTL 8','Read reset','Adaptive','TTL 2','Verified 8']:
        last=[-100]*3
        seen=[-100]*3
        cache=[None]*3
        cost=bad=stale=0
        for t,(state,hops) in enumerate(tasks):
            failed=False
            for j in hops:
                age=t-(seen if policy=='Read reset' else last)[j]
                if policy=='Adaptive':
                    changes=sum(x[j] for x in history[t:t+500])
                    survival=1-(changes+1)/502
                    refresh=survival**age<cutoff
                elif policy in ('Read reset','Verified 8'):
                    refresh=2**(-age/8)<=.5
                else: refresh=age>=int(policy.split()[-1])
                if refresh or cache[j] is None:
                    last[j]=t
                    cache[j]=state[j]
                    cost+=1
                seen[j]=t
                failed |= cache[j]!=state[j]
                stale+=cache[j]!=state[j]
            bad+=failed
        results[policy]=[round(100-bad/100,2),stale/200,cost]
    return results

def lora(copy_rule=None):
    times=list(map(int,Path('data/arrivals.txt').read_text().split()))
    r=random.Random(41)
    ids=[(i//80+r.randrange(4))%16 if r.random()<.90 else r.randrange(16) for i in range(len(times))]
    result={}
    for name in ['Round robin','Directory','Home','Delayed']:
        caches=[OrderedDict() for _ in range(4)]
        busy=[0]*4
        delays=[]; cold=0; evict=0
        for i,(now,key) in enumerate(zip(times,ids)):
            ready=[max(t,now) for t in busy]
            if name=='Round robin': w=i%4
            elif name=='Home': w=key%4
            else:
                w=min(range(4),key=lambda j:(ready[j]+(0 if key in caches[j] else 120),ready[j],j))
            entry=caches[w]
            miss=key not in entry
            if miss and len(entry)==3:
                victim=next(iter(entry))
                if (name in ('Directory','Delayed') if copy_rule is None else copy_rule):
                    victim=next((k for k in entry if sum(k in x for x in caches)>1),victim)
                del entry[victim];evict+=1
            entry[key]=1
            entry.move_to_end(key)
            cold+=miss
            busy[w]=max(now+int(name=='Delayed')*15,busy[w])+20+120*miss
            delays.append(busy[w]-now)
        result[name]=[cold,evict,pct(delays),max(delays)]
    return result

def carbon(reverse=False):
    # Exact greedy target (trigram) and draft (bigram), synthetic vocabulary.
    r=random.Random(42)
    corpus=('abcabdabefgbd'*100+'abcabdef'*80)
    def train(n):
        counts=defaultdict(Counter)
        for i in range(n,len(corpus)):counts[corpus[i-n:i]][corpus[i]]+=1
        return {k:v.most_common(1)[0][0] for k,v in counts.items()}
    d,t=train(1),train(2)
    def decode(k):
        s='ab'; calls=proposals=accepted=0
        while len(s)<1002:
            calls+=1
            temp=s
            for _ in range(min(k,1002-len(s))):temp+=d.get(temp[-1],'a')
            proposals+=len(temp)-len(s)
            for a in temp[len(s):]:
                b=t.get(s[-2:],'a')
                s+=b
                if a!=b:break
                accepted+=1
            else:
                if len(s)<1002:s+=t.get(s[-2:],'a')
        return s,calls,proposals,accepted
    grid=list(map(int,Path('data/grid.txt').read_text().split()))
    assert len(grid)==48
    baseline=decode(0)[0]
    modes={}
    for k in (0,1,2,4,8):
        s,c,p,a=decode(k)
        assert s==baseline
        modes[k]=(c,p,a,10*c+1*p,2*c+0.3*p+1.15*p*k)
    frontier=[]
    for n in range(49):
        order=sorted(range(48),key=lambda i:grid[i],reverse=reverse)
        ks=[2 if i in order[:n] else 0 for i in range(48)]
        ms=sum(modes[k][3] for k in ks)
        grams=sum(modes[k][4]*v*1.2/3600000 for v,k in zip(grid,ks))
        frontier.append((round(ms/48000,4),round(grams*1e6/48000,5)))
    return dict(modes=modes,curve=frontier)

def dag(state):
    g=defaultdict(set)
    for edge,(ts,weight) in sorted(state.items(),key=lambda kv:(-kv[1][1],kv[0])):
        if not weight:continue
        a,b=edge
        todo,seen=[b],set()
        while todo:
            v=todo.pop()
            if v not in seen:
                seen.add(v)
                todo.extend(g[v])
        if a not in seen:g[a].add(b)
    from graphlib import TopologicalSorter
    tuple(TopologicalSorter(g).static_order())
    return sorted((a,b) for a in g for b in g[a])

def graph(seed=91):
    import struct
    result={}
    for size in (8,16,32):
        r=random.Random(seed)
        nodes=[{} for _ in range(24)]
        def join(a,b):
            for k,v in b.items():a[k]=max(a.get(k,(-1,0)),v)
        for step in range(100):
            for i,node in enumerate(nodes):
                a,b=r.sample(range(size),2)
                delta={(a,b):(24*step+i,r.choice([0,0,1,2,3,4]))}
                join(node,delta)
                j=6*(i//6)+r.randrange(6)
                join(nodes[j],delta);join(nodes[j],delta)
        goal={}
        for n in nodes:join(goal,n)
        checks=0
        for tick in range(50):
            for node in nodes:dag(node);checks+=1
            if all(node==goal for node in nodes):break
            old=[x.copy() for x in nodes]
            for i,node in enumerate(nodes):
                peer=old[r.randrange(24)]
                join(node,{k:v for k,v in peer.items() if v>node.get(k,(-1,0))})
        assert all(node==goal for node in nodes)
        result[size]=[tick,checks,len(goal),sum(w==0 for _,w in goal.values()),len(dag(goal)),len(goal)*struct.calcsize('>HHQB')]
    return result

def checkpoint():
    import wasmtime as w
    engine=w.Engine()
    module=w.Module(engine,'(module (memory (export "mem") 128) (func (export "put") (param i32 i32) local.get 0 local.get 1 i32.store8))')
    store=w.Store(engine)
    store.set_wasi(w.WasiConfig())
    linker=w.Linker(engine);linker.define_wasi()
    exports=linker.instantiate(store,module).exports(store)
    memory,put=exports['mem'],exports['put']
    data={}
    for mode in ('All pages','First write'):
        for count in (1,4,12):
            times=[];snap=[];sizes=[]
            for rep in range(110):
                saved={}
                start=time.perf_counter_ns()
                if mode=='All pages':saved[0]=memory.read(store)
                for step in range(10):
                    for page in range(step*count,(step+1)*count):
                        pos=page*65536
                        if mode=='First write' and pos not in saved:
                            saved[pos]=memory.read(store,pos,pos+65536)
                        put(store,pos,step+1)
                    if step==6:break
                stop=time.perf_counter_ns()
                for pos,buf in saved.items():memory.write(store,buf,pos)
                end=time.perf_counter_ns()
                if rep>=10:
                    times.append((end-stop)/1000)
                    snap.append((end-start)/1000)
                    sizes.append(sum(map(len,saved.values())))
                assert not any(memory.read(store,p*65536,p*65536+1)[0] for p in range(128))
            assert memory.read(store)==bytearray(128*65536)
            data[mode+str(count)]=[int(statistics.median(times)),int(pct(times,.95)),int(statistics.median(snap)),sizes[0]//1024]
    return data
if __name__=='__main__':
    results={f.__name__:f() for f in [memory,lora,carbon,graph,checkpoint]}
    (out/'metrics.json').write_text(json.dumps(results,indent=2))
    print(platform.machine(),sys.version)
    import plots
    plots.draw(results)
