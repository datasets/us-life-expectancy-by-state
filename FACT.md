# Fact sheet (excluded from DataHub sync)

Run in this folder; it prints every figure quoted in README.md, datapackage.json and the promotion pack.

```
python3 - <<'PY'
import csv
R=list(csv.DictReader(open('data/life-expectancy.csv')))
e={(int(r['year']),r['state'],r['sex']):float(r['life_expectancy_at_birth']) for r in R}
se={(int(r['year']),r['state'],r['sex']):float(r['se_at_birth']) for r in R}
o={(int(r['year']),r['state'],r['sex']):float(r['life_expectancy_at_65']) for r in R}
S=sorted({r['state'] for r in R if r['area_type']=='state'}); DC='District of Columbia'; T='total'
for y in range(2018,2023):
  for x in (T,'male','female'):
    q=sorted(S,key=lambda s:-e[y,s,x]); print(y,x,'top',[(s,e[y,s,x]) for s in q[:3]],'bottom',[(s,e[y,s,x]) for s in q[-3:]],'gap',round(e[y,q[0],x]-e[y,q[-1],x],2),'DC',e[y,DC,x])
d=lambda a,b,s,x=T:e[b,s,x]-e[a,s,x]
q=sorted(S,key=lambda s:d(2019,2022,s)); print('2019-22',[(s,round(d(2019,2022,s),2)) for s in q[:9]+q[-9:]])
z={s:d(2019,2022,s)/(se[2019,s,T]**2+se[2022,s,T]**2)**.5 for s in S}
print('at or above 2019:',*[(x,[s for s in S if d(2019,2022,s,x)>=0]) for x in (T,'male','female')],'not clearly below:',[(s,round(z[s],1)) for s in S if z[s]>-1.96])
print('lowest year not 2021:',{s:min((2020,2021,2022),key=lambda y:e[y,s,T]) for s in S if min((2020,2021,2022),key=lambda y:e[y,s,T])!=2021})
for a,b in ((2019,2020),(2019,2021),(2020,2021),(2021,2022)): v=sorted((round(d(a,b,s),2),s) for s in S); print(a,b,v[:5],v[-5:],'rose:',[s for t,s in v if t>0] if sum(t>0 for t,_ in v)<26 else sum(t>0 for t,_ in v))
w=min(S,key=lambda s:e[2022,s,'female']); print('lowest women',w,e[2022,w,'female'],'men above that',sorted(((e[2022,s,'male'],s) for s in S if e[2022,s,'male']>e[2022,w,'female']),reverse=True))
g=sorted((round(e[2022,s,'female']-e[2022,s,'male'],2),s) for s in S); print('sex gap',g[:3],g[-3:],'DC',round(e[2022,DC,'female']-e[2022,DC,'male'],2),'women longer everywhere, every year',all(e[k[0],k[1],'female']>e[k[0],k[1],'male'] for k in e))
q=sorted(S,key=lambda s:-o[2022,s,T]); print('at 65',[(s,o[2022,s,T]) for s in q[:2]+q[-2:]]); print('se 2022 min,max',sorted((se[2022,s,T],s) for s in S)[::49])
print('US',[(r['year'],r['sex'],r['life_expectancy_at_birth']) for r in csv.DictReader(open('data/us.csv')) if r['sex']==T or r['year'] in ('2022','2024')])
t={(r['state_code'],int(r['age'])):float(r['survivors']) for r in csv.DictReader(open('data/life-tables.csv')) if r['year']=='2022' and r['sex']==T}; v=sorted((l,c) for (c,a),l in t.items() if a==65 and c!='DC'); print('of 100,000 reach 65',v[:3],v[-3:])
PY
```

Outside checks, 23 December 2026:
- At birth, 2018 to 2021: all 612 values and standard errors match the CDC's separate tables on data.cdc.gov (a5a8-jsrq, ncvk-7amm, ss2j-8ajj, it4f-frdc).
- At birth and at 65, 2018 to 2022: all 1,530 values and standard errors (states and DC) match tables A and B of the five printed reports (NVSR 70-01, 70-18, 71-02, 73-07, 74-12), after the Indiana fix below.
- 2022 report's own summary: Hawaii 80.0, West Virginia 72.2; sex gap from 3.6 years (Utah) to 6.9 (New Mexico); 48 states up on 2021, Maine and Vermont down 0.1. Same here.
- 2024 national report: 79.0 in 2024, 78.4 in 2023. Same here.
- Indiana 2019, standard errors for men and women: the Excel file (70-18/IN4.xlsx) gives 0.058 and 0.052 at birth; the printed report and data.cdc.gov give 0.081 and 0.075. The build uses the printed ones.
- 2023 state tables: not on ftp.cdc.gov (folders to 75-05), not on data.cdc.gov, and not found by a web search.
- Same method in all five reports ("the same as that used to estimate" the national tables); population base: 2010-census estimates for 2018 to 2020, "Blended Base" from 2021.
- Differences between years here use unrounded figures, so they can be 0.1 off the difference of the printed ones (Rhode Island 2019 to 2022: 0.2 here, 79.5 to 79.2 in print).
