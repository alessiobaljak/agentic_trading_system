# 0834-15dic-esporta-storia-parita-f5.req

_eseguito: 2026-12-15 06:04 UTC_

**richiesta:** `esporta-storia`
**eseguito:** `.venv/bin/python -m scripts.esporta_storia`
**esito:** codice 0 in 783.1s

```
[firebase] connesso (Firestore + RTDB)
[esporta] firestore/trades.json.gz: 784 voci, 1.0 MB
[esporta] firestore/strategy_registry.json.gz: 2 voci, 0.1 MB
[esporta] firestore/discovered_strategies.json.gz: 1 voci, 0.0 MB
[esporta] firestore/strategy_params.json.gz: 4 voci, 0.1 MB
[esporta] firestore/strategy_weights.json.gz: 91 voci, 0.0 MB
[esporta] firestore/gate_history.json.gz: 2 voci, 0.0 MB
[esporta] firestore/gate_autopsy.json.gz: 3 voci, 0.0 MB
[esporta] firestore/drift.json.gz: 1 voci, 0.0 MB
[esporta] firestore/learning.json.gz: 2 voci, 0.0 MB
[esporta] firestore/calibration.json.gz: 1 voci, 0.0 MB
[esporta] firestore/supervisor.json.gz: 1 voci, 0.0 MB
[esporta] firestore/selector.json.gz: 3 voci, 0.0 MB
[esporta] firestore/portfolio.json.gz: 1 voci, 0.0 MB
[esporta] firestore/memory.json.gz: 3 voci, 0.0 MB
[esporta] firestore/insights.json.gz: 11 voci, 0.0 MB
[esporta] firestore/report_giornaliero.json.gz: 76 voci, 0.1 MB
[esporta] firestore/dashboard.json.gz: 5 voci, 0.0 MB
[esporta] firestore/asset_scores.json.gz: 1 voci, 0.0 MB
[esporta] firestore/ai_hypotheses.json.gz: 2 voci, 0.0 MB
[esporta] firestore/ai_shadow.json.gz: 240 voci, 0.1 MB
[esporta] firestore/_healthcheck.json.gz: 2 voci, 0.0 MB
[esporta] firestore/ai_spesa.json.gz: 16 voci, 0.0 MB
[esporta] firestore/discover_shards.json.gz: 6 voci, 0.0 MB
[esporta] firestore/giorni.json.gz: 58 voci, 0.0 MB
[esporta] firestore/optimize_shards.json.gz: 8 voci, 0.0 MB
[esporta] firestore/segnali_rifiutati.json.gz: 738 voci, 0.1 MB
[esporta] rtdb/_healthcheck.json.gz: 1 voci, 0.0 MB
[esporta] rtdb/account.json.gz: 4 voci, 0.0 MB
[esporta] rtdb/adapt_state.json.gz: 3 voci, 0.0 MB
[esporta] rtdb/avvii.json.gz: 20 voci, 0.0 MB
[esporta] rtdb/avvii_config.json.gz: 42 voci, 0.0 MB
[esporta] rtdb/azioni.json.gz: 6 voci, 0.0 MB
[esporta] rtdb/backlog.json.gz: 5 voci, 0.0 MB
[esporta] rtdb/bot_active.json.gz: 1 voci, 0.0 MB
[esporta] rtdb/bot_status.json.gz: 11 voci, 0.0 MB
[esporta] rtdb/btc_history.json.gz: 200 voci, 0.0 MB
[esporta] rtdb/commands.json.gz: 4 voci, 0.0 MB
[esporta] rtdb/conto_vero.json.gz: 2 voci, 0.0 MB
[esporta] rtdb/controllo.json.gz: 5 voci, 0.0 MB
[esporta] rtdb/decision_status.json.gz: 16 voci, 0.0 MB
[esporta] rtdb/demo_binance.json.gz: 12 voci, 0.1 MB
[esporta] rtdb/gate.json.gz: 5 voci, 0.0 MB
[esporta] rtdb/giorni_fatti.json.gz: 58 voci, 0.0 MB
[esporta] rtdb/learning_giorni.json.gz: 36 voci, 0.1 MB
[esporta] rtdb/learning_indice.json.gz: 36 voci, 0.0 MB
[esporta] rtdb/misure.json.gz: 1 voci, 0.0 MB
[esporta] rtdb/ops.json.gz: 1 voci, 0.0 MB
[esporta] rtdb/paper.json.gz: 1 voci, 0.0 MB
[esporta] rtdb/paper6.json.gz: 12 voci, 0.0 MB
[esporta] rtdb/paper_eventi.json.gz: 5 voci, 0.0 MB
[esporta] rtdb/paper_f5.json.gz: 7 voci, 0.0 MB
[esporta] rtdb/paper_g1.json.gz: 9 voci, 0.2 MB
[esporta] rtdb/paper_g11.json.gz: 7 voci, 0.0 MB
[esporta] rtdb/paper_g1n.json.gz: 7 voci, 0.0 MB
[esporta] rtdb/regime_history.json.gz: 48 voci, 0.0 MB
[esporta] rtdb/report_giornaliero.json.gz: 2 voci, 0.0 MB
[esporta] rtdb/risk_state.json.gz: 7 voci, 0.0 MB
[esporta] piano: data/voto_t: 4 file, 0 MB non compressi (da fare)
[esporta] piano: data/replay_gate: 1149 file, 0 MB non compressi (da fare)
[esporta] piano: data/gate_storia: 1 file, 25 MB non compressi (da fare)
[esporta] piano: data/gruppo_controllo: 239 file, 43 MB non compressi (da fare)
[esporta] piano: data/selettore: 1261 file, 2785 MB non compressi (da fare)
[esporta] macchina/file_sciolti.tar.gz: 8 voci, 0.0 MB
[esporta] macchina/backup_radice.tar.gz: 2 voci, 0.2 MB
[esporta] macchina/voto_t.tar.gz: 4 voci, 0.0 MB
[esporta] macchina/replay_gate.tar.gz: 1149 voci, 0.1 MB
[esporta] macchina/gate_storia.tar.gz: 1 voci, 4.3 MB
[esporta] macchina/gruppo_controllo.tar.gz: 239 voci, 13.2 MB
[esporta] macchina/selettore_parte1.tar.gz: 282 voci, 39.2 MB
[esporta] macchina/selettore_parte2.tar.gz: 175 voci, 39.8 MB
Archivio in ops/results/archivio_20261215 (2026-12-15 06:04 UTC): DA CONTINUARE: rilanciare esporta-storia, riprende da dove si e' fermato
file: 65 (65 scritti in questo giro) · 98.9 MB compressi · letture Firestore in questo giro: 2088 (tetto 20000)

  firestore/trades.json.gz                             784 voci    1048.7 kB  sha256 c63668642aa2
  firestore/strategy_registry.json.gz                    2 voci      92.5 kB  sha256 45c73838e160
  firestore/discovered_strategies.json.gz                1 voci      39.9 kB  sha256 1b5769622c0b
  firestore/strategy_params.json.gz                      4 voci      83.1 kB  sha256 b505e18a9671
  firestore/strategy_weights.json.gz                    91 voci      35.2 kB  sha256 e13122972d62
  firestore/gate_history.json.gz                         2 voci       7.7 kB  sha256 2d47429ab190
  firestore/gate_autopsy.json.gz                         3 voci       2.4 kB  sha256 93c66f9a9c62
  firestore/drift.json.gz                                1 voci       9.0 kB  sha256 d5ac4eb99133
  firestore/learning.json.gz                             2 voci       1.5 kB  sha256 ee5b646b8abe
  firestore/calibration.json.gz                          1 voci       0.3 kB  sha256 781f1f8e9c4e
  firestore/supervisor.json.gz                           1 voci       0.5 kB  sha256 f4f3c801a533
  firestore/selector.json.gz                             3 voci       1.4 kB  sha256 d629868df9ac
  firestore/portfolio.json.gz                            1 voci       3.6 kB  sha256 ce061a220e94
  firestore/memory.json.gz                               3 voci      15.3 kB  sha256 6baac190b04e
  firestore/insights.json.gz                            11 voci       4.3 kB  sha256 98cf983bd388
  firestore/report_giornaliero.json.gz                  76 voci      74.7 kB  sha256 7ab27c969dc9
  firestore/dashboard.json.gz                            5 voci      47.5 kB  sha256 2129596647d5
  firestore/asset_scores.json.gz                         1 voci       1.8 kB  sha256 01ded676e994
  firestore/ai_hypotheses.json.gz                        2 voci       1.0 kB  sha256 56ab73fba67b
  firestore/ai_shadow.json.gz                          240 voci      69.8 kB  sha256 58d31f07c291
  firestore/_healthcheck.json.gz                         2 voci       0.1 kB  sha256 d0ef7d84b054
  firestore/ai_spesa.json.gz                            16 voci       0.9 kB  sha256 f2c8d9f34416
  firestore/discover_shards.json.gz                      6 voci       1.7 kB  sha256 1f0ba8f18fe5
  firestore/giorni.json.gz                              58 voci       3.8 kB  sha256 3b1de544e2ed
  firestore/optimize_shards.json.gz                      8 voci       1.1 kB  sha256 a3cf70359643
  firestore/segnali_rifiutati.json.gz                  738 voci      56.6 kB  sha256 87cd70e48129
  rtdb/_healthcheck.json.gz                              1 voci       0.0 kB  sha256 f753aa988ce1
  rtdb/account.json.gz                                   4 voci       0.1 kB  sha256 372597e101d4
  rtdb/adapt_state.json.gz                               3 voci       1.5 kB  sha256 c98f568e587f
  rtdb/avvii.json.gz                                    20 voci       0.2 kB  sha256 14884729fb9a
  rtdb/avvii_config.json.gz                             42 voci       2.5 kB  sha256 485ae72befe2
  rtdb/azioni.json.gz                                    6 voci       0.4 kB  sha256 ba6ed6f19f56
  rtdb/backlog.json.gz                                   5 voci      17.7 kB  sha256 873c6d98c6d9
  rtdb/bot_active.json.gz                                1 voci       0.0 kB  sha256 13d374d6d43f
  rtdb/bot_status.json.gz                               11 voci       0.3 kB  sha256 bac05a7c946f
  rtdb/btc_history.json.gz                             200 voci       2.6 kB  sha256 80197d2cf235
  rtdb/commands.json.gz                                  4 voci       0.5 kB  sha256 adaede55b2fd
  rtdb/conto_vero.json.gz                                2 voci       0.3 kB  sha256 f4605f4477ac
  rtdb/controllo.json.gz                                 5 voci       4.5 kB  sha256 972cadfcab5e
  rtdb/decision_status.json.gz                          16 voci       0.4 kB  sha256 544a19716320
  rtdb/demo_binance.json.gz                             12 voci     136.8 kB  sha256 e401a2428fa9
  rtdb/gate.json.gz                                      5 voci      14.6 kB  sha256 c9a82085c2fe
  rtdb/giorni_fatti.json.gz                             58 voci       0.7 kB  sha256 15f8e80c4191
  rtdb/learning_giorni.json.gz                          36 voci      95.1 kB  sha256 cb42a5cb1494
  rtdb/learning_indice.json.gz                          36 voci       0.4 kB  sha256 47fadd680f8c
  rtdb/misure.json.gz                                    1 voci      23.5 kB  sha256 daea792c7a0b
  rtdb/ops.json.gz                                       1 voci       0.1 kB  sha256 98b340044ef2
  rtdb/paper.json.gz                                     1 voci       6.8 kB  sha256 d85b86f30212
  rtdb/paper6.json.gz                                   12 voci       4.6 kB  sha256 6b38de64b1cd
  rtdb/paper_eventi.json.gz                              5 voci       4.0 kB  sha256 485baf2872a7
  rtdb/paper_f5.json.gz                                  7 voci       5.1 kB  sha256 2d8a397385d9
  rtdb/paper_g1.json.gz                                  9 voci     174.8 kB  sha256 7ba947f9f0bf
  rtdb/paper_g11.json.gz                                 7 voci       9.8 kB  sha256 6ff99d084b54
  rtdb/paper_g1n.json.gz                                 7 voci      11.1 kB  sha256 dab7ad9df47d
  rtdb/regime_history.json.gz                           48 voci       0.6 kB  sha256 f31f198cc78e
  rtdb/report_giornaliero.json.gz                        2 voci       6.0 kB  sha256 dbed075db871
  rtdb/risk_state.json.gz                                7 voci       0.2 kB  sha256 6bf268b80ea5
  macchina/file_sciolti.tar.gz                           8 voci      26.6 kB  sha256 b27c92ba1a6d
  macchina/backup_radice.tar.gz                          2 voci     219.1 kB  sha256 30c2d93eb570
  macchina/voto_t.tar.gz                                 4 voci      11.2 kB  sha256 a0c547676633
  macchina/replay_gate.tar.gz                         1149 voci      70.2 kB  sha256 f5373e9fe889
  macchina/gate_storia.tar.gz                            1 voci    4264.0 kB  sha256 68fe4d0d7733
  macchina/gruppo_controllo.tar.gz                     239 voci   13207.4 kB  sha256 bf3ddc7f0552
  macchina/selettore_parte1.tar.gz                     282 voci   39176.3 kB  sha256 db963b6ea72d
  macchina/selettore_parte2.tar.gz                     175 voci   39777.2 kB  sha256 2b30cab2e7cf

RIMASTI FUORI (con il motivo):
  (il resto): tempo del giro finito (780 s): rilanciare esporta-storia, riprende da qui
```
