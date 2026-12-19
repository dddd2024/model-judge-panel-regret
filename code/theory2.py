"""Follow-up certificates from the released 20-class multiplicities. No old enumerations rerun."""
from audit_core import *
def verify():
 # Enumerate possible complementary-row sizes and minority placements.
 patterns={0:[(1,1,1,1,1,1)],-1:[(2,1,1,1,1),(3,1,1,1)],-3:[(2,2,2),(4,2),(6,)]}
 anchors=[[(0,F(7,9))],[(0,F(2,3)),(F(1,10),F(1,2))],[(F(9,80),F(17,48))],[(F(9,20),F(1,4))]]
 target=[F(7,75),F(2,25),F(39,500),F(12,125)]
 profiles_by_m=[]
 for m in range(4):
  S=((6-2*m)**2-6)//2;cases=set();ranges={}
  for v,shapes in patterns.items():
   vals=set()
   for shape in shapes:
    for ns in product(*(range(k+1)for k in shape)):
     if sum(ns)!=m:continue
     A=10*sum(math.comb(k,2)-2*j*(k-j)for k,j in zip(shape,ns))-S
     vals.add(A);cases.add((A,-9*(3+2*v)))
   ranges[v]=[min(vals),max(vals)]
  # Independent rational lower certificates: plane tuples (A,B,weight).
  checks=[ [(-15,-27,F(1,2)),(135,27,F(1,2))],
           [(-15,-9,F(3,4)),(45,27,F(1,4))],
           [(1,-27,F(1,2)),(71,27,F(1,20)),(-9,27,F(9,20))],
           [(3,-27,F(3,10)),(33,-9,F(3,10)),(-27,27,F(4,10))] ][m]
  assert all((a,b)in cases for a,b,c in checks)
  assert sum(c for a,b,c in checks)==1
  # For m=2 solve 1/2 + 71p -9(1/2-p)=0.
  assert sum(c*a for a,b,c in checks)>=0 and sum(c*b for a,b,c in checks)==0
  assert sum(c*(-min(a,0)-min(b,0))for a,b,c in checks)==target[m]*225
  for x,y in anchors[m]:
   assert 0<=x<=1 and 0<=y<=1
   assert max(a*x+b*y-min(a,0)-min(b,0)for a,b in cases)==target[m]*225
  profiles_by_m.append(dict(m=m,ranges=ranges,optimal=[[str(x),str(y)]for x,y in anchors[m]],regret=str(target[m])))
 # Construct witnesses independently for the extended surfaces.
 bases=['124 235 346 451 562 613','123 145 246 356 125 346','123 145 246 356 123 456',
        '123 456 124 356 125 346','123 456 123 456 124 356','123 456 123 456 123 456']
 for l,base in enumerate(bases):
  x=[sum(1<<(int(t)-1) for t in part)for part in base.split()]
  assert margins(x)==((3,)*6,(3,)*6)
  v=sum(int(x[i]==x[j])-int(x[i]+x[j]==63) for i,j in pairs(6))
  for z in range(1,64):
   b=[1-2*y for y in ar(z)]
   a=sum(b[i]*b[j]*(9 if x[i]==x[j] or (x[i]+x[j]==63)else -1) for i,j in pairs(6))
   h,g,d=moments(x,z)
   assert all(F(int(e),D)==F(36+v,25)+F(a*int(rr[j,2]),675)+F((3+2*v)*int(tt[j,3]-tt[j,0]),75)for j,e in enumerate(d))
   assert np.all(g+h-d==D*36//25)
 Y=np.stack([rr[:,2],rt[:,2],tt[:,0],tt[:,3]]).T
 assert np.linalg.matrix_rank(Y-Y[U])==4
 assert (mult@Y==np.array([2250,24780,14580,2040])).all()
 assert (2*tt[:,0]>=3*tt[:,3]).all() and (tt[:,0]-tt[:,3]<=3).all()
 assert (rt[:,2]>=2*(tt[:,3]+rr[:,2])).all()
 # All convex choices pinned to reference RR and RT. Verify vertices via exact 3 by 3 systems.
 from fractions import Fraction
 from itertools import combinations as choose
 def det(m):
  a,b,c=m;return a[0]*(b[1]*c[2]-c[1]*b[2])-b[0]*(a[1]*c[2]-a[2]*c[1])+c[0]*(a[1]*b[2]-a[2]*b[1])
 vertices=set();full=0
 for subset in choose(range(K),3):
  mat=[[757,757*int(rr[j,2]),757*int(rt[j,2])]for j in subset];den=det(mat)
  if not den:continue
  w=[F(det(mat[:l]+[[757,225,2478]]+mat[l+1:]),den)for l in range(3)]
  if min(w)<0:continue
  full+=1
  v0,v3=[sum(c*int(tt[j,h]) for c,j in zip(w,subset)) for h in [0,3]]
  assert v3<=6*F(169,757)
  vertices.add((v0,v3))
 u=F(169,757);assert {(0,0),(3,0),(9*u,6*u),(3+6*u,6*u)}<=vertices
 # Six originals, five retained-plus-departure seats.
 count=0;counts=Counter()
 for pi in permutations(range(6)):
  if any(i==v for i,v in enumerate(pi)):continue
  t=[set(range(6))-{j}for j in pi];r=[a-{i}for i,a in enumerate(t)]
  assert {len(a&b)for a,b in combinations(t,2)}=={4}
  assert Counter(len(r[i]&t[j])for i,j in permutations(range(6),2))=={3:24,4:6}
  counts[sum(r[i]==r[j]for i,j in pairs(6))]+=1;count+=1
 assert count==265
 save('theory2',dict(cases=profiles_by_m,witness_columns=6*63,classes=K,
 affine_dimension=4,feasible_bases=full,tt_images=len(vertices),negative_control=count,repeated=dict(counts)))
 print(profiles_by_m,'bases',full,'five',count)
if __name__=='__main__':verify()
