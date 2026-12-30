"""Fondi quotati e fondi chiusi da togliere dalla classifica per dollari: elenco scritto a mano sui nomi (molti non hanno nome nell'elenco di Alpaca) più le parole nel nome."""
import re
from stock.ricerca.dati_comuni import elenco_titoli

A_MANO = set("""AGG ARKK BIL DIA EEM EFA EMB EWJ EWZ FXI GDX GDXJ GLD HYG IAU IBB IEF IEFA IEMG ITOT IVV IWD IWF IWM IYR JNK JPST KRE KWEB LQD MBB MDY MINT QQQ RSP SCHD SDS SGOV SH SHV SHY SLV
SMH SOXL SOXS SPLV SPXL SPXS SPXU SPY SPYG SPYV SQQQ SSO SVXY TBT TLT TNA TQQQ TVIX TZA UCO UNG UPRO USCA USCL USMV USO UVXY VCIT VCSH VEA VGK VIXY VNQ VOO VTI VTV VUG VWO VXUS VXX XBI XLB XLC XLE XLF XLI
XLK XLP XLRE XLU XLV XLY XOP XRT""".split())
PAROLE = r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco QQQ|Vanguard|VanEck"
_nomi = None


def e_fondo(s):
    global _nomi
    if _nomi is None: _nomi = elenco_titoli().set_index("simbolo").nome.astype(str).to_dict()
    return s in A_MANO or bool(re.search(PAROLE, _nomi.get(s, ""), re.I))
