# Prova 87: letture scelte e dove sta ogni spesa

Ore di Greenwich del 2 gennaio 2027. È una ricerca nei dati: le prime sei letture sono state chiuse prima del primo rendimento, le altre mentre si cercava, guardando il 2016-2020.

| Ora | Punto | Lettura |
|---|---|---|
| 16:43 | «Secondo giorno lavorativo dopo d» | lunedì-venerdì senza le feste americane **e** quelle inglesi (più feste, più tardi il dato è noto: prudente). Nel codice `base.noto_dal` |
| 16:43 | Quote di un fondo senza dato | si ripetono le ultime: quel giorno il flusso è zero e il cambio cade sul primo giorno dopo |
| 16:43 | Flusso | (quote di oggi − quote di ieri) / quote di ieri. Il valore della quota non entra: il cambio di oggi non può diventare un flusso |
| 16:43 | Settimana norvegese | si usa dal giovedì alle 8:05 di Londra (venerdì se il mercoledì è festa) |
| 16:44 | Ora delle decisioni | un prezzo per ora di Londra, al minuto 5; le ricette decidono e scambiano alle 8:05 |
| 16:46 | Storia prima del 2016 | flussi dal 1996, cambi ufficiali della Banca centrale europea dal 1999 (un prezzo al giorno): servono a guardare se un segnale c'era anche prima e a insegnare al programma, mai a giudicare |
| 16:55 | Quote del conto | frazioni del conto di quel momento; si cambiano solo se si spostano di oltre 0,05 volte il conto |
| 17:16 | Leva | al massimo 5 volte quando si apre: se la somma supererebbe 5, tutte le posizioni si riducono insieme. Dopo una perdita può salire (massimo visto 5,32) e non si taglia |
| 17:16 | Prezzo che manca alle 8:05 | non si apre e non si aumenta; chi deve ridurre o chiudere esce al primo prezzo dopo |
| 17:25 | «Insegnare a un programma» | la ricetta 1 si riaddestra all'inizio di ogni anno con tutti gli anni finiti dal 2006, compresi 2016-2020 quando tocca al 2021 e oltre: nel giudizio usa quindi, per il 2024, anche il 2021-2023. Non guarda mai un giorno che non è ancora passato |
| 17:25 | Una operazione | un ordine è un cambio di posizione su una coppia; una «operazione intera» va da quando una coppia si apre, o cambia lato, a quando si chiude o cambia lato |

## Dove sta ogni spesa di `forex/README.md`
| Spesa o regola | Dove |
|---|---|
| Differenza fra i prezzi, intera, all'ora in cui si compra, commissione compresa | `motore.conto`: `spese.differenza(coppia, 8:05 di Londra, forti)` su ogni acquisto (anche quello che chiude una vendita) |
| Scarto di ogni ordine | `motore.conto`: `spese.scarto(coppia)` su acquisti e vendite, per 3 nelle ore forti |
| Spesa per 3 con dati e banche centrali | `motore.forti`: ore fisse del README e `banche_centrali.csv`. Alle 8:05 di Londra non cade mai (0 giorni su 1.297), ma il controllo è acceso |
| Interessi della notte, notte tripla, margine nei due versi | `motore.conto`: `spese.notte(coppia, giorno, lato)` sul valore di ogni posizione aperta alle 17:00 di New York |
| Ricarico delle 16:55-17:00 e ordini in attesa | non toccano: solo ordini a mercato alle 8:05 |
| Guadagno in dollari | al cambio del momento in cui si conta (ordine o chiusura) |
| Posizioni aperte valutate ogni giorno | alle 17:00 di New York, al prezzo di vendita |
| Lira turca, valute emergenti | non ci sono nelle ricette |
| Posizioni ancora aperte l'ultimo giorno | valutate alla chiusura, senza pagare l'uscita (circa 0,03 punti) |
