# Prova 319: letture scelte prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 23:40 UTC (ora della macchina), prima di ogni scarico e di ogni conto.

## Letture
1. Evento: per ogni società (numero SEC) il primo giorno di deposito, dal 2012, in cui la ricerca della SEC trova un documento con una delle tre frasi insieme a «Securities and Exchange Commission» (moduli 8-K, 10-Q, 10-K e loro correzioni, allegati compresi). Se quel primo documento non passa il filtro del paragrafo, la società non ha evento (lettura letterale di «nessun documento precedente con una delle tre frasi»). Se quel giorno ci sono più documenti, ne basta uno valido. Eventi dal 2016.
2. «La società stessa»: «the Company», «we», «us», e anche il nome breve della società (come in «Acme received a subpoena»). Il filtro chiede il destinatario nella frase con le parole cercate. «Chiusa»: il paragrafo dice «no further action», «closed / terminated ... investigation / inquiry», «investigation ... closed / terminated», «not intend to recommend».
3. Ora: `acceptanceDateTime` in ora di New York. Prima delle 9:30 di una seduta vale quella seduta, altrimenti la seduta dopo (anche se è una mezza giornata).
4. Borsa (NYSE, Nasdaq, NYSE American): le barre di Alpaca contengono solo titoli quotati in borsa, anche quelli usciti; l'elenco di oggi non ha le società uscite e non si usa per escludere. Fondi esclusi dal nome, società veicolo dal codice di settore 6770.
5. Scambi: mediana dei dollari delle 20 sedute fino alla vigilia dell'entrata, almeno 2 milioni; prezzo non corretto della vigilia almeno 5 $.
6. Regola SEC 201 attiva alla chiusura del giorno: il minimo di quel giorno o di quello prima è almeno 10% sotto la chiusura precedente. Si prova la chiusura del giorno d'ingresso e le tre dopo, poi si salta.
7. Entrata e uscita al prezzo d'asta di chiusura; se l'asta manca, la chiusura giornaliera (si conta quante volte).
8. Spese: si tengono tutte e due le voci scritte nelle regole, 0,05% per lato (0,02% IWM) e 0,0043 $ per azione, anche se il README dice scarto zero alle aste (più prudente).
9. Gamba venduta e copertura: ogni primo giorno di borsa del mese ogni corto è riportato al 4% del conto in quote intere (lo impone il README; le regole non lo dicono), salvo regola 201 attiva quando si dovrebbe vendere. La copertura IWM è riportata al valore venduto nell'ultima seduta di ogni settimana, il primo del mese e a ogni ingresso o uscita (per la sua parte). IWM a quote intere.
10. Ordine degli ingressi nello stesso giorno: prima i più scambiati. Una società già in portafoglio non si raddoppia (con un solo evento per società non capita).
11. Uscita dal listino: la serie finisce, si ricompra all'ultima chiusura.
12. Rimescolato: 200 giri, stesse date d'evento, un titolo a caso dell'universo della stessa fascia di scambi (2-5, 5-20, 20-100, oltre 100 milioni), diverso dalla società dell'evento, stesso calendario e stesse regole.
13. V3: l'evento è in V3 se nel primo giorno il documento valido è un 10-Q o 10-K e nessun 8-K di quel giorno è valido.
14. Contanti: interessi sul conto meno il valore comprato, quando positivo (il ricavato dei corti non rende di più); debito 6,75% sui comprati oltre il conto, senza compensare con il ricavato; prestito 3% sul valore venduto, giorni di calendario su 360.

## Dove sta ciascun costo di `stock/README.md`
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | niente |
| Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ (tetto 8,30 $) sulle vendite; registro 0,000003 $ per azione | `conto.py`, `spese()` |
| Scarto 0,05% per lato (IWM 0,02%) e 0,0043 $ per azione alle aste | `conto.py`, `spese()` |
| Prestito 3% (accanto 0 e 15%) | `conto.py`, `simula()` |
| Dividendi | prezzi corretti «all»: il corto li paga, IWM li incassa |
| Adesione a operazione volontaria 100 $ | non si applica: corti e IWM non aderiscono |
| Debito 6,75% su 360, ricavato non compensa (accanto: compensato) | `conto.py`, `simula()` |
| Margine dei corti, lunghi 30% sul fondo, chiusura forzata | `conto.py`, `simula()` |
| Tetto 200% quando si apre | `conto.py`, `simula()` |
| Interessi sui contanti | `contanti.py` in `conto.py` |

## Aggiunte, scritte prima di scaricare i prezzi degli eventi e prima di ogni rendimento (1 gennaio 2027, fra le 00:00 e le 00:45 UTC)
15. Filtro: se la frase con le parole cercate nomina un altro ufficio (Dipartimento di Giustizia, procuratore, altra commissione) e non la SEC, non vale.
16. Filtro allargato dopo il primo giro: la sigla o il simbolo della società valgono come «la società»; «the company» anche minuscolo; «the SEC issued a subpoena seeking ...» senza destinatario vale se il paragrafo parla della società.
17. Regola 201 nel rimescolato: agli ingressi si usano i minimi scaricati; nei ribilanci del mese, dove mancano, la chiusura.
18. Controllo a mano (45 veri su 50): i falsi restano fra gli eventi, nessuna correzione a mano.
