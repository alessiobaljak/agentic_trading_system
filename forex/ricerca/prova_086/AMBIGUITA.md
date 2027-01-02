# Prova 86: letture chiuse prima di ogni rendimento (2 gennaio 2027, scritte alle 16:34 UTC)

Regole: `REGOLE.md` (salvate, impronta dc325b6b). Nessuna scelta qui sotto è stata fatta guardando un guadagno.

## Dati
1. **File già scaricati da Yahoo, difettosi**: nelle quattro materie prime (petrolio, oro, rame, ferro) la data era spostata un giorno indietro d'estate (da 372 a 376 righe di domenica: sguardo avanti). Non usati. Tutto riscaricato con la data presa nel fuso della borsa (`scarica.py`). Le altre dieci serie coincidono.
2. Regno Unito: dal file della Banca d'Inghilterra si aprono solo i due libri 2005-2015 e 2016-2024 (curva a pronti, 2 anni). Il libro 2025 non si apre; l'archivio resta in memoria e non si salva.
3. Australia: la serie a due anni comincia il 2 settembre 2013 (le regole dicevano «da maggio, con i primi giorni vuoti»): i canali australiani dei rendimenti nascono quando ci sono 250 giorni di storia.
4. Griglia dei giorni: lunedì-venerdì dal 2013 senza 25 dicembre e 1° gennaio. Un dato mancante ripete l'ultimo.
5. Scadenze dei contratti di petrolio, rame e ferro: salti di Yahoo dichiarati, non corretti.

## Segnale
6. Motore con ritardo (Italia-Germania, rendimenti, fondi): legame e b allineati per data, fino all'altro ieri; X è la variazione del motore fino all'altro ieri, R quella della coppia fino a ieri.
7. «Variazioni tagliate a 5 volte l'oscillazione dei 250 giorni prima»: si taglia la variazione di un giorno della serie finale di ogni motore (per coppia quando è una differenza), poi si somma di nuovo; servono almeno 60 giorni per tagliare.
8. Finestre di 250 giorni intere. Nella «recupera» l'oscillazione è la deviazione di (b di oggi × X − R) sugli ultimi 250 giorni. Nella «segui» quella di X.
9. Flussi dei fondi: per ogni fondo (quote oggi − ieri) × valore di oggi ÷ (quote di ieri × valore di ieri), **sommato** fondo per fondo (lettura letterale); dollaro zero.
10. Oscillazione della coppia: 60 giorni dei cambiamenti giornalieri fino a ieri. Covarianza: 60 giorni fino a ieri. Canali di un tema: le 28 coppie; con meno di 3 vivi il tema vale zero.
11. Versione C: «il canale da solo» segue la stessa regola del tema, quindi la sua posizione è portata al 10% (resta il verso; la grandezza di z si perde). Un quarto di 2.016 = **504** accesi; n ÷ 504.

## Conto di carta, voto, scelta
12. Posizioni dei temi nella media del conto vero = la posizione **voluta** del tema (non quella a un quarto del suo conto di carta).
13. Il conto di carta parte dalla prima mattina, ma i suoi guadagni contano per il voto dal 311° giorno (primavera 2014). Nessuna soglia di 0,10, nessun interesse, mezza differenza più scarto.
14. Voto «fino a ieri»: l'ultimo guadagno usato finisce alla mattina di ieri (più prudente). La differenza del conto di carta usa la tabella comune anche nel 2013-2015 (vale gennaio 2016), come chiedono le regole; la tabella contiene mediane di anni dopo: dichiarato.
15. Scelta il primo giorno di `calendario()` di ogni mese.

## Conto vero
16. Prezzo delle 8:05 di Londra: apertura del primo minuto fra 8:05 e 8:10. Se manca: niente ordini su quella coppia; per contare il valore si usa l'ultimo prezzo prima.
17. Ogni giorno: ordine = un quarto di (voluta − attuale), solo se in valore almeno 0,10 volte il conto. Se dopo gli ordini la somma supera 5 si riducono tutte le posizioni (anche sotto 0,10).
18. Nessuna chiusura forzata al 31 dicembre 2024: le posizioni restano valutate.
19. Coppia da sola: posizione voluta = media degli z della coppia nei temi accesi (canale spento = 0; motore che non esiste per la coppia = fuori dalla media) × 3, tagliata fra −1 e +1; stessi ordini (un quarto, almeno 0,10). Con 48 prove, la probabilità conta 48.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza (con la commissione 0,007% a giro dentro) | `motore.conto_vero`: `cd`, intera su chi compra la coppia, zero su chi vende, all'ora del prezzo (`spese.differenza`); conto di carta: mezza su ogni ordine (`conto_carta`, come da regole) |
| Scarto di ogni ordine | `cs` in `conto_vero`, `sc` in `conto_carta` (`spese.scarto`) |
| Notizie forti ×3 | gli ordini sono alle 8:05-8:10 di Londra: nessuna ora fissa di dati cade lì; riunioni delle banche centrali controllate in `controlli.py` |
| Interessi della notte, margine, notte tripla | `spese.notte` nei due versi, per ogni notte di `calendario()` (`conto_vero`) |
| Lira turca +20 punti | solo nelle coppie da sola USDTRY ed EURTRY (`calcola.py`) |
| Fra le 16:55 e le 17 | nessun ordine lì |
| Conversione in dollari | cambio del momento in cui si conta (`prezzi_conto`) |
| Leva al massimo 5 quando si ordina | `conto_vero` (`taglio`) |
| Feste | 25 dicembre e 1° gennaio fuori dal calendario, le loro notti non si contano |

## Controlli della sezione 11 (fra le 16:35 e le 16:37 UTC, prima di ogni rendimento, che esce alle 16:38)
```
16:35 UTC canali vivi medi su 28 per motore: borsa_usa 19.3, petrolio 12.8, oro 14.5, rame 17.3, ferro 5.6, tasso_usa_10 16.3, emergenti 19.8, borsa_giappone 17.9, crisi_euro 5.8, borse_di_casa 17.2, rendimenti_2a 15.8, soldi_fondi 2.6
16:35 UTC giorni dal 2016: 2336; primo giorno con un voto 2015-09-30; temi accesi medi 18.0, minimi 17
16:35 UTC banche nel file: BCE BOE BOJ FED NORGES RBA RIKSBANK SNB
16:35 UTC riunioni fra le 8:00 e le 8:15 di Londra: 0
16:36 UTC taglio 2017-03-15: posizioni dei temi diverse 0.0e+00, voti diversi 0.0e+00, scelte diverse 0, posizioni del conto A 0.0e+00; C: canali 0.0e+00, scelte 0, conto 0.0e+00
16:36 UTC taglio 2020-06-01: posizioni dei temi diverse 0.0e+00, voti diversi 0.0e+00, scelte diverse 0, posizioni del conto A 0.0e+00; C: canali 0.0e+00, scelte 0, conto 0.0e+00
16:36 UTC taglio 2023-09-04: posizioni dei temi diverse 0.0e+00, voti diversi 0.0e+00, scelte diverse 0, posizioni del conto A 0.0e+00; C: canali 0.0e+00, scelte 0, conto 0.0e+00
16:36 UTC orologio petrolio avanti di un giorno: voti dei suoi 6 temi cambiati nel 100% dei giorni (altri temi: differenza massima 0.0e+00); giorni-tema con scelta diversa 4666
16:36 UTC orologio rendimenti_2a avanti di un giorno: voti dei suoi 6 temi cambiati nel 100% dei giorni (altri temi: differenza massima 0.0e+00); giorni-tema con scelta diversa 2678
16:36 UTC orologio soldi_fondi avanti di un giorno: voti dei suoi 6 temi cambiati nel 100% dei giorni (altri temi: differenza massima 0.0e+00); giorni-tema con scelta diversa 2480
16:36 UTC mano 2017-10-16 AUDUSD: temi accesi 18; voluta a mano -0.62686; attuale +0.88729; ordine a mano -0.37854 contro -0.37854 del programma (leva voluta 4.90); minuto 07:05 UTC; differenza 1.98 punti base, costo a mano 0.00e+00+7.57e-06 contro 0.00e+00+7.57e-06; notte a mano -1.042e-05 per unità contro -1.042e-05
16:37 UTC mano 2021-05-25 USDCAD: temi accesi 18; voluta a mano +0.26409; attuale +0.75230; ordine a mano -0.12205 contro -0.12205 del programma (leva voluta 5.00); minuto 07:05 UTC; differenza 1.50 punti base, costo a mano 0.00e+00+2.44e-06 contro 0.00e+00+2.44e-06; notte a mano -2.431e-05 per unità contro -2.431e-05
16:37 UTC mano 2024-06-27 NZDUSD: temi accesi 18; voluta a mano -0.38046; attuale -0.94512; ordine a mano +0.14117 contro +0.14117 del programma (leva voluta 5.00); minuto 07:05 UTC; differenza 2.26 punti base, costo a mano 3.19e-05+2.82e-06 contro 3.19e-05+2.82e-06; notte a mano -2.431e-05 per unità contro -2.431e-05
```
20. Scadenze dei contratti di petrolio (`BZ=F`), rame (`HG=F`) e ferro (`TIO=F`): fanno salti nel prezzo di Yahoo (per esempio ferro +16% il 3 luglio 2017, non verificato se sia una scadenza). Dichiarati, non corretti.
