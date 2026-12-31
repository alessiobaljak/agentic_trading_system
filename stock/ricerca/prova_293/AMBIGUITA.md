# Prova 293: ambiguità chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 11:45 UTC, prima di calcolare qualunque rendimento. Nessuna cambia la domanda. Le regole non citano risultati di altre prove né del 2025-2026
(solo il criterio futuro).

## Scelte sulle regole
1. **Reclami**: conteggi per società e mese di ricevimento. Il limite `date_received_max` dell'archivio è COMPRESO (controllato: 1/4/2019 da solo 873, 1-2/4 1.944), quindi ogni mese va dal primo all'ultimo giorno.
2. **Legame**: fatto a mano (`fai_legame.py` -> `legame_reclami.csv`) sui nomi con almeno 30 reclami in una finestra di 12 mesi (nota della sessione). Sono 1.172 nomi; legati 237 nomi a circa 218 simboli, molti più dei 40-70 stimati.
   Le controllate vanno alla società madre quotata negli Stati Uniti (anche certificati esteri in borsa, per esempio HSBC, BCS, SAN, TM); le società quotate solo fuori borsa o solo all'estero restano fuori (Experian, Nissan, Volkswagen, Mercedes).
3. **Date del legame**: un reclamo va al simbolo che possiede quel nome nel mese di ricevimento (lettura letterale). Un'acquisizione può quindi far salire il segnale senza che i clienti siano peggiorati (per esempio GPN, INTU, TFC). Le quotazioni in borsa di una società già esistente non tagliano la storia dei reclami.
   Società arrivate in borsa fondendosi con una scatola vuota: entrano solo dal mese della fusione (`QUOTATA_DAL` in `dati.py`).
3bis. **Stessa società con due simboli**: Mr. Cooper (COOP) porta la storia dei reclami di Nationstar (NSM): è un cambio di nome, non un'acquisizione (scelto prima di ogni rendimento).
4. **Nome sparito**: dopo il mese di fine del legame la società non entra più nell'universo.
5. **Base**: «almeno 30 reclami nei 12 mesi prima della finestra» = somma m-15..m-4 per simbolo. Primo mese calcolabile con lo scarico dal 2015: segnale di aprile 2016, prima entrata a inizio maggio 2016.
6. **Serie**: dalla prima entrata al 31 dicembre 2024 (quattro mesi del 2016 senza segnale non entrano; accanto, solo come informazione, la serie con i primi quattro mesi in contanti). L'ultima posizione (dicembre 2024) è valutata alla chiusura del 31/12/2024 senza venderla.
7. **Terzi**: in ogni lato n = parte intera di (società / 3). A parità di segnale vince lo scambio più alto. V2: fra le sole società con la capitalizzazione; se sono meno di 20 il mese è in contanti.
8. **V2, capitalizzazione**: azioni del frontespizio depositato prima del giorno della decisione (non più vecchie di 400 giorni) per chiusura grezza del giorno; corrette per i frazionamenti fatti in mezzo e per le azioni per certificato
   (HSBC 5, BCS 4, TM 2 poi 10, HMC 1 poi 3). Sotto 50 milioni il numero è considerato finto. Chi non ha il numero resta fuori da V2 Dove il frontespizio manca valgono le voci di `conti/` (azioni in circolazione, poi medie ponderate), depositate prima della decisione. Berkshire: equivalenti della classe A per 1.500.
9. **Universo**: chiusura grezza del giorno della decisione almeno 5 $; mediana degli scambi in dollari delle 20 sedute (senza barra = zero) almeno 5 milioni.
10. **Asta**: asta di chiusura di Alpaca; se manca o è lontana oltre il 10% dalla chiusura grezza della barra si usa la barra, e si conta. Senza barra quel giorno non si apre; una posizione aperta si chiude all'ultima chiusura.
11. **SPY**: `dati/SPY.csv` (rendimento totale), comprato alla chiusura del giorno della prima entrata e tenuto, senza spese.
12. **V3**: stesse scelte di V1, 150% per lato.
13. **Ribilanciamento**: ogni mese si riporta ai pesi scritti e si scambia solo la differenza. Comprati a frazioni, venduti allo scoperto a quote intere sul prezzo grezzo d'asta.
14. **Contanti**: fruttano (`contanti.py`) solo i soldi propri non investiti (conto meno comprati, se positivo); il ricavato dei corti non frutta.
15. **Criterio 2**: probabilità che lo Sharpe oltre i contanti superi quello dello SPY, ed esame sulla serie strategia meno SPY con lo sconto per 3 versioni. Tutte e due almeno 0,80.
16. **Segnale rimescolato**: 100 giri, seme 293, i valori di V1 permutati fra le società dello stesso mese, motore di V1.
17. **Prezzi mancanti**: `barre_complete.parquet` non ha 20 serie di società del legame (per esempio TCF fino al 2019, Ditech/Walter). Scaricate in `dati/p293/barre_mancanti.parquet` (`scarica_barre.py`); difetto segnalato, il file comune non è toccato.
    Nessuna correzione degli scorpori per queste serie oltre a `correggi()`.

## Dove sta ogni costo (`stock/README.md`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0; aste 0 di scarto, 0,0043 $ per azione per lato | `conto.py`, `COMM`, `spese()` |
| Tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione, max 8,30 | `conto.py`, `SEC`, `FINRA`, `spese()` |
| Scarto fuori dalle aste | non usato: si opera solo in asta (chi esce dalla borsa è valutato all'ultima chiusura) |
| Prestito 3% l'anno sui corti (accanto: zero) | `conto.py`, `gira(prestito=)` |
| Titoli difficili da prestare (lotti di 100) | sul passato non si sa quali lo erano: 3% su tutti, nessun costo a lotti |
| Dividendi incassati e pagati | nelle chiusure corrette (`adjustment=all`) |
| Adesione a operazioni volontarie 100 $ | nessuna adesione: la prova non aderisce a offerte |
| Debito 6,75% l'anno su 360, ricavato dei corti non lo riduce (accanto: compensato) | `conto.py`, `DEBITO`, `compensa=` |
| Margine minimo ogni giorno, chiusura forzata | `conto.py`, `req` |
| Quote intere per i corti | `conto.py`, `quote = floor` |
| Interessi sui contanti | `ricerca/contanti.py` |

Aggiornamento delle 12:00 UTC circa, sempre prima di ogni rendimento (il primo calcolo è delle 12:11, vedi `varianti.csv`): aggiunti il punto 3bis (Mr. Cooper) e il ripiego sulle voci di `conti/` del punto 8.
