from base import *
z=zeta(netto()); print({d:round(float(z[d]),4) for d in ("2021-12-30","2024-04-29","2024-09-27","2024-11-27","2022-06-29","2020-07-30")})
for so in (.48,.49,.495,.499,.505,.51,.52,.53,.54): d=conto(a_T0(quote_v1(z,so,-so)),*P1); print(so,round(100*(ann(d.x)-ann(d.spy)),2),round(100*(ann(d.loc['2019':].x)-ann(d.loc['2019':].spy)),2),end=" ; ")
print()
M=pd.read_pickle("/tmp/claude-0/s/783908924507/scratchpad/rev155/mesi.pkl")
from scipy import stats
for k,m in (("2010-18",M["2010":"2018"]),("2019-24",M["2019":"2024"])):
    g=stats.linregress(m.z,m.spy); print(k,"pendenza",round(100*g.slope,2),"errore",round(100*g.stderr,2),"distanza da -1,2 in errori",round((100*g.slope+1.2)/(100*g.stderr),2))
