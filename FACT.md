# Fact sheet (excluded from DataHub sync)

Run in this folder; it prints every figure quoted in README.md, datapackage.json and the promotion pack.

```
python3 - <<'PY'
import csv
R=list(csv.DictReader(open('data/life-expectancy.csv')))
e={(int(r['year']),r['state'],r['sex']):float(r['life_expectancy_at_birth']) for r in R}
se={(int(r['year']),r['state'],r['sex']):float(r['se_at_birth']) for r in R}
o={(int(r['year']),r['state'],r['sex']):float(r['life_expectancy_at_65']) for r in R}
S=sorted({r['state'] for r in R if r['area_type']=='state'}); DC='District of Columbia'; T='total'; L=2024
for y in range(2018,L+1):
  for x in (T,'male','female') if y in (2019,L) else (T,):
    q=sorted(S,key=lambda s:-e[y,s,x]); print(y,x,'top',[(s,e[y,s,x]) for s in q[:8]],'bottom',[(s,e[y,s,x]) for s in q[-8:]],'gap',round(e[y,q[0],x]-e[y,q[-1],x],2),'DC',e[y,DC,x])
d=lambda a,b,s,x=T:e[b,s,x]-e[a,s,x]
q=sorted(S,key=lambda s:-d(2019,L,s)); print('change 2019 to',L,[(s,round(d(2019,L,s),2)) for s in q])
for x in (T,'male','female'):
  z={s:d(2019,L,s,x)/(se[2019,s,x]**2+se[L,s,x]**2)**.5 for s in S}
  print(x,'above/below 2019',sum(d(2019,L,s,x)>0 for s in S),sum(d(2019,L,s,x)<0 for s in S),'| 95% test: clearly above',[s for s in S if z[s]>1.96],'clearly below',[s for s in S if z[s]<-1.96],'too close',[(s,round(z[s],1)) for s in S if abs(z[s])<=1.96])
  print('  counts',sum(z[s]>1.96 for s in S),sum(z[s]<-1.96 for s in S),sum(abs(z[s])<=1.96 for s in S),'with a 99% test',sum(z[s]>2.58 for s in S),sum(z[s]<-2.58 for s in S))
print('at or above 2019 in 2022',[s for s in S if d(2019,2022,s)>=0],'2023',sum(d(2019,2023,s)>=0 for s in S))
low={s:min((2020,2021,2022,2023),key=lambda y:e[y,s,T]) for s in S}; print('lowest year not 2021:',{s:y for s,y in low.items() if y!=2021}); print('fall to lowest',sorted((round(e[low[s],s,T]-e[2019,s,T],2),s) for s in S)[:4])
for a,b in ((2019,2020),(2023,2024)): v=sorted((round(d(a,b,s),2),s) for s in S); print(a,b,v[:4],v[-4:],'rose',sum(t>0 for t,_ in v))
w=min(S,key=lambda s:e[L,s,'female']); print('lowest women',w,e[L,w,'female'],se[L,w,'female'],'men above that',sorted(((e[L,s,'male'],s) for s in S if e[L,s,'male']>e[L,w,'female']),reverse=True))
g=sorted((round(e[L,s,'female']-e[L,s,'male'],2),s) for s in S); print('sex gap',g[:3],g[-3:],'DC',round(d(L,L,DC)+e[L,DC,'female']-e[L,DC,'male'],2))
q=sorted(S,key=lambda s:-o[L,s,T]); print('at 65',[(s,o[L,s,T]) for s in q[:2]+q[-2:]]); print('se min,max',L,sorted((se[L,s,T],s) for s in S)[::49],'DC 2019 to',L,round(d(2019,L,DC),2),se[2019,DC,T],se[L,DC,T])
q=sorted(S,key=lambda s:-e[L,s,T]); print('top gaps in se',[(q[i],q[i+1],round((e[L,q[i],T]-e[L,q[i+1],T])/(se[L,q[i],T]**2+se[L,q[i+1],T]**2)**.5,1)) for i in (0,1,2,3,46,47,48)])
print('US',[(r['year'],r['sex'],r['life_expectancy_at_birth']) for r in csv.DictReader(open('data/us.csv')) if r['sex']==T or r['year'] in ('2019','2024')])
PY
```

Outside checks, 23 December 2026:
- At birth, 2018 to 2024: all 1,092 values and standard errors (states, DC and US) match the file behind CDC's own state map (cdc.gov/nchs/data-visualization/state-life-expectancy/2024.htm, data/USLT_State_2018_2024.csv).
- At birth, 2018 to 2021: the same against data.cdc.gov (a5a8-jsrq, ncvk-7amm, ss2j-8ajj, it4f-frdc), 612 values.
- At birth and at 65, 2018 to 2022: all 1,530 values and standard errors (states and DC) match tables A and B of the five printed reports (NVSR 70-01, 70-18, 71-02, 73-07, 74-12), after the Indiana fix below. For 2023 and 2024 CDC gives no table at 65 to check against; the figures are read from its Excel life tables.
- 2024 national report (NVSR 75-05): 79.0 in 2024, 78.4 in 2023. Same here.
- Back to 2019? On unrounded figures 26 states were above 2019 in 2024 and 24 below (Georgia by less than 0.01). Test: change divided by the root of the two squared standard errors, beyond 1.96 either way: 14 above, 14 below, 22 neither. The figures printed to one decimal would count about 30 at or above, because ties round to zero.
- Top places in 2024: New Jersey and Massachusetts differ by 0.02 years, within chance. Hawaii (fourth) and Connecticut also.
- Method: working papers 001 (2 November 2026, for 2023) and 002 (30 November 2026, for 2024) use final deaths and "the same" methodology as the national tables, as the earlier reports do. CDC says working papers have had scientific review but not its routine editorial and publication review.
- Population base: 2010-census estimates for 2018 to 2020, "Blended Base" from 2021 to 2024.
- Indiana 2019, standard errors for men and women: the Excel file (70-18/IN4.xlsx) gives 0.058 and 0.052 at birth; the printed report, data.cdc.gov and the map file give 0.081 and 0.075. The build uses the printed ones.
