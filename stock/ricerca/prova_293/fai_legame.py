"""Prova 293: il legame nome dei reclami -> simbolo quotato negli Stati Uniti, fatto a mano il 31/12/2026 PRIMA di ogni rendimento.
Ogni voce: numero del nome nell'elenco dei candidati (almeno 30 reclami in una finestra di 12 mesi), poi i periodi: simbolo (più simboli della
stessa serie separati da |), dal mese, al mese (vuoto = tutto). Chi non è nell'elenco non è quotato (o non si riconosce) e non entra.
Uso: python3 -m stock.ricerca.prova_293.fai_legame  ->  legame_reclami.csv"""
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_293")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p293")


def candidati():
    d = pd.read_csv(DATI / "reclami_mese.csv.gz")
    T = d.pivot_table(index="mese", columns="societa", values="reclami", aggfunc="sum").reindex([str(m) for m in pd.period_range("2015-01", "2024-12", freq="M")]).fillna(0)
    c = T.rolling(12, min_periods=1).sum().max()
    return sorted(c[c >= 30].index)


# numero|simbolo,dal,al;simbolo,dal,al|nota  (il numero è quello del primo elenco, i nomi sono scritti per esteso sotto)
MAPPA = """
EQUIFAX, INC.=EFX
TRANSUNION INTERMEDIATE HOLDINGS, INC.=TRU
JPMORGAN CHASE & CO.=JPM
WELLS FARGO & COMPANY=WFC
BANK OF AMERICA, NATIONAL ASSOCIATION=BAC
CAPITAL ONE FINANCIAL CORPORATION=COF
CITIBANK, N.A.=C
SYNCHRONY FINANCIAL=SYF
AMERICAN EXPRESS COMPANY=AXP
Navient Solutions, LLC.=NAVI
U.S. BANCORP=USB
Portfolio Recovery Associates, LLC=PRAA
Bread Financial Holdings, Inc.=ADS|BFH
DISCOVER BANK=DFS
ENCORE CAPITAL GROUP INC.=ECPG
Atlantic Credit & Finance, Inc.=ECPG#controllata di Encore
Paypal Holdings, Inc=PYPL,2015-07,
TD BANK US HOLDING COMPANY=TD
PNC Bank N.A.=PNC
LEXISNEXIS=RELX#controllata di RELX
ID Analytics, Inc.=LOCK,,2017-01;SYMC|GEN,2017-02,2018-01;RELX,2018-02,#LifeLock, poi Symantec, poi RELX
Ocwen Financial Corporation=OCN|ONIT
PHH Mortgage Services Corporation=PHH,,2018-09;OCN|ONIT,2018-10,
ALLY FINANCIAL INC.=ALLY
BARCLAYS BANK DELAWARE=BCS#certificato estero
TRUIST FINANCIAL CORPORATION=TFC,2019-12,
BB&T CORPORATION=TFC#la serie TFC è la storia di BB&T
SUNTRUST BANKS, INC.=STI,,2019-11;TFC,2019-12,
Nelnet, Inc.=NNI
GREAT LAKES=NNI,2018-02,#comprata da Nelnet
Shellpoint Partners, LLC=NRZ|RITM,2018-07,
Caliber Home Loans, Inc.=NRZ|RITM,2021-09,
CITIZENS FINANCIAL GROUP, INC.=CFG
Mr. Cooper Group Inc.=NSM,,2018-07;COOP|WMIH#stessa società: COOP entra in borsa col nuovo nome ad agosto 2018 e porta la sua storia
NATIONSTAR MORTGAGE LLC=NSM,,2018-07;COOP|WMIH#stessa società: COOP entra in borsa col nuovo nome ad agosto 2018 e porta la sua storia
Seterus, Inc.=IBM,,2018-12;COOP,2019-02,
SELECT PORTFOLIO SERVICING, INC.=CS,,2023-05;UBS,2023-06,#controllata di Credit Suisse, poi UBS
Block, Inc.=SQ|XYZ
Santander Consumer USA Holdings Inc.=SC,,2022-01;SAN,2022-02,
SANTANDER HOLDINGS USA, INC.=SAN#certificato estero
SANTANDER BANK, NATIONAL ASSOCIATION=SAN#certificato estero
SANTANDER BANCORP=SAN#certificato estero
GOLDMAN SACHS BANK USA=GS
FIFTH THIRD FINANCIAL CORPORATION=FITB
Ditech Financial LLC=WAC|DHCP,,2019-01
Reverse Mortgage Solutions, Inc.=WAC|DHCP,,2019-01
CREDIT ACCEPTANCE CORPORATION=CACC
Fidelity National Information Services, Inc. (FNIS)=FIS
Coinbase, Inc.=COIN
HSBC NORTH AMERICA HOLDINGS INC.=HSBC#certificato estero
LoanCare, LLC=FNF#controllata di Fidelity National Financial
Fidelity National Financial, Inc=FNF
REGIONS FINANCIAL CORPORATION=RF
M&T BANK CORPORATION=MTB
General Motors Financial Company, Inc.=GM
OneMain Finance Corporation=OMF,2015-11,
ONEMAIN FINANCE CORPORATION=OMF,2015-11,
ONEMAIN FINANCIAL HOLDINGS, LLC.=C,,2015-10;OMF,2015-11,
Comerica=CMA
Affirm Holdings, Inc=AFRM
KEYCORP=KEY
HUNTINGTON NATIONAL BANK, THE=HBAN
HUNTINGTON NATIONAL BANK, THE - FIRSTMERIT BANK, N.A. BRANCH=FMER,,2016-08;HBAN,2016-09,
TOYOTA MOTOR CREDIT CORPORATION=TM#certificato estero
CORELOGIC INC=CLGX,,2021-05
Maximus Federal Services, Inc.=MMS
BBVA FINANCIAL CORPORATION=BBVA,,2021-05;PNC,2021-06,
Rocket Mortgage, LLC=RKT
BMO BANK NATIONAL ASSOCIATION=BMO
BANK OF THE WEST=BMO,2023-02,#prima di BNP Paribas, non quotata
Netspend Corporation=TSS,,2019-08;GPN,2019-09,2023-04
HEARTLAND PAYMENT SYSTEMS INC=HPY,,2016-04;GPN,2016-05,
PENNYMAC LOAN SERVICES, LLC.=PFSI
HCFS Healthcare Financial Services of TeamHealth=TMH,,2017-01
SLM CORPORATION=SLM
Earnest Inc.=NAVI,2017-11,
Credit Karma, LLC=INTU,2020-12,
WESTERN UNION COMPANY, THE=WU
Synovus Bank=SNV
CURO Intermediate Holdings=CURO
AMERICAN HONDA FINANCE CORP=HMC#certificato estero
ENOVA INTERNATIONAL, INC.=ENVA
Atlanticus Services Corporation=ATLC
Flagstar Bank, N.A.=FBC,,2022-11;NYCB|FLG,2022-12,
Flagstar Bank, National Association=FBC,,2022-11;NYCB|FLG,2022-12,
NEW YORK COMMUNITY BANCORP INC=NYCB|FLG
MONEYGRAM PAYMENT SYSTEMS WORLDWIDE INC=MGI,,2023-05
Conn's, Inc.=CONN
LD Holdings Group, LLC=LDI
FORD MOTOR CREDIT CO.=F
MoneyLion Inc.=ML
World Acceptance Corporation=WRLD
ACIMA CREDIT, LLC=RCII|UPBD,2021-02,
RoundPoint Mortgage Servicing LLC=TWO,2023-10,
Consumer Portfolio Services, Inc.=CPSS
CarMax, Inc.=KMX
FISERV FINXACT CORE=FISV
First Data Corporation=FDC,,2019-07;FISV,2019-08,
Conduent Incorporated=CNDT
ACS Education Services=XRX,,2016-12;CNDT,2017-01,
ROBINHOOD MARKETS INC.=HOOD
TCF NATIONAL BANK=TCB|TCFX,,2019-07;TCF,2019-08,2021-05;HBAN,2021-06,
TCF FINANCIAL CORPORATION=TCB|TCFX,,2019-07;TCF,2019-08,
SOFI TECHNOLOGIES, INC.=SOFI
Social Finance, Inc.=SOFI
AmeriHome Mortgage Company, LLC=WAL,2021-04,
WESTERN ALLIANCE BANCORPORATION=WAL
FactorTrust, Inc.=TRU,2017-12,
Lending Club Corp=LC|HAPN
Upstart Holdings, Inc.=UPST
BANCO POPULAR DE PUERTO RICO=BPOP
POPULAR BANK=BPOP
STERLING JEWELERS, INC.=SIG
United Shore Financial Services, LLC=UWMC
WEBSTER BANK, NATIONAL ASSOCIATION=WBS
OPORTUN FINANCIAL CORPORATION=OPRT
TENET HEALTHCARE CORPORATION=THC
Community Health Investment Company, LLC.=CYH
FIRST CITIZENS BANCSHARES, INC.=FCNCA
CIT BANK, NATIONAL ASSOCIATION=CIT,,2021-12;FCNCA,2022-01,
FIRST ADVANTAGE CORPORATION=FA
First Advantage LNS Inc.=FA
FIRST HORIZON BANK=FHN
FIRST HORIZON BANK - WEST CONGRESS STREET BRANCH=FHN
Blackhawk Network Holdings Inc.=HAWK,,2018-05
Regional Management Corporation=RM
EVERBANK, NATIONAL ASSOCIATION=EVER,,2017-05
Google Compare Credit Cards Inc.=GOOGL
CHARLES SCHWAB CORPORATION, THE=SCHW
Opportunity Financial, LLC=OPFI
Home Point Financial Corporation=HMPT
AXOS FINANCIAL, INC.=BOFI|AX
FIRST NATIONAL BANK OF PENNSYLVANIA=FNB
ZIONS BANCORPORATION=ZION
Carvana Group, LLC=CVNA
Risecredit, LLC=ELVT,,2023-02
COMMERCE BANK=CBSH
BANK OF NEW YORK MELLON CORPORATION, THE=BK|BNY
21ST MORTGAGE CORP.=BRK.B#controllata di Berkshire
VANDERBILT MORTGAGE & FINANCE, INC=BRK.B#controllata di Berkshire
Scott Fetzer Financial Group Inc.=BRK.B#controllata di Berkshire
GreenSky, LLC=GSKY,,2022-02;GS,2022-03,
GREENSKY OPERATIONS, LLC=GS,2023-01,2024-03
FIRSTBANK PUERTO RICO=FBP
Remitly, Inc.=RELY
PEOPLE'S UNITED BANK, NATIONAL ASSOCIATION=PBCT,,2022-03;MTB,2022-04,
U.S. BANK NATIONAL ASSOCIATION - SAN FRANCISCO MAIN BRANCH=USB
ASSOCIATED BANC-CORP=ASB
BOK FINANCIAL CORP=BOKF
ADP Inc.=ADP
Automatic Data Processing, Inc.=ADP
Harley Davidson Financial Services Inc=HOG
OPTUM BANK, INC.=UNH
Performant Financial Corporation=PFMT
Guild Holdings Company=GHLD
VALLEY NATIONAL BANCORP=VLY
UMB FINANCIAL CORPORATION=UMBF
AMERIS BANCORP=ABCB
Sterling Infosystems Inc.=STER
Stellantis Financial Services US Corp.=STLA
MUFG AMERICAS HOLDINGS CORPORATION=MUFG,,2022-11;USB,2022-12,
WSFS FINANCIAL CORPORATION=WSFS
OLD NATIONAL BANCORP=ONB
Tesla, Inc.=TSLA
HANCOCK WHITNEY BANK=HBHC|HWC
UMPQUA HOLDINGS CORPORATION=UMPQ,,2023-02;COLB,2023-03,
COLUMBIA BANKING SYSTEM, INC.=COLB
Sezzle Inc.=SEZL
MORGAN STANLEY & CO. LLC=MS
EAST WEST BANK=EWBC
FULTON FINANCIAL CORPORATION=FULT
CULLEN/FROST BANKERS, INC.=CFR
Verisk Analytics Inc=VRSK
TRUSTMARK CORPORATION=TRMK
Altisource Portfolio Solutions, S.à r.l.=ASPS
XOOM CORPORATION=XOOM,,2015-10;PYPL,2015-11,
Americas Car-Mart, Inc.=CRMT
SIMMONS FIRST NATIONAL CORPORATION=SFNC
SOUTHSTATE BANK CORPORATION=SSB
BANKMOBILE TECHNOLOGIES, INC=BMTX
TFS FINANCIAL CORPORATION=TFSL
Finance of America Holdings LLC=FOA
Dave Operating, LLC=DAVE
Nicholas Financial Inc.=NICK
BANK OF HAWAII CORPORATION=BOH
PROSPERITY BANCSHARES, INC.=PB
STERLING BANCORP=SBT
WAFD BANK=WAFD
FIRST HAWAIIAN, INC.=FHB
BANK OZK=OZRK|OZK
CITY NATIONAL BANK=CYN,,2015-10;RY,2015-11,
FIRST AMERICAN FINANCIAL CORPORATION=FAF
Lennar Financial Services, LLC=LEN
FIRST NIAGARA FINANCIAL GROUP, INC.=FNFG,,2016-07;KEY,2016-08,
NORTHWEST BANCSHARES INC=NWBI
FIRST INTERSTATE BANCSYSTEM, INC.=FIBK
FIRST MIDWEST BANCORP, INC.=FMBI,,2022-01;ONB,2022-02,
BANCORPSOUTH BANK=CADE#la serie CADE è la storia di BancorpSouth
CADENCE BANK=CADE
E*TRADE BANK=ETFC,,2020-09;MS,2020-10,
CUSTOMERS BANCORP, INC=CUBI
MB FINANCIAL, INC.=MBFI,,2019-03;FITB,2019-04,
UNITED BANKSHARES, INC.=UBSI
INVESTORS BANK=ISBC,,2022-03;CFG,2022-04,
PRIMELENDING, A PLAINSCAPITAL COMPANY=HTH
HILLTOP HOLDINGS, INC=HTH
Informative Research=STC,2021-07,#comprata da Stewart
IMPAC MORTGAGE HOLDINGS, INC.=IMH
ASTORIA BANK=AF,,2017-09;STL,2017-10,
The J. G. Wentworth Company=JGW,,2017-12
BANKUNITED, NATIONAL ASSOCIATION=BKU
Atlantic Union Bankshares, Inc.=UBSH|AUB
Sunlight Financial LLC=SUNL
COMMUNITY FINANCIAL SYSTEM, INC.=CBU
RENASANT CORPORATION=RNST
LINCOLN EDUCATIONAL SERVICES CORPORATION=LINC
FIRST REPUBLIC BANK=FRC|FRCB
ASTA FUNDING INC.=ASFI,,2020-06
NVR INC.=NVR
STONEGATE MORTGAGE CORPORATION=SGM,,2017-05
BANNER CORPORATION=BANR
WESBANCO BANK, INC.=WSBC
EZCORP, INC.=EZPW
AppFolio, Inc.=APPF
UNITED COMMUNITY BANK=UCB|UCBI
NBT BANCORP INC.=NBTB
CIBC BANCORP USA INC.=CM
FIRST MERCHANTS CORPORATION=FRME
TEXAS CAPITAL BANCSHARES, INC.=TCBI
FlexShopper, Inc=FPAY
CASH AMERICA INTERNATIONAL, INC.=CSH,,2016-08;FCFS,2016-09,
FIRST COMMONWEALTH FINANCIAL CORPORATION=FCF
Sunnova Energy Corporation=NOVA
Meta Payments Inc.=META
Ria Envia, LLC=EEFT#controllata di Euronet
Skrill USA, Inc.=PSFE
HireRight Solutions, Inc.=HRT
"""


def main():
    righe = []
    for riga in MAPPA.strip().splitlines():
        nome, resto = riga.split("=", 1)
        resto, _, nota = resto.partition("#")
        for pezzo in resto.split(";"):
            z = pezzo.split(",") + ["", ""]
            righe.append((nome, z[0], z[1] or "2015-01", z[2] or "2024-12", nota))
    L = pd.DataFrame(righe, columns=["nome", "simbolo", "dal", "al", "nota"])
    c = set(candidati())
    ignoti = sorted(set(L.nome) - set(pd.read_csv(DATI / "reclami_mese.csv.gz").societa))
    print("nomi scritti male (non nei dati):", ignoti)
    assert not ignoti
    resto = sorted(c - set(L.nome))
    L = pd.concat([L, pd.DataFrame(dict(nome=resto, simbolo="", dal="", al="", nota="non quotato negli Stati Uniti o non riconosciuto"))])
    L.to_csv(QUI / "legame_reclami.csv", index=False)
    print("candidati", len(c), "| nomi legati", L[L.simbolo != ""].nome.nunique(), "| di cui sotto i 30", len(set(L[L.simbolo != ""].nome) - c), "| simboli", L[L.simbolo != ""].simbolo.nunique())


if __name__ == "__main__":
    main()
