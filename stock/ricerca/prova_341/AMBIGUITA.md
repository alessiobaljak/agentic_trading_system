# Prova 341: ambiguità chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 11:06 (ora universale). Nessun rendimento calcolato prima. Le regole non citano risultati di altre prove né del 2025-2026
(i doppioni sono solo per nome; il conteggio di prova è di depositi).

## Il controllo dell'ora
1. I 20 depositi a caso (seme 341) si pescano fra quelli che la regola userebbe: 8-K con voce 1.01, 7.01 o 8.01 senza 2.02, 2016-2024, che con l'ora salvata letta come
   ora universale cadono fra le 9:30 e le 15:00 di New York (se l'ora fosse sbagliata, è qui che farebbe danno). Si confrontano con «Accepted» della pagina indice della SEC, al secondo.

## Il caso
2. Depositi: `dati/p184/depositi.parquet`, solo modulo «8-K» (non «8-K/A»), tolte le società 1068125-1068128. Giorno e ora di New York.
3. Seduta intera: calendario di Alpaca (chiusura 16:00). Finestra: accettazione fra 9:30:00 e 15:00:00 comprese.
4. Società: dal numero SEC alla serie con `legame_tutte.parquet` (giorno del deposito fra `da` e `a`). Con due classi di azioni si prende la più scambiata.
5. Le 1.500 più scambiate: media dei dollari delle 20 sedute prima (almeno 15 presenti), fra le serie di `barre_tutte.parquet`, tolti i titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018)
   e i nomi da fondo senza un legame riconosciuto dai prezzi. Prezzo: chiusura non corretta della seduta prima almeno 5 $ (soglia applicata dopo la classifica).
6. Barre al minuto non corrette, senza `asof`, solo 9:30-16:00. Controllo con la serie giornaliera: primo prezzo e ultimo prezzo entro 2% da apertura e chiusura, dollari fra 0,5 e 1,6 volte;
   chi non torna si scarta e si conta. Se si scartano più del 10% dei casi, mi fermo.
7. P0 = chiusura dell'ultimo minuto della seduta finito entro l'ora di accettazione (se non c'è, per un deposito prima delle 9:31, il caso si salta). P15 = chiusura dell'ultimo minuto finito
   entro accettazione + 15 minuti. Entrata = apertura del primo minuto che comincia a quell'ora o dopo. Titolo e SPY allo stesso modo.
8. Filtro «già fuori»: |titolo - SPY| fra il prezzo di 60 minuti prima della fine del minuto di P0 (se prima delle 9:30: apertura della seduta) e P0 di 1% o più, nei due versi: si scarta.
9. «Un solo caso per società al giorno»: il primo deposito del giorno, in ordine di ora, che passa le regole 1-4.
10. «Meno di 600 casi»: contati dopo le regole 1-5 e il controllo delle barre, 2016-2024, V1 e V3 (la V2 ne usa un sottoinsieme).

## Conto
11. Conto di 10.000 $; ogni caso vale il 25% del conto alla chiusura del giorno prima; al massimo 4 posizioni insieme in ordine di ora di entrata (V3: una posizione occupa il posto fino alla chiusura della seduta dopo).
    Un caso saltato (regola 201, meno di una quota) non occupa posto. Comprati anche a frazioni, venduti allo scoperto solo quote intere.
12. Regola 201: la vendita si salta se fra l'apertura e l'entrata il titolo è sceso a -10% o peggio sulla chiusura di ieri (minimo dei minuti) o se ieri ha chiuso a -10% o peggio
    (il giorno dopo vale ancora, `stock/README.md`; senza il minimo di ieri si usa la chiusura).
13. Uscita: prezzo d'asta di chiusura (`/v2/stocks/auctions`, scambio più grande); se manca, la chiusura dell'ultimo minuto (contati). V3: asta della seduta dopo, riportata a quella del giorno
    con il rapporto chiusura corretta/non corretta (dividendi e frazionamenti) e le rettifiche di `rettifiche.py`. Se il titolo non ha più barre la seduta dopo, esce all'asta del giorno stesso.
14. SPY degli stessi giorni: rendimento totale di Yahoo (`dati/SPY.csv`), tutte le sedute 2016-2024. Anche la strategia conta tutte le sedute (a conto fermo prende gli interessi).
15. «Le due probabilità»: (a) Sharpe sopra quello dello SPY (`esame` con confronto); (b) serie strategia meno SPY con lo sconto per 3 versioni (`esame` sulla differenza).
16. Segnale rimescolato: i versi si mescolano fra tutti i casi (stessa quota esatta), 100 giri, seme 341, poi le stesse regole di salto. Giorno a caso (solo informazione): per ogni caso candidato
    un giorno a caso (seme 341) della stessa serie fra quelli in cui è nell'universo, seduta intera, senza alcun deposito della società in `depositi.parquet`, alla stessa ora.

## Dove sta ogni costo di `stock/README.md` (tutto in `prova.py`, funzione `conto`, salvo dove detto)
| Costo o regola | Qui |
|---|---|
| Commissione Alpaca 0 | niente |
| Tassa SEC 20,60 $ per milione venduto (anche per gli anni prima) | su ogni vendita |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | su ogni vendita |
| Scarto 0,02% sulle 100 più scambiate, 0,05% sulle altre | all'entrata (accanto 0,10%) |
| Asta: nessuno scarto, 0,0043 $ per azione | all'uscita |
| Prestito 3% l'anno sul valore vero | ogni vendita allo scoperto, almeno 1 giorno su 360 anche se chiusa in giornata; accanto 0% e 15% e senza i non facili di oggi |
| Dividendi (pagati da chi è venduto) | V3, dentro il rapporto corretto/non corretto |
| Operazioni volontarie 100 $ | nessuna adesione (si tiene al massimo un giorno) |
| Debito 6,75% sui comprati oltre il 100% del conto, ricavato dei corti non compensato | V3, controllo di notte |
| Margine dei corti e dei lunghi, conto mai sotto zero, tetto 200% | V3, controllo di notte; il pieno carico è 100% |
| Regola SEC 201 | punto 12 |
| Fondi esclusi dai corti | l'universo sono società (punto 5) |
| Interessi sui contanti | `contanti.py`, sul conto non impegnato in comprati (il ricavato dei corti non ne prende) |
| Base 10.000 $, quote intere | punto 11 |
