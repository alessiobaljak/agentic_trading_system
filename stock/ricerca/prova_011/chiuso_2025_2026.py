"""Prova 11, periodo chiuso 2025-2026 (17 dicembre 2026): solo serie_variante_2 = variante 2 («da 126 a 21 giorni»), Yahoo 1999-2026,
codice di prova.py senza modifiche (pannello, strategia). Uso: python3 -m stock.ricerca.prova_011.chiuso_2025_2026"""
from stock.ricerca import chiuso_gruppo1 as cg

cg.apri(11)
cg.attiva()          # prima dell'import: prova.py prende giornalieri_yahoo per nome
from stock.ricerca.prova_011 import prova as p11  # noqa: E402


def main():
    px = p11.giornalieri_yahoo(p11.FONDI)
    spy_idx = px["SPY"].index
    ap, ch = p11.pannello(px, spy_idx)
    net, lordo, costi, nb, ns = p11.strategia(ap, ch, 2)
    print("ultimo giorno", net.index[-1].date(), "blocchi", nb, "scambi", ns)
    r = cg.scrivi(p11.QUI, "11", "serie_variante_2 · rendimento_netto (da 126 a 21 giorni)", net, "E",
                  note=f"Blocchi mensili nella simulazione intera (1999-2026): {nb}; scambi: {ns}.")
    print(r)


if __name__ == "__main__":
    main()
