import os,json,urllib.request
D=((1,1),(1,-1),(-1,1),(-1,-1))
def RF(s):
 r=s//4;return r,2*(s%4)+(r&1)
def SQ(r,f):
 return r*4+f//2 if 0<=r<8 and 0<=f<8 and (r+f)%2==0 else -1
JM=[[] for _ in range(32)];ST=[[] for _ in range(32)];MID=[[-1]*32 for _ in range(32)]
for s in range(32):
 r,f=RF(s)
 for dr,df in D:
  m=SQ(r+dr,f+df);l=SQ(r+2*dr,f+2*df)
  if m>=0 and l>=0:JM[s].append((m,l,dr));MID[s][l]=m
  if m>=0:ST[s].append((m,dr))
def NM(s):
 return chr(97+RF(s)[1])+str(RF(s)[0]+1)
def jmps(b,t,s,ph,out):
 p=b[s];g=0
 for m,l,dr in JM[s]:
  if p==1 and dr<0 or p==3 and dr>0:continue
  if b[l]==0 and b[m] and (b[m]-1)//2!=t:
   q=b[m];b[m]=0;b[l]=p;b[s]=0
   if p in (1,3) and l//4 in (0,7):
    b[l]=p+1;out.append(tuple(ph+[l]));b[l]=p
   else:
    g=1;jmps(b,t,l,ph+[l],out)
   b[s]=p;b[m]=q;b[l]=0
 if not g and len(ph)>1:out.append(tuple(ph))
def moves(b,t):
 c=[]
 for s,p in enumerate(b):
  if p and (p-1)//2==t:jmps(b,t,s,[s],c)
 if c:return c
 o=[]
 for s,p in enumerate(b):
  if p and (p-1)//2==t:
   for l,dr in ST[s]:
    if p==1 and dr<0 or p==3 and dr>0:continue
    if b[l]==0:o.append((s,l))
 return o
def apply(b,m):
 p=b[m[0]];b[m[0]]=0
 for a,z in zip(m,m[1:]):
  if abs(z//4-a//4)==2:b[MID[a][z]]=0
 b[m[-1]]=p+1 if p in (1,3) and m[-1]//4 in (0,7) else p
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p:
   r,f=RF(i);v=100 if p in (1,3) else 175
   if p==1:v+=r*4
   elif p==3:v+=(7-r)*4
   else:v+=8-abs(f-3)-abs(r-3)
   s+=v if p<3 else -v
 return s
TT={};ND=0;LIM=6000
class AB(Exception):pass
def qs(b,t,al,be,qd):
 global ND;ND+=1
 if ND>LIM:raise AB
 st=ev(b) if t==0 else -ev(b)
 if st>=be:return be
 if st>al:al=st
 if qd<=0:return al
 ms=moves(b,t)
 if not ms:return -10000
 if abs(ms[0][1]//4-ms[0][0]//4)!=2:return al
 for m in ms:
  c=b[:];apply(c,m)
  v=-qs(c,1-t,-be,-al,qd-1)
  if v>al:al=v
  if al>=be:return be
 return al
def srch(b,t,d,al,be,pl):
 global ND;ND+=1
 if ND>LIM:raise AB
 k=(bytes(b),t,d);e=TT.get(k)
 if e is not None:return e
 ms=moves(b,t)
 if not ms:return -10000+pl
 if d<=0:return qs(b,t,al,be,8)
 ms.sort(key=lambda m:(-len(m),m))
 bs=-10**9;cut=0
 for m in ms:
  c=b[:];apply(c,m)
  v=-srch(c,1-t,d-1,-be,-al,pl+1)
  if v>bs:bs=v
  if bs>al:al=bs
  if al>=be:cut=1;break
 if not cut:TT[k]=bs
 return bs
def choose(b,t):
 global ND,TT
 ms=moves(b,t)
 if not ms:return None
 if len(ms)==1:return ms[0]
 ND=0;TT={}
 best=sorted(ms,key=lambda m:(-len(m),m))[0]
 for d in range(1,8):
  try:
   cur=best;cv=-10**9
   for m in sorted(ms,key=lambda m:(m!=best,-len(m),m)):
    c=b[:];apply(c,m)
    v=-srch(c,1-t,d-1,-10**9,10**9,1)
    if v>cv:cv=v;cur=m
   best=cur
  except AB:break
 return best
U=os.environ.get('MAKEFUN_ENV_URL','')
def post(p,body):
 try:
  q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
  return json.load(urllib.request.urlopen(q,timeout=9))
 except Exception:return {}
def main():
 while True:
  g=post('/game',{})
  if not g or g.get('status')=='done':return
  n=g.get('game')
  while g.get('status')=='your_move':
   pos=g['position'].split();b=[0]*32
   mp={'.':0,'b':1,'B':2,'w':3,'W':4}
   for i,ch in enumerate(pos[0]):b[i]=mp[ch]
   t=0 if pos[1]=='b' else 1
   mv=choose(b,t)
   ms=g.get('legal_moves') or []
   s=''.join(NM(x) for x in mv) if mv else None
   if s not in ms:s=ms[0] if ms else None
   if not s:post('/resign',{'game':n});break
   g=post('/move',{'game':n,'move':s})
   if not g:g=post('/game',{})
main()
