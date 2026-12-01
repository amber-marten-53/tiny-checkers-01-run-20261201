import os,json,http.client
Q=[5+i+(i+4)//8 for i in range(32)]
N={q:chr(97+2*(i%4)+(i//4)%2)+str(i//4+1) for i,q in enumerate(Q)}
D={1:(4,5),2:(4,5,-4,-5),4:(-4,-5),5:(4,5,-4,-5)}
def board(text):
 b=bytearray([3]*46)
 for q,p in zip(Q,text.split()[0]):b[q]='.bB#wW'.index(p)
 return bytes(b)
def gen(b,s):
 c=[];m=[];t=5-s
 def jumps(a,i,p,path):
  more=False
  for d in D[p]:
   j=i+d;k=j+d
   if a[j] in (t,t+1) and not a[k]:
    more=True;v=a[j];a[j]=0
    crown=p==s and (k>=37 if s==1 else k<=8)
    if crown:
     a[k]=s+1;c.append((bytes(a),path+(k,),1));a[k]=0
    else:jumps(a,k,p,path+(k,))
    a[j]=v
  if not more and len(path)>1:
   a[i]=p;c.append((bytes(a),path,1));a[i]=0
 a=bytearray(b)
 for i in Q:
  p=b[i]
  if p not in (s,s+1):continue
  a[i]=0
  jumps(a,i,p,(i,))
  if not c:
   for d in D[p]:
    j=i+d
    if not a[j]:
     a[j]=p+(p==s and (j>=37 if s==1 else j<=8))
     m.append((bytes(a),(i,j),0));a[j]=0
  a[i]=p
 return c or m
def choose(g):
 s=1 if g['position'].split()[1]=='b' else 4
 return ''.join(N[i] for i in max(gen(board(g['position']),s),key=lambda m:len(m[1]))[1])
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
