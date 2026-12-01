import os,json,http.client
Q=[5+i+(i+4)//8 for i in range(32)]
N={q:chr(97+2*(i%4)+(i//4)%2)+str(i//4+1) for i,q in enumerate(Q)}
D={1:(4,5),2:(4,5,-4,-5),4:(-4,-5),5:(4,5,-4,-5)}
V=[[0]*46 for _ in range(6)]
for p in (1,2,4,5):
 for i,q in enumerate(Q):
  r=i//4;f=2*(i%4)+r%2
  if p>=4:r=7-r;f=7-f
  c=min(f,7-f)+min(r,7-r)
  v=165+3*c if p in (2,5) else 100+(0,0,2,4,7,12,20,0)[r]+(3 if 2<=r<=5 and 2<=f<=5 else 0)+(8 if r==0 and f in (2,6) else 0)
  V[p][q]=v*(1 if p<3 else -1)
def board(text):
 b=bytearray([3]*46)
 for q,p in zip(Q,text.split()[0]):b[q]='.bB#wW'.index(p)
 return bytes(b)
def gen(b,s):
 c=[];m=[];t=5-s
 def jumps(a,i,p,path,v):
  more=False
  for d in D[p]:
   j=i+d;k=j+d
   if a[j] in (t,t+1) and not a[k]:
    more=True;victim=a[j];a[j]=0
    crown=p==s and (k>=37 if s==1 else k<=8)
    if crown:
     a[k]=s+1;c.append((bytes(a),path+(k,),1,v+V[s+1][k]-V[p][path[0]]-V[victim][j]));a[k]=0
    else:jumps(a,k,p,path+(k,),v-V[victim][j])
    a[j]=victim
  if not more and len(path)>1:
   a[i]=p;c.append((bytes(a),path,1,v+V[p][i]-V[p][path[0]]));a[i]=0
 a=bytearray(b)
 for i in Q:
  p=b[i]
  if p not in (s,s+1):continue
  a[i]=0
  jumps(a,i,p,(i,),0)
  if not c:
   for d in D[p]:
    j=i+d
    if not a[j]:
     a[j]=p+(p==s and (j>=37 if s==1 else j<=8))
     m.append((bytes(a),(i,j),0,V[a[j]][j]-V[p][i]));a[j]=0
  a[i]=p
 return c or m
L={(i,j):max(abs(ord(N[i][0])-ord(N[j][0])),abs(ord(N[i][1])-ord(N[j][1]))) for i in Q for j in Q}
def value(b,v):
 n=32-b.count(0);v=int(v*(120-n)/96)
 if n<7 and abs(v)>80:
  s=1 if v>0 else 4
  kings=[i for i in Q if b[i]==s+1];foes=[i for i in Q if b[i] in (5-s,6-s)]
  if foes:v-=(1 if s==1 else -1)*2*sum(min(L[i,j] for j in foes) for i in kings)
 return v
def search(b,s,q,h,d,a,z,v):
 global nodes
 nodes+=1
 if nodes>limit:raise OverflowError
 if q>=40:return 0
 key=(b,s,q,h);tt=T.get(key);start=a
 if tt and tt[0]>=d and (tt[2]==0 or tt[2]==1 and tt[1]>=z or tt[2]==-1 and tt[1]<=a):return tt[1]
 ms=gen(b,s)
 if not ms:return -10000-h
 if h<=0:return 0
 sign=1 if s==1 else -1
 if d<=0 and not ms[0][2]:return sign*value(b,v)
 d=max(0,d);best=-20000;move=ms[0][1]
 ms.sort(key=lambda m:(tt is not None and m[1]==tt[3],sign*m[3]+H.get((s,m[1][0],m[1][-1]),0)),reverse=True)
 for n,(c,path,cap,delta) in enumerate(ms):
  nd=d-1+(len(ms)==1)
  def child(depth,lo,hi):return -search(c,5-s,0 if cap else q+1,h-1,depth,-hi,-lo,v+delta)
  if n:
   r=int(d>2 and n>2 and not cap and abs(delta)<40 and z==a+1)
   val=child(nd-r,a,a+1)
   if r and val>a:val=child(nd,a,a+1)
   if a<val<z:val=child(nd,a,z)
  else:val=child(nd,a,z)
  if val>best:best=val;move=path
  a=max(a,val)
  if a>=z:
   k=(s,path[0],path[-1]);H[k]=H.get(k,0)+d*d
   break
 T[key]=(d,best,1 if best>=z else -1 if best<=start else 0,move)
 return best
def choose(g):
 global nodes,limit,T,H
 if len(g['legal_moves'])==1:return g['legal_moves'][0]
 text,side,quiet=g['position'].split();b=board(text);s=1 if side=='b' else 4
 q=int(quiet);h=400-g['plies'];T={};H={};nodes=0;limit=30000 if g['plies']<80 else 15000
 move=gen(b,s)[0][1];v=sum(V[b[i]][i] for i in Q);score=0
 for depth in range(1,40):
  try:
   x=search(b,s,q,h,depth,score-32,score+32,v)
   if abs(x-score)>=32:x=search(b,s,q,h,depth,-20000,20000,v)
   score=x
   move=T[b,s,q,h][3]
   if abs(score)>9000:break
  except OverflowError:break
 move=''.join(N[i] for i in move)
 return move if move in g['legal_moves'] else g['legal_moves'][0]
def run():
 from urllib.parse import urlsplit
 u=urlsplit(os.environ['MAKEFUN_ENV_URL'])
 h=http.client.HTTPConnection(u.netloc)
 def post(p,v):
  h.request('POST',u.path.rstrip('/')+p,json.dumps(v),{'Content-Type':'application/json'})
  r=h.getresponse();a=json.loads(r.read())
  if r.status!=200:raise RuntimeError(a)
  return a
 g=post('/game',{})
 while g['status']!='done':
  if g['status']=='your_move':g=post('/move',{'game':g['game'],'move':choose(g)})
  else:
   print(g['game'],g['opponent_name'],g['outcome'],g['reason'],flush=True)
   g=post('/game',{})
if __name__=='__main__':run()
