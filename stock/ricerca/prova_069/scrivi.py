"""Prova 69: scrive RISULTATI.md dai numeri di risultati/varianti.json (nessun calcolo nuovo).
    python3 -m stock.ricerca.prova_069.scrivi"""
from __future__ import annotations

import json
from pathlib import Path

QUI = Path(__file__).parent
RIS = QUI / "risultati"


def pc(x, d=1):
    return "n.d." if x is None or x != x else f"{x * 100:.{d}f}%".replace(".", ",")


def n2(x):
    return "n.d." if x is None or x != x else f"{x:.2f}".replace(".", ",")


NOMI = {"V1": "1 regola del post (delta -0,30, due titoli)", "V2": "2 con le LEAP", "V3": "3 solo SOXL", "V4": "4 solo TQQQ", "V5": "5 K al 10% sotto l'apertura",
        "V6": "6 controllo senza filtri, un titolo al mese"}


def main():
    r = {x["variante"]: x for x in json.loads((RIS / "varianti.json").read_text(encoding="utf-8"))}
    P = [f"V{i}" for i in range(1, 7)]
    L = []
    a = L.append
    a("# Prova 69: put vendute su TQQQ e SOXL nei giorni rossi (simulazione con Black-Scholes), risultati")
    a("")
    a("**Cosa può sbagliare (da REGOLE.md, ripetuto):** il prezzo di ogni opzione è calcolato con Black-Scholes con una volatilità e uno scarto denaro-lettera **stimati**, non misurati: "
      "(a) l'inclinazione e la struttura per scadenze vere sono solo due numeri fissi (1,05 e 0,80); (b) per SOXL il premio per il rischio di volatilità è un numero scelto da noi (10%): "
      "il risultato di SOXL, e quindi quasi tutto il risultato (214 put su 239 nella variante 1), dipende da quella scelta; (c) gli scarti sono stimati e nei crolli si allargano molto; "
      "(d) aste, sospensioni e assegnazione anticipata ignorate; (e) nessun passo degli strike; (f) chiusura del fondo alle 16:00 contro quella del VXN alle 16:15. "
      "**Un risultato positivo non è una prova**: qualunque «passa» va rifatto con prezzi veri di opzioni prima del paper (e si dice al proprietario il costo del dato).")
    a("")
    a("## Riepilogo")
    v1 = r["V1"]
    a(f"**Nessuna delle 6 varianti passa l'esame (non promettente).** La migliore per Sharpe oltre i contanti è la variante 1 (regola del post com'è): Sharpe {n2(v1['sharpe'])}, "
      f"{pc(v1['annuo_composto_conto'])} l'anno sul conto ({pc(v1['annuo_composto_oltre'])} oltre i contanti), discesa massima {pc(v1['discesa_max'])}, t robusto {n2(v1['t_robusto'])} "
      f"({n2(v1['t_senza_tetto'])} senza il tetto ai giorni veri: sotto 3 in tutti e due i modi), probabilità con sconto N=7 {n2(v1['prob_sconto7'])} (passa), "
      f"ma **2022 negativo ({pc(v1['anno2022']['rendimento'])})**, e non batte né il titolo tenuto (probabilità {n2(v1['prob_battere_titolo'])}) né lo SPY ({n2(v1['prob_battere_spy'])}), entrambe sotto 0,80.")
    a(f"**Prima riga obbligatoria: la strategia perde sia nel marzo 2020 ({pc(v1['marzo2020']['rendimento'])} dal 20 febbraio al 31 marzo, discesa {pc(v1['marzo2020']['discesa_max'])}) sia nel 2022 ({pc(v1['anno2022']['rendimento'])}), "
      f"anche se meno del titolo tenuto ({pc(v1['marzo2020']['titolo_tenuto'])} e {pc(v1['anno2022']['titolo_tenuto'])}).** Vendere assicurazione: {v1['serie_vittorie']['serie_vinte_piu_lunga_prima']} operazioni vinte di fila "
      f"prima della peggiore perdita ({v1['serie_vittorie']['peggiore_perdita_dollari']:.0f} dollari, SOXL, assegnata il {v1['serie_vittorie']['peggiore_data']}).")
    a("La simulazione usa prezzi teorici: nessun «passa» sarebbe una prova, e qui non passa nessuna. Sensibilità: scarti raddoppiati e l'altra volatilità peggiorano tutte le varianti (Sharpe della variante 1: 0,75 e 0,70).")
    a("")
    a("## La prova come è scritta (citata) e scala di tempo")
    a("Regole: `stock/ricerca/prova_069/REGOLE.md` (commit 8549be0 dato dalla sessione principale). «Post Instagram: entrare solo nei giorni rossi; volatilità implicita sopra il 50%; solo SOXL e TQQQ; vendere put a 30 giorni; obiettivo 5% a operazione; chiudere al 50% del premio guadagnato; reinvestire tutto; mai sopra gli utili; 30% sempre in contanti; mai oltre il 30% del conto per posizione; circa tre volte al mese; LEAP solo quando l'RSI settimanale tocca 30; unire put coperte dai contanti e LEAP». "
      "Simulazione con Black-Scholes, 6 varianti, 2016-2024 (Alpaca parte dal 4 gennaio 2016), conto di partenza 100.000 dollari, esame oltre i contanti con sconto N=7 e i due confronti (titolo tenuto, SPY).")
    a("**Scala di tempo**: giorni di borsa; segnale alla chiusura, ordine all'apertura del giorno dopo; put a 30 giorni, LEAP a 365; RSI a 14 settimane; conto giornaliero, Sharpe su 252 giorni. Nessun seme (nessuna casualità).")
    a("")
    a("## Implementazione (file, commit)")
    a("`stock/ricerca/prova_069/`: `scarica.py` (dati), `prova.py` (Black-Scholes, simulazione, varianti, controlli, esame), `scrivi.py` (questo file), `VERIFICA.md` (ambiguità chiuse prima di ogni rendimento), "
      "`test_prova069_simulazione.py` (14 test), `risultati/` (`varianti.csv`, `varianti.json`, `operazioni.csv`, `rendimenti_giornalieri_conto.csv`, `esposizione_giornaliera.csv`). "
      "Esame: `prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; sconto: `prova_018/conto.py`. **Non committato** (come richiesto): il commit nel registro delle varianti è quello di partenza con la nota «codice non ancora committato».")
    a("")
    a("## Varianti provate")
    a("Totale **6 varianti previste** + **12 controlli** (scarti raddoppiati, altra volatilità, per ciascuna delle 6; sigla K, fuori dal conto di N) = 18 righe in `risultati/varianti.csv`, tutte registrate, nessuna fallita. Una sola esecuzione registrata (prima una esecuzione di controllo senza registrazione, stessi numeri).")
    for k in P:
        a(f"* {NOMI[k]}")
    a("")
    a("## Risultati (conto in dollari fittizi; oltre i contanti = guadagno meno gli interessi DTB3)")
    a("")
    a("| variante | operazioni (put / LEAP) | assegnate | Sharpe oltre i contanti | rend. annuo conto | rend. annuo oltre contanti | discesa max | t robusto | prob. N=7 (N=6 / N=71) | prob. batte titolo | prob. batte SPY | anni non positivi | esito |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k in P:
        x = r[k]
        a(f"| {NOMI[k]} | {x['operazioni']} ({x['put']} / {x['leap']}) | {x['assegnate']} ({pc(x['quota_assegnate'], 0)}) | {n2(x['sharpe'])} | {pc(x['annuo_composto_conto'])} | {pc(x['annuo_composto_oltre'])} | "
          f"{pc(x['discesa_max'])} | {n2(x['t_robusto'])} | {n2(x['prob_sconto7'])} ({n2(x['prob_altri_N']['N=6'])} / {n2(x['prob_altri_N']['N=71'])}) | {n2(x['prob_battere_titolo'])} | {n2(x['prob_battere_spy'])} | "
          f"{','.join(map(str, x['anni_non_positivi'])) or '-'} | {'passa' if x['passa'] else 'non promettente'} |")
    a("")
    a("Confronti (oltre i contanti, 2016-2024): SPY tenuto Sharpe " + n2(v1["sharpe_spy"]) + f", {pc(v1['annuo_composto_spy'])} l'anno. Titolo tenuto (50 e 50 ribilanciato a fine mese per 1, 2, 5, 6; SOXL per 3; TQQQ per 4): "
      + "; ".join(f"V{i} Sharpe {n2(r['V'+str(i)]['sharpe_titolo'])}, {pc(r['V'+str(i)]['annuo_composto_titolo'])} l'anno, discesa {pc(r['V'+str(i)]['discesa_titolo'], 0)}" for i in (1, 3, 4)) + ".")
    a("")
    a("### Rendimento per anno solare oltre i contanti (composto)")
    a("")
    a("| variante | " + " | ".join(str(y) for y in range(2016, 2025)) + " |")
    a("|---|" + "---|" * 9)
    for k in P:
        a(f"| {k} | " + " | ".join(pc(r[k]["per_anno_composto"].get(str(y)), 1) for y in range(2016, 2025)) + " |")
    a("")
    a("### Marzo 2020 (dal 20 febbraio al 31 marzo) e 2022, a parte (obbligatorio)")
    a("")
    a("| variante | marzo 2020: conto | discesa | put assegnate e perdita (su conto) | titolo tenuto | 2022: conto | discesa | put assegnate e perdita (su conto a inizio anno) | titolo tenuto |")
    a("|---|---|---|---|---|---|---|---|---|")
    for k in P:
        m, y = r[k]["marzo2020"], r[k]["anno2022"]
        a(f"| {k} | {pc(m['rendimento'])} | {pc(m['discesa_max'])} | {m['assegnate']} ({m['perdita_assegnate_dollari']:,.0f} $; {pc(m['perdita_assegnate_su_conto'])}) | {pc(m['titolo_tenuto'])} (discesa {pc(m['titolo_discesa'], 0)}) | "
          f"{pc(y['rendimento'])} | {pc(y['discesa_max'])} | {y['assegnate']} ({y['perdita_assegnate_dollari']:,.0f} $; {pc(y['perdita_assegnate_su_conto'])}) | {pc(y['titolo_tenuto'])} (discesa {pc(y['titolo_discesa'], 0)}) |")
    a("")
    a("Rendimento per mese del 2022 (gennaio-dicembre): " + "; ".join(f"{k}: " + " ".join(pc(v, 1) for v in r[k]["anno2022"]["per_mese"].values()) for k in P) + ".")
    a("")
    a("### Accanto, senza giudicare")
    a("")
    a("| variante | rend. medio per put (su garanzia) | quota del tempo con posizione | giorni sotto l'acqua | correlazione con lo SPY | Sharpe totale (con contanti) | stesso titolo, stessa esposizione media: esposizione, annuo oltre, discesa | serie di operazioni vinte prima della peggiore perdita |")
    a("|---|---|---|---|---|---|---|---|")
    for k in P:
        x = r[k]; t = x["titolo_stessa_esposizione"]; s = x["serie_vittorie"]
        a(f"| {k} | {pc(x['rend_medio_per_put_su_garanzia'], 2)} | {pc(x['quota_tempo_con_posizione'], 0)} | {x['giorni_sott_acqua']} su {x['giorni']} | {n2(x['correlazione_spy'])} | {n2(x['sharpe_totale'])} | "
          f"{pc(t['esposizione_media'], 0)}, {pc(t['annuo_somma_oltre'])}, {pc(t['discesa'], 0)} | {s['serie_vinte_piu_lunga_prima']} (subito prima: {s['vinte_subito_prima']}); peggiore {s['peggiore_perdita_dollari']:,.0f} $ il {s['peggiore_data']} ({s['peggiore_titolo']}) |")
    a("")
    a("Put aperte per anno e per titolo (variante 1): " + "; ".join(f"{y}: " + ", ".join(f"{t} {n}" for t, n in sorted(v.items())) for y, v in r["V1"]["operazioni_per_anno_titolo"].items()) + ".")
    a("")
    a("### Controlli (sigla K: s = tutti gli scarti raddoppiati; v = l'altra stima della volatilità; non giudicano)")
    a("")
    a("| variante | Sharpe con scarti x2 | annuo | marzo 2020 | 2022 | Sharpe con l'altra volatilità | annuo | marzo 2020 | 2022 |")
    a("|---|---|---|---|---|---|---|---|---|")
    for i in range(1, 7):
        s_, v_ = r[f"K{i}s"], r[f"K{i}v"]
        a(f"| V{i} (principale {n2(r['V'+str(i)]['sharpe'])}) | {n2(s_['sharpe'])} | {pc(s_['annuo_composto_conto'])} | {pc(s_['marzo2020']['rendimento'])} | {pc(s_['anno2022']['rendimento'])} | "
          f"{n2(v_['sharpe'])} | {pc(v_['annuo_composto_conto'])} | {pc(v_['marzo2020']['rendimento'])} | {pc(v_['anno2022']['rendimento'])} |")
    a("")
    a("## Variante migliore e sua sensibilità alle varianti vicine")
    a(f"Migliore: **variante 1** (Sharpe {n2(v1['sharpe'])}). Le vicine: con le LEAP {n2(r['V2']['sharpe'])} (le LEAP quasi non entrano: l'RSI settimanale tocca 30 solo 4 volte in nove anni, marzo 2020 per tutti e due i fondi e maggio e giugno 2022 per TQQQ; ne entra una sola, a maggio 2022, che perde 25.145 dollari; le altre trovano i limiti pieni di put), solo SOXL {n2(r['V3']['sharpe'])}, "
      f"strike al 10% sotto l'apertura {n2(r['V5']['sharpe'])}: tutte vicine, tutte con il 2022 negativo. Solo TQQQ ({n2(r['V4']['sharpe'])}) è molto più debole: la volatilità di TQQQ (3 × VXN) è sotto il 50% quasi sempre nel 2017 (nessuna put), 2023 e 2024 e le put sono poche (127 in nove anni). "
      f"Il controllo senza filtri (variante 6, una put al mese) rende meno ({pc(r['V6']['annuo_composto_conto'])} l'anno, Sharpe {n2(r['V6']['sharpe'])}) ma perde molto meno nel 2020 ({pc(r['V6']['marzo2020']['rendimento'])}) e nel 2022 ({pc(r['V6']['anno2022']['rendimento'])}): "
      "non mostra che i filtri del post (giorno rosso, volatilità, 5%) portino un vantaggio sul rischio; portano più dimensione e più rendimento ma anche le perdite di coda (30% del conto per posizione, più posizioni insieme).")
    a("Quasi tutto il risultato dipende da SOXL e dal premio del 10% scelto da noi sulla volatilità realizzata: con la stima alternativa (SOXL = 3 × 1,3 × VXN) lo Sharpe della variante 1 scende a 0,70 e quello della 3 a 0,60.")
    a("")
    a("## Anomalie e possibili errori di motore o dati")
    a("* **Nessun errore trovato nel motore**: controllati i frazionamenti (vedi VERIFICA.md), il delta di tutte le put vendute è -0,300 (differenza sotto 0,001), il conto senza operazioni cresce solo dei contanti (test), nessun dato dopo il 31 dicembre 2024.")
    a("* **Alpaca parte dal 4 gennaio 2016** (non dal 2015 come scritto nelle regole): niente riscaldamento per σ20 di SOXL (primo dato circa 1° febbraio 2016) e per l'RSI settimanale (primo dato aprile 2016); nel 2016 e per le LEAP il segnale è quindi più povero (VERIFICA.md 1).")
    a(f"* **Il t robusto della variante 1 è 2,97 con l'esame di prova_001 e 2,75 con il tetto ai giorni veri** (stessa scelta delle prove 60-68: i giorni efficaci non superano quelli veri): sotto 3 in entrambi i modi, ma vicino.")
    a("* **Anni a rendimento zero**: la variante 4 non ha nessuna put nel 2017 (rendimento oltre i contanti esattamente zero) e conta come anno non positivo; vale per l'esame scritto («ogni anno positivo»).")
    a("* **SOXL domina**: nella variante 1, 214 put su 239 sono su SOXL, perché la sua volatilità (1,10 × σ20) è quasi sempre più alta di 3 × VXN. La variante 1 è quindi quasi la 3.")
    a("* **Il 5% del premio sulla garanzia** non blocca molto: 239 put in nove anni (26 l'anno, quasi il tetto di 36). Il tetto vero è quello dei 3 al mese.")
    a("* Il 90% delle put si chiude al 50% (215 su 239); le 22 assegnate (9%) perdono quasi tutto il guadagno: due assegnazioni del marzo 2020 valgono -33,7% del conto, 11 del 2022 -52,1% del conto di inizio anno (risultato di ciascuna put assegnata, premio compreso).")
    a("* La discesa massima (-44%) e la peggiore perdita singola (-69.881 dollari su una put SOXL del 12 agosto 2024) arrivano con dimensioni che crescono con il conto (reinvestire tutto): un conto piccolo avrebbe lotti da 100 azioni (limite scritto, non simulato).")
    a("")
    a("## Varianti non previste che proporrei (non eseguite)")
    a("1. Rifare la variante 1 con **prezzi veri di opzioni** (Cboe DataShop, HistoricalOptionData.com, FirstRate Data: a pagamento, costo da chiedere al proprietario): è l'unico modo di sapere se il premio per il rischio di volatilità c'è davvero sui fondi a leva.")
    a("2. Dimensione ridotta dopo ogni assegnazione o dopo una discesa del conto oltre una soglia (il rischio di coda è proprio nell'effetto leva del reinvestire tutto).")
    a("3. Un filtro di tendenza (fondo sopra la media a 200 giorni) per non vendere put nei ribassi del 2022: da provare solo come prova nuova con le sue regole.")
    a("")
    a("## Domande aperte")
    a("1. Si vuole spendere per i prezzi veri di opzioni (proposta 1) prima di decidere qualunque cosa su questa idea? La simulazione non può rispondere alla domanda sul premio per il rischio di volatilità.")
    a("2. L'esame chiede ogni anno positivo: per le strategie con quasi nessuna operazione in un anno (variante 4, 2017) l'anno a zero conta come negativo. Conferma la lettura letterale?")
    a("3. Alpaca non ha dati del 2015: va bene lasciare il riscaldamento mancante (VERIFICA.md 1) o si vuole il 2015 da un'altra fonte per le prove future con indicatori a lunga finestra?")
    a("")
    a("## Letture delle regole che ho dovuto scegliere")
    a("Tutte in `VERIFICA.md` (scritta prima di ogni rendimento), punti 1-19. Le principali: dimensione sul valore del conto alla chiusura del segnale; garanzia e premio per azione aggiustata con F = raw/split; il 5% si controlla all'ordine con il prezzo di apertura; "
      "la chiusura al 50% usa il prezzo teorico contro il premio incassato dopo lo scarto; valutazione di fine giorno al prezzo di chiusura (put) o di vendita (LEAP) con mezzo scarto; assegnazione senza assegnazione anticipata; confronto del titolo tenuto senza costi; "
      "esposizione media = garanzie sul valore del conto; N=7 con V dalle 6 varianti (come le prove 60-68); un anno senza operazioni a rendimento oltre i contanti zero conta come non positivo.")
    (QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("scritto", QUI / "RISULTATI.md")


if __name__ == "__main__":
    main()
