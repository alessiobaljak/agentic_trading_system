# Archivio delle revisioni delle azioni (righe tolte da AUDIT_LOG.md)

Riepilogo: il 12 dicembre la prova 13 (FAIL come netto: costo d'asta circa zero, asta presa dalle barre) e la prova 17 (PASS tecnico del «no»; esame contro lo SPY corretto lo stesso giorno). Entrambe chiuse. Il 13 dicembre il servizio v2 (REQUEST CHANGES, chiuso dal ricontrollo dello stesso giorno). Il 15 e il 16 dicembre due modifiche del servizio (fonte del VIX; barre dello SPY fino a ieri e allarmi), entrambe APPROVE e chiuse con i Bassi al backlog. Il 17 dicembre la terza revisione del secondo demo (`giro.sh`, APPROVE, chiusa; Medio R3 al backlog), spostata qui il 22 dicembre.

| Data | Oggetto | Commit | Verdetto | Rapporto | Stato |
|---|---|---|---|---|---|
| 2026-12-12 | Prova 13, variante 1 | non verificabile (storia «stock» bloccata) | FAIL come netto | `2026-12-12-prova013.md` | chiuso |
| 2026-12-12 | Prova 17, variante 3 | partenza 3ff3e06, copia 0ae306c | PASS tecnico del «no»; Alto per l'area sull'esame contro lo SPY | `2026-12-12-prova017.md` | chiuso (esame corretto il 12 dicembre) |
| 2026-12-13 | Servizio v2: ordini «cls» SPY sul demo, regola VIX | 9afc3e3 (HEAD; diff non verificabile, storia bloccata) | REQUEST CHANGES: Bloccante 1 interruttore FERMA, Alto 2 dimensione e ribilancio; Medi 3-6; 17 passed | `2026-12-13-servizio-v2.md` | chiuso dal ricontrollo |
| 2026-12-13 | Servizio v2, ricontrollo delle correzioni | 4742de1 (HEAD, albero pulito; diff non verificabile) | APPROVE: Bloccante 1, Alto 2, Medio 3 chiusi; 22 passed; Medio 5 e Bassi 12-15 al backlog | `2026-12-13-servizio-v2.md` (sezione Ricontrollo) | chiuso |
| 2026-12-15 | Servizio: fonte del VIX e agente di Yahoo | modifica non committata (storia bloccata) | APPROVE; Medio 1 (file Cboe vecchio non prova Yahoo), Bassi 2-3; 23 passed | `2026-12-15-fonte-vix.md` | chiuso (Medio e Bassi al backlog) |
| 2026-12-16 | Servizio: fine delle barre SPY = ieri, giri senza decisione non toccano allarmi/vix, più la modifica di solo resoconto di giro_vix | modifiche non committate su 79971f5 | APPROVE; nessun Bloccante né Alto; Bassi 1-5; 25 passed | `2026-12-16-barre-spy-allarmi.md` | chiuso (Bassi al backlog; ok del proprietario per il riavvio) |
| 2026-12-17 | Secondo demo, terza revisione: `giro.sh` dopo R1 e R2 | file non committati (storia bloccata) | APPROVE; R1 e R2 chiusi; 37 passed | `2026-12-17-secondo-demo.md` (terza revisione) | chiuso (Medio R3 al backlog) |

## Righe tolte dall'indice il 26/12/2026
| Prova 34 (VIX sullo SPY), B premio R=10 positivo, lungo o fuori | 2026-12-13 | PASS tecnico; «non candidata» giusto | Alti condizionati: regola degli anni; R=10 picco (vicini 0,66-0,87) |
| Prova 17 (prima della Fed), variante 3 | 2026-12-12 | PASS tecnico del «no» | esame «batte lo SPY» corretto il 12 dicembre |
| Servizio v1 | 2026-12-11 | vedi rapporto | `2026-12-11-servizio-v1.md` |

## Righe tolte dall'indice il 30/12/2026
| Servizio: barre dello SPY fino a ieri e allarme VIX che resta | 2026-12-16 | APPROVE | decidi() ferma ancora senza la barra di ieri; 403 = allarme; Bassi 1-5; 25 passed; `2026-12-16-barre-spy-allarmi.md` |
| Servizio: fonte del VIX (cdn-api.cboe.com, Yahoo con agente da browser) | 2026-12-15 | APPROVE | Medio 1: Cboe 200 senza ieri non prova Yahoo; Bassi 2-3; 23 passed; `2026-12-15-fonte-vix.md` |
| Servizio v2 (ordini demo, regola VIX) | 2026-12-13 | APPROVE al ricontrollo (prima REQUEST CHANGES) | interruttore `/var/lib/trading-stock/FERMA`, ordini solo ai cambi di stato; `2026-12-13-servizio-v2.md` |
