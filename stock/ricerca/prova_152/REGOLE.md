# Prova 152: vendere allo scoperto i crolli d'apertura con una notizia ufficiale, solo con ordini che la legge permette (seguito della 151), regole scritte prima, 22 dicembre 2026

## Perché, e cosa è già stato visto
Nella 151 la vendita allo scoperto dei crolli **con** modulo della SEC (la notizia vera continua: Savor 2012, Chan 2003) ha fatto 20,8% l'anno contro 15,2% dello SPY, discesa −33,7% contro −33,7%, t 3,19
(2,93 contando solo i giorni veri), 2022 negativo. **Non era la versione fissata**: è scelta dopo aver visto i numeri. Inoltre 706 vendite su 3.186 sono su titoli giù del 10% o più: la regola 201 della SEC vieta
di venderli allo scoperto al prezzo di chi compra per quel giorno e il giorno dopo. Quelle vendite rendevano 47 punti base nette contro 5 delle altre; senza di loro il conto faceva 16,6%. Il lordo per
evento è 27,7 punti base, il netto 14,2: metà se ne va nell'entrata a mercato.
Domanda nuova: con un **ordine limite che aspetta** (permesso anche sotto la regola 201, e senza pagare lo scarto) il guadagno resta, o si viene eseguiti solo quando il titolo risale? Lo sviluppo 2016-2024 è quindi
**già visto**: qui serve a dire se la strada è percorribile; il giudizio vero è il periodo chiuso, una volta sola.

## Dati
Gli stessi della 151 (`prova_151/dati/`, `prova_151/risultati/`): eventi, moduli, barre al minuto, correzioni dei salti falsi e dei doppioni. Nessuno scarico nuovo, salvo minuti mancanti. Si ricontrolla che
V3 della 151 torni identica prima di cominciare.

## Regola
Conto sempre al 100% in SPY. Evento: salto d'apertura ≤ −4% con modulo della SEC fra le 16:00 del giorno di borsa prima e le 9:30 (come V3 della 151). Prezzo della chiusura prima almeno 10 $.
Alle 9:35: ordine limite di vendita allo scoperto a L = ultimo prezzo prima delle 9:35 più 1 centesimo, valido fino alle 10:05. **Eseguito solo se** il massimo di una barra al minuto fra le 9:35 e le 10:04
arriva almeno a L × 1,0005 (toccare il prezzo non basta); prezzo d'esecuzione L. Se no, niente operazione. Nessuna barra nella finestra (titolo sospeso) = niente operazione. Quantità: 10% del conto per titolo, al
massimo 10 insieme (i 10 con più scambi il mese prima; i posti si assegnano alle 9:35, anche se poi l'ordine non viene eseguito). Uscita: asta di chiusura. Niente corti la notte.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | la regola |
| V2 | solo moduli con i risultati trimestrali (voce 2.02 dell'8-K, o 6-K) |
| V3 | solo gli altri moduli |
| V4 | V1 con lo stesso importo di SPY comprato alle 10:05 e venduto in chiusura (toglie la scommessa sul mercato di quel giorno) |
| V5 | V1 con 5% per titolo, al massimo 20 |
| V6 | controllo: la stessa regola sui crolli **senza** modulo (non deve guadagnare) |

Versione **fissata ora** per il periodo chiuso: **V1**. Accanto, senza giudicare: quota di ordini eseguiti; rendimento medio dei titoli eseguiti e di quelli non eseguiti (quanto pesa essere eseguiti solo sui
rimbalzi); eventi sotto −10% e sopra; margine L × 1,000 e 1,0015 al posto di 1,0005; anni; 2016-2022 e 2023-2024; t con il tetto ai giorni veri; senza i 10 giorni migliori.

## Costi
Entrata: nessuno scarto (ordine che aspetta), tassa SEC; uscita all'asta come la 13; prestito 3% l'anno per un giorno, e accanto 20% l'anno (titoli difficili da prendere in prestito). Limite dichiarato: lo storico dei
titoli prestabili non c'è; per questo solo le 500 più scambiate e sopra 10 $.

## Periodo, esame, periodo chiuso, consegne
* Sviluppo 1/2/2016-31/12/2024. Esame `ricerca/prova_001/esame.py` con `contanti=`; accanto il **criterio del proprietario** (rendimento sul conto sopra lo SPY degli stessi giorni E discesa non peggiore).
* Il periodo chiuso lo apre solo la sessione principale, una volta, per V1, se V1 passa il criterio del proprietario sul 2016-2024. Lettura fissata ora: **regge** solo se nel 2/1/2025-11/12/2026 il
  conto rende più dello SPY, con discesa non peggiore, e la sola parte a eventi (conto meno SPY) è positiva in tutti e due gli anni. Se no, chiusa senza ritocchi.
* Consegne: `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md`, `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo), `verifiche_prova152.py`.
