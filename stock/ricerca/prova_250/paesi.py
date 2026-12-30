"""Prova 250: la tabella membro geografico -> fondo, scritta guardando solo i nomi dei membri (prima di ogni rendimento).
Uso: python3 -m stock.ricerca.prova_250.paesi -> paesi.csv (membro, fondo, classe, righe). classe: usa, paese, zona, esterno (ACWX)."""
import glob, re
from pathlib import Path
import pandas as pd

QUI = Path(__file__).parent
D = QUI.parent / "dati" / "p250"

CODICI = {"JP": "EWJ", "DE": "EWG", "GB": "EWU", "UK": "EWU", "CA": "EWC", "AU": "EWA", "BR": "EWZ", "MX": "EWW", "CN": "MCHI", "IN": "INDA",
          "KR": "EWY", "TW": "EWT", "FR": "EWQ", "IT": "EWI", "ES": "EWP", "CH": "EWL", "HK": "EWH", "SG": "EWS", "ZA": "EZA"}
PAESI = {"japan": "EWJ", "germany": "EWG", "unitedkingdom": "EWU", "greatbritain": "EWU", "england": "EWU", "uk": "EWU", "canada": "EWC",
         "australia": "EWA", "brazil": "EWZ", "mexico": "EWW", "china": "MCHI", "prc": "MCHI", "india": "INDA", "korea": "EWY", "taiwan": "EWT",
         "france": "EWQ", "italy": "EWI", "spain": "EWP", "switzerland": "EWL", "hongkong": "EWH", "singapore": "EWS", "southafrica": "EZA"}
STATI_CODICI = set("AL AK AZ AR CA CO CT DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR DE".split())
SOLO_STATI = set("AK CT DC FL HI IA KS MI MN MO NV NH NJ NM NY NC ND OH OK OR RI TN TX UT VT WA WV WI WY".split())    # non sono codici di paesi di uso comune nei bilanci
STATI = """alabama alaska arizona arkansas california colorado connecticut delaware florida hawaii idaho illinois indiana iowa kansas kentucky louisiana maine
maryland massachusetts michigan minnesota mississippi missouri montana nebraska nevada newhampshire newjersey newmexico newyork northcarolina northdakota ohio
oklahoma oregon pennsylvania rhodeisland southcarolina southdakota tennessee texas utah vermont virginia washington westvirginia wisconsin wyoming""".split()
ALTRO = r"^(all)?other|^restof|^others|restoftheworld|restofworld|allothers"
NON_LUOGO = r"^(total|totalgeography|totalgeographicalarea|reportablegeographicalcomponents|total geography)$|eliminations?(within\w*)?$|^intersegmentelimination|^intraregionelimination|^consolidationelimination"
LUOGHI_USA = r"california|texas|illinois|florida|washington|newyork|newjersey|massachusetts|oregon|arizona|georgia(?!n)|colorado|virginia|tennessee|chicago|boston|seattle|sandiego|sanfrancisco|sanjose|sanantonio|losangeles|houston|dallas|austin|atlanta|denver|phoenix|orlando|miami|tampa|nashville|philadelphia|minneapolis|jacksonville|portland|neworleans|metroarea|kentucky|carolina|dakota|alabama|ohio|michigan|pennsylvania|nevada|utah|wyoming|montana|louisiana|oklahoma|missouri|minnesota|wisconsin|alaska|lower48|county|basin|bakken|eagleford|haynesville|marcellus|midcon|rockies|^mountain$|^atlantic$|mauioahu|homebuilding|otherstates|gulfofmexico|plpusa"


def classe(n: str):
    """(classe, fondo) dal solo nome."""
    if n in ("Cn", "Mx"):
        n = n.upper()
    if re.search(r"BeforeIntersegmentEliminations?$|^IntersegmentEliminationsBefore", n):
        n = re.sub(r"BeforeIntersegmentEliminations?$|^IntersegmentEliminationsBefore", "", n)
    if re.search(NON_LUOGO, n.lower()):
        return "ignora", ""
    if n == "PR":
        return "usa", ""
    if n == "APJ":
        return "zona", "VPL"
    if n in CODICI:
        return "paese", CODICI[n]
    if n in ("US", "USA"):
        return "usa", ""
    if re.fullmatch(r"[A-Z]{2}", n):
        return ("usa", "") if n in SOLO_STATI else ("esterno", "ACWX")
    x = n.lower()
    x = re.sub(r"(segment|member|geographic(al)?|country|countries(?=$)|region|revenue|sales|operations|customers)", "", x) or n.lower()
    if re.search(r"(non|outside(of)?(the)?)northamerica|otherthanunitedstates|locationthanunitedstates|ustointernational|exportsfromus|otheramericas(?!\w*unitedstates)|restofnorthandsouth", x):
        return "esterno", "ACWX"
    if re.search(r"northandsouthamerica|northamericaandsouthamerica", x) and "exclud" not in x:
        return "usa", ""
    if re.search(r"(excluding|otherthan|except)(the)?u\.s", x):
        return "esterno", "ACWX"
    if re.search(r"southandcentralamerica", x):
        return "zona", "ILF"
    if re.search(r"^chinaincluding", x):
        return "paese", "MCHI"
    if x in ("eimea",):
        return "zona", "VGK"
    if x in ("fareast", "oceania"):
        return "zona", "VPL"
    if re.search(r"^swiss", x):
        return "paese", "EWL"
    if re.search(r"^chinese", x):
        return "paese", "MCHI"
    if re.search(r"otherthan|minus|outsidecanada|noncanada|exportsales|americasexus|canada_?latin|latin_america", x):
        return "esterno", "ACWX"
    if re.search(r"north(america)?andlatinamerica", x):
        return "usa", ""
    escl = re.search(r"(exclud\w*|except|otherthan|outside(of)?(the)?|non)(the)?(unitedstates|us(?![a-z])|usa|america$|domestic)", x) or re.search(r"nonu\.?s", x)
    if escl:
        resto = x[:escl.start()]
        if re.search(r"europe", resto): return "zona", "VGK"
        if re.search(r"asia|apac", resto): return "zona", "VPL"
        return "esterno", "ACWX"
    x = re.sub(r"(exclud\w*|except)\w*$", "", x) or x                                        # «Europa senza il Regno Unito» resta Europa
    usa = re.search(r"unitedstates?|u\.s\.|domestic|puertorico|and(the)?us$|^us(and|$|[^a-z])|usand|^usa", x) or re.search(r"(^|[a-z])US($|[A-Z])", n) or n.startswith("US")
    if usa or x in STATI or re.search(LUOGHI_USA, x) or re.search(r"(mid(west|atlantic)|northeast|southeast|northwest|southwest|newengland|^west$|^east$|^south$|^north$|^central$|gulfcoast)(us)?$", x):
        return "usa", ""
    if re.search(r"^greaterchina|^china(and)?(hongkong|taiwan)|^(hongkong|taiwan)andchina|mainlandchina", x):
        return ("zona" if "greater" in x else "paese"), "MCHI"
    if re.search(r"northamerica|americas|^america$", x) and not re.search(r"latin|south|central", x):
        if re.search(ALTRO, x): return "esterno", "ACWX"
        return "usa", ""
    zone = []
    if re.search(r"europe|emea|^eu(?![a-z])|euro(zone|pean)", x): zone.append("VGK")
    if re.search(r"asia|apac|pacific", x): zone.append("VPL")
    if re.search(r"latinamerica|southamerica|latam", x): zone.append("ILF")
    if re.search(r"emergingmarkets|emergingeconom", x): zone.append("EEM")
    if re.search(r"australia(and)?newzealand", x):
        return "esterno", "ACWX"
    paesi = {f for p, f in PAESI.items() if (p in x if p != "uk" else x == "uk")}
    if "mexicocentralamerica" in x: return "esterno", "ACWX"
    if "indonesia" in x or "indian ocean" in x: paesi.discard("INDA")
    z = set(zone)
    if len(z) == 1:
        f = z.pop()
        altri = {"VGK": {"EWG", "EWU", "EWQ", "EWI", "EWP", "EWL"}, "VPL": {"EWJ", "MCHI", "EWA", "EWY", "EWT", "EWH", "EWS", "INDA"}, "ILF": {"EWZ", "EWW"}, "EEM": set()}[f]
        if f != "VGK" and re.search(r"africa|middleeast|restofworld|australiaandnewzealand", x):
            return "esterno", "ACWX"
        if paesi <= altri and not re.search(r"(europe|asia|pacific)and(latinamerica|canada|africaandlatin)|canadaand|andcanada", x):
            return "zona", f
        return "esterno", "ACWX"
    if len(z) > 1:
        return "esterno", "ACWX"
    if re.search(ALTRO, x) or re.search(r"international|foreign|overseas", x):
        return "esterno", "ACWX"
    if len(paesi) == 1 and "and" not in re.sub(r"england|netherlands|poland|finland|iceland|switzerland|thailand|newzealand|ireland|mainland", "", x):
        return "paese", paesi.pop()
    return "esterno", "ACWX"


if __name__ == "__main__":
    n = pd.concat([pd.read_parquet(f, columns=["membro"]) for f in sorted(glob.glob(str(D / "num_*.parquet")))])
    v = n.membro[n.membro != ""].value_counts()
    t = pd.DataFrame([(m, *classe(m), int(k)) for m, k in v.items()], columns=["membro", "classe", "fondo", "righe"])
    t.to_csv(QUI / "paesi.csv", index=False)
    print(t.groupby(["classe", "fondo"]).righe.sum().to_string())
