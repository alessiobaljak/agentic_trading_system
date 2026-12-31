# Prova 263: letture scelte, chiuse prima di ogni rendimento

Scritto il 30 dicembre 2026 alle 23:38 UTC. Nessun rendimento di questa prova calcolato o guardato.

## Primo controllo
I 212 nomi dei segnali della prova 46 (letta solo la colonna `signalname` dei suoi tre file di dati e il codice che li carica) non
contengono la «salita continua contro i balzi»: ci sono Mom12m, IntMom, Mom6m, MomVol, ResidualMomentum e altri momenti, nessuno
misura il modo in cui si è saliti. La prova va avanti.

## Le regole citano risultati?
No. I due numeri citati (5,94% e -2,07%) vengono dallo studio esterno. Il 2025-2026 compare solo come criterio futuro.

## Salvataggio in git delle regole
Non controllato: l'incarico vieta di leggere la storia di git.

## Letture
1. Primo portafoglio: segnale alla chiusura di dicembre 2016, ingresso alla prima seduta di gennaio 2017. I dati partono il
   4 gennaio 2016: la finestra di quel mese comincia dalla prima chiusura disponibile (circa 231 rendimenti).
2. Finestra: rendimenti giornalieri dopo l'ultima chiusura del mese t-12 fino all'ultima chiusura del mese t-1. «Almeno 200 sedute» =
   almeno 200 rendimenti giornalieri presenti nella finestra. I giorni a zero contano nel denominatore della quota.
3. Universo: prima i requisiti (ordinaria, non fondo, prezzo grezzo alla chiusura di t almeno 5 $, 200 sedute, scambiata nell'ultima
   seduta del mese), poi le 500 con la mediana più alta. Mediana dei dollari sulle ultime 60 sedute; un giorno senza barra vale zero.
4. «Ordinarie»: fuori fondi, warrant, unità, diritti, privilegiate e certificati di deposito di società estere (ADR).
5. «Una società una volta sola»: vale sia per il nome vecchio e nuovo sia per due classi di azioni (GOOG e GOOGL): resta la più scambiata.
6. Quinto alto per PRET = le prime 100 delle 500; poi le 50 con ID più basso, a parità di ID il PRET più alto. Perdenti di V3: le ultime
   100 per PRET, le 50 con ID più basso (formula com'è scritta: fra le perdenti il segno è negativo), a parità il PRET più basso.
7. I tre scorpori (IAC 1/7/2020, TNL 1/6/2018, UA 8/4/2016, per UA anche UAA se ha quel giorno): rendimento di quel giorno mancante nel
   segnale; nel conto il titolo quel giorno vale fermo.
8. Titolo che smette di scambiare (comprato, ritirato): resta fermo all'ultima chiusura come contante senza interesse ed è venduto
   (con le spese) al ribilancio dopo. Titolo senza barra all'apertura del ribilancio: non si compra (resta contante).
9. Parti uguali: a ogni ribilancio si riportano alle quote bersaglio tutte le posizioni (anche SPY), scambiando solo la differenza.
10. Lettura, punto 1: rendimento composto annuo sopra quello dello SPY negli stessi giorni, e discesa massima sulle chiusure non peggiore.
11. Lettura, punto 2b: la serie «strategia meno SPY» non riceve `contanti=` (si annullano già nella differenza).
12. Punto 3: «passa» = le due condizioni del punto 1; al massimo 10 giri su 200. Seme 263. Con le spese uguali a quelle di V1.
13. Anni in perdita composti: guadagno composto del conto nell'anno meno guadagno composto dei contanti nello stesso anno.
14. Anno di 252 sedute per l'esame (com'è `esame.py`).
15. Nessuna adesione a operazioni volontarie (la strategia non aderisce: 100 $ mai dovuti). Nessun ordine in asta (0,0043 $ mai dovuti:
    si usa il prezzo d'apertura della barra con lo scarto).
16. «Le difficili si scartano»: sul passato non si sa quali erano difficili; si paga il 3% su tutte.

## Aggiunta del 31 dicembre 2026, 00:07 UTC, ancora prima di ogni rendimento: letture 4 e 5 applicate solo in parte
Un comando che scriveva un elenco a mano di esclusioni (e l'unione di altre classi di azioni) è stato bloccato dal controllo delle aree,
per un percorso scritto corto. Come da incarico non è stato rifatto in altro modo. Quindi:
* lettura 4: fondi, warrant, unità, privilegiate e certificati si riconoscono **solo dal nome** di Alpaca (`dati.py`, `FONDI` e `ALTRI`).
  Restano dentro i certificati esteri che nel nome non si dichiarano (per esempio TSM, NVO, BP) e alcuni titoli senza nome (AMJ, ETP).
  Conteggio su un elenco di 38 sigle: 1.111 titoli-mese su 48.000 nell'universo (2,3%), 117 su 4.800 nel paniere, 153 nelle perdenti;
* lettura 5: nome vecchio e nuovo uniti (stesse barre), classi unite solo se il legame con la SEC o il nome coincidono. Restano
  83 coppie-mese con due classi nell'universo, 2 nel paniere, 0 nelle perdenti.

## Dove sta ogni costo di `stock/README.md` (file `prova.py`)
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna riga di commissione |
| Tassa SEC 20,60 $ per milione venduto (tutti gli anni) | `spese()` |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ | `spese()` |
| Registro degli scambi 0,000003 $ per azione comprata o venduta | `spese()` |
| Scarto 0,02% SPY e prime 100, 0,05% altre | `spese()` |
| Fuori seduta 0,10%, aste 0 | non usati |
| Prestito dei corti 3% (accanto zero, informazione), su 360 giorni di calendario | `simula()` |
| Dividendi (incassati dai lunghi, pagati dai corti) | barre corrette «all»; SPY `Adj Close` di Yahoo |
| Adesione volontaria 100 $ | mai dovuta (lettura 15) |
| Debito 6,75% su 360, lunghi oltre il 100%, corti non compensano (accanto compensato, informazione) | `simula()` |
| Margine (lunghi 25%, fondi 30%, corti 30% o 5 $ a quota; sotto 5 $ 100% o 2,50 $), conto mai sotto zero, chiusura forzata | `simula()` |
| Quote intere allo scoperto, base 10.000 $ | `simula()` |
| Contanti oltre gli interessi | `contanti.py` nell'esame |
