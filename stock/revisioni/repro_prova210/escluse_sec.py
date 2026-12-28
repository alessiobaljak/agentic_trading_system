"""Revisione della prova 210: le nove offerte 2006-2015 escluse per mancanza di prezzi: moduli SC TO-I e modifiche dalla SEC."""
import scarica_sec as S
O = {"WYD07": (106535, "2007-01-25", "2007-03-30"), "LTR08": (60086, "2008-04-30", "2008-07-10"), "KFT08": (1103982, "2008-06-20", "2008-08-30"), "BMY09": (14272, "2009-11-10", "2010-01-20"), "PPG13": (79879, "2012-12-20", "2013-02-28"),
     "CBSO14": (813828, "2014-06-05", "2014-07-30"), "DOW15": (29915, "2015-08-25", "2015-10-30")}
if __name__ == "__main__":
    for n, (cik, da, a) in O.items():
        r = S.elenco(cik, "SC+TO-I", da, a); print(n, [x[0] for x in r], S.scarica(n, r), flush=True)
