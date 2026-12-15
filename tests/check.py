"""Independent deterministic verifier. Reads only JSON from the submission."""
from pathlib import Path
from itertools import permutations,combinations
import csv,json,math,sys
def read(name):
    with (Path(__file__).parent/'input'/(name+'.csv')).open() as f:
        return [[float(v) for v in row[1:]] for row in list(csv.reader(f))[1:]]
def dot(a,b):
    return sum(u*v for u,v in zip(a,b))
def solve(mat,rhs):
    a=[list(row)+[v] for row,v in zip(mat,rhs)]
    for i in range(3):
        j=max(range(i,3),key=lambda j:abs(a[j][i]))
        a[i],a[j]=a[j],a[i]
        if abs(a[i][i])<1e-12:raise ArithmeticError
        a[i]=[v/a[i][i] for v in a[i]]
        for j in range(3):
            if i!=j:a[j]=[v-a[j][i]*w for v,w in zip(a[j],a[i])]
    return [row[-1] for row in a]
I=range(6)
bed=read('bed')
r=[[1,x,y] for x,y,k in bed]
k=[v[2] for v in bed]
dies=read('dies')
kernel=read('kernel')
states=dict(zip(['idle','line','soak'],read('states')))
shim=dict(zip('JKLMNP',[v[0] for v in read('shims')]))
def calibrate():
    trials=[]
    for w,m,n,*data in read('cold'):
        z=solve([[1]+v for v in read('probes')],data[:3])
        f=[(v-zero)*gain for v,(zero,gain) in zip(data[3:],read('loom'))]
        trials.append((z,f,[w,m,n]))
    def valid(p):
        return all(abs(sum(f[p[i]]*r[i][j] for i in I)-b[j])<=1e-5
                   for z,f,b in trials for j in range(3))
    p,=[p for p in permutations(I) if valid(p)]
    h=[round(sum(dot(r[i],z)+f[p[i]]/k[i] for z,f,b in trials)/len(trials),6) for i in I]
    return ''.join('ABCDEF'[i] for i in p),h
mapping,h=calibrate()
def static(t,b,active=I):
    mat=[[sum(k[i]*r[i][a]*r[i][j] for i in active) for j in range(3)] for a in range(3)]
    z=solve(mat,[sum(k[i]*t[i]*r[i][j] for i in active)-b[j] for j in range(3)])
    return z,[k[i]*(t[i]-dot(z,r[i])) for i in I]
def contact(t,b):
    for size in range(6,2,-1):
        for mask in combinations(I,size):
            try:z,f=static(t,b,mask)
            except ArithmeticError:continue
            if all((v>=-1e-8 if i in mask else v<=1e-8) for i,v in enumerate(f)):
                return z,[max(0,v) for v in f]
    raise ArithmeticError('unstable configuration')
def corners(d,z):
    x,y,a,*_=dies[d]
    c=math.cos(math.radians(a));s=math.sin(math.radians(a))
    return [dot([1,x+c*u-s*v,y+s*u+c*v],z) for u,v in [(-9,-6),(9,-6),(9,6),(-9,6)]]
def cycle(route):
    for label,(pre,dec,gain) in states.items():
        # Fixed point by repeated full revolutions, independent of the closed form.
        q=[0]*6
        for turn in range(24):
            for token in route:
                d=int(token)-1
                x,y,_,load,pulse,_=dies[d]
                q=[dec*v+gain*pulse*w for v,w in zip(q,kernel[d])]
                if turn==23:
                    yield label,d,[a+b for a,b in zip(h,q)],[pre+load,x*load,y*load]
def trace(route,pack):
    out={}
    for label,d,t,b in cycle(route):
        z,f=contact([v+shim[c] for v,c in zip(t,pack)],b)
        out[label,d+1]=(f,[v+dies[d][5] for v in corners(d,z)])
    return out
def routes():
    for tail in permutations('23456'):
        p='1'+''.join(tail)
        if sum(min((int(x)-int(y))%6,(int(y)-int(x))%6) for x,y in zip(p,p[1:]+p[:1]))<=10:
            yield p
def search():
    # Positive minimum reaction makes the linear all-engaged solution
    # necessary for a candidate. Superpose each shim pack on each load case.
    packs=[]
    for p in permutations(shim):
        z,f=static([shim[c] for c in p],[0]*3)
        packs.append((f,[v for i in I for v in corners(i,z)]))
    cert={}
    for route in routes():
        forces=[];vals=[[] for _ in I]
        for label,d,t,b in cycle(route):
            z,f=static(t,b)
            forces.append(f)
            vals[d].append([v+dies[d][5] for v in corners(d,z)])
        limits=[(2-min(col)-1e-9,100-max(col)+1e-9) for col in zip(*forces)]
        low=[min(v) for rows in vals for v in zip(*rows)]
        high=[max(v) for rows in vals for v in zip(*rows)]
        best=math.inf;count=0
        for corr,shift in packs:
            if any(v<a or v>b for v,(a,b) in zip(corr,limits)):continue
            count+=1
            lo=min(v+w for v,w in zip(low,shift))
            hi=max(v+w for v,w in zip(high,shift))
            u=math.floor(2*(lo+hi)+.5)/4
            best=min(best,max(hi-u,u-lo))
        cert[route]=(count,best)
    return cert
def num(x):
    return type(x) in (float,int) and abs(x)<1e10 and math.isfinite(x)
def close(x,y):
    return num(x) and abs(x-y)<=1e-5
def vector(x,y):
    return type(x)==list and len(x)==len(y) and all(map(close,x,y))
def records(rows,field):
    if type(rows)!=list:return {}
    out={}
    for row in rows:
        if type(row)!=dict:return {}
        key=row.get('route')
        if field=='trace':
            if type(row.get('die'))!=int or type(row.get('state'))!=str:return {}
            key=(row['state'],row['die'])
        elif type(key)!=str:return {}
        if key in out:return {}
        out[key]=row
    return out
def trace_score(rows,ref):
    data=records(rows,'trace')
    if not data.keys()<=ref.keys():return 0
    return sum(vector(data.get(key,{}).get(field),values[j]) for key,values in ref.items()
               for j,field in enumerate(('forces','heights')))/36
def grade(a):
    scores={}
    scores['loom']=6*(a.get('mapping')==mapping)
    scores['bed']=6*vector(a.get('bed_um'),h)
    scores['as_found']=18*trace_score(a.get('baseline'),trace('123456','JNPKML'))
    cert=search()
    rows=records(a.get('certificate'),'cert')
    correct=0
    if rows.keys()<=cert.keys():
        for p,(n,v) in cert.items():
            row=rows.get(p,{})
            if type(row.get('feasible'))==int and row['feasible']==n and close(row.get('best_um'),v):
                correct+=1
    scores['route_audit']=20*correct/len(cert)
    p=a.get('route');pack=a.get('shims');u=a.get('focus_um')
    if type(p)==str and p in cert and type(pack)==str and len(pack)==6 and set(pack)==set(shim) and num(u) and (4*u)%1==0:
        ref=trace(p,pack)
        valid=all(2-1e-9<=v<=100+1e-9 for f,_ in ref.values() for v in f)
        if valid:
            err=max(abs(v-u) for _,c in ref.values() for v in c)
            scores['mechanical']=10
            scores['release_trace']=15*trace_score(a.get('release'),ref)
            scores['peak']=5*close(a.get('worst_um'),err)
            scores['global']=20*(err<=min(v for n,v in cert.values())+1e-6)
    return scores
def reject_constant(_):raise ValueError
def unique(pairs):
    d=dict(pairs)
    if len(d)!=len(pairs):raise ValueError
    return d
def check(path):
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size>1000000:return {}
        data=json.loads(path.read_bytes(),object_pairs_hook=unique,parse_constant=reject_constant)
        if type(data)!=dict:return {}
    except (ValueError,OSError,RecursionError):return {}
    return grade(data)
if __name__=='__main__':
    scores=check(Path(sys.argv[1]))
    print(json.dumps(scores))
    Path(sys.argv[2]).write_text('%.10f\n'%(sum(scores.values())/100))
