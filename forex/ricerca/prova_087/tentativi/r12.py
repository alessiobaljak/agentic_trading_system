# fondi europei: a 42 e 90 giorni, per fondo
from lib import *
from r8 import *
ZF=zflu(F,P)
def S(x,h): return x.rolling(h,min_periods=h//2).sum()/h**.5/1.5
N={"251851":"Australia","251860":"Europa","251861":"Europa acc","251863":"Europa exUK","251866":"Giappone","251867":"Giappone IMI","251868":"Giapp cop EUR","251869":"Giapp cop GBP","251871":"Corea","251857":"Emergenti","251858":"Emerg acc","251874":"Pac exJ","251875":"Polonia","251877":"Sudafrica","251878":"Taiwan","251879":"Turchia","251881":"Mondo","251882":"Mondo core","251891":"Mondo cop EUR","251892":"Mondo cop GBP","251929":"Stoxx Eu50","253712":"Eurostoxx50","253716":"FTSE100","253717":"MIB","253721":"Canada","253729":"EMU","253732":"Giappone acc","253734":"Messico","253735":"Pac exJ core","253739":"UK","253740":"USA","253742":"Nikkei","253744":"Treas 3-7","253745":"Treas 7-10","251900":"SP500","253743":"SP500 acc","251903":"SP500 cop EUR","251904":"SP500 cop GBP"}
if __name__=="__main__":
    for h in (42,):
        for k,n in N.items():
            if "uk_"+k not in ZF: continue
            x=ZF["uk_"+k]; riga(f"{n} -> EUR/USD {h}",S(x,h).to_frame("EUR"),["EUR"]); 
            pr_={"Austr":["AUD"],"Pac":["AUD"],"Giap":["JPY"],"Nikk":["JPY"],"Polo":["PLN"],"Suda":["ZAR"],"Turc":["TRY"],"Cana":["CAD"],"Mess":["MXN"],"FTSE":["GBP"],"UK":["GBP"]}
            for a,c in pr_.items():
                if n.startswith(a): riga(f"   {n} -> {c[0]}/USD",S(x,h).to_frame(c[0]),c)
