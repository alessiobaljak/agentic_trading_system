'use client';

import {
  Delta, Pannello, Riquadro, giornoBreve, giornoNelFuso, metricheDaSerie, oraItaliana, soldi, useAdesso,
} from '../comuni';
import { coloreDi, useAzioni } from './dati';

/**
 * La pagina principale delle azioni (12 dicembre 2026; stesso aspetto delle pagine crypto dal 24 dicembre): il conto demo di Alpaca come lo
 * legge il servizio sulla macchina ogni 5 minuti (dati.ts). I giorni sono quelli della borsa di New York.
 */
const FUSO = 'America/New_York';
const virgola = (x: number | undefined, cifre: number) => (x == null ? '—' : x.toFixed(cifre).replace('.', ','));
const quanti = (x: number | null | undefined) => (x == null ? '—' : x.toLocaleString('it-IT', { maximumFractionDigits: 4 }));
const STATO: Record<string, string> = { filled: 'eseguito', new: 'in attesa', accepted: 'in attesa', partially_filled: 'in parte', canceled: 'annullato', expired: 'scaduto', rejected: 'rifiutato' };
const segno = (x: number | null | undefined) => (x == null || Math.abs(x) < 0.005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

function oraNY(iso?: string): string {
  if (!iso) return '—';
  const t = Date.parse(iso);
  return Number.isFinite(t) ? oraItaliana(Math.floor(t / 1000)) : '—';
}

export default function ContoDemo() {
  const { dati, arrivato } = useAzioni();
  const adesso = useAdesso();
  const demo = dati?.demo;
  const valuta = !demo?.valuta || demo.valuta === 'USD' ? '$' : demo.valuta;
  const descrizione = 'Il conto demo delle azioni americane su Alpaca: soldi finti, ordini veri. Ci gira una sola strategia, la regola sul VIX (accesa da te il 13 dicembre 2026), con una cassa partita da 10.000 $.';
  const etichetta = <span className="cr-etichetta demo" style={{ borderColor: coloreDi(34) }}>ordini veri · soldi finti</span>;

  if (!arrivato || !demo) {
    return (
      <Pannello titolo="Conto demo Alpaca" colore={coloreDi(34)} info={descrizione} etichetta={etichetta}>
        <p className="cr-nota">{arrivato ? 'Nessun dato del conto demo ancora su Firebase: il servizio sulla macchina lo scrive ogni 5 minuti.' : 'Lettura…'}</p>
      </Pannello>
    );
  }

  const serie = dati?.demo_giorni ?? {};
  const giorni = Object.keys(serie).sort();
  const base = giorni.length ? serie[giorni[0]] : demo.valore ?? null;
  const m = metricheDaSerie({
    serie, valore: demo.valore ?? null, base, aggiornato: demo.aggiornato ?? null,
    giornoDiOggi: demo.aggiornato ? giornoNelFuso(demo.aggiornato, FUSO) : null, primoGiornoDallaBase: false, adesso,
  });
  const posizioni = Object.values(demo.posizioni ?? {});
  const ordini = Object.values(demo.ordini_oggi ?? {}).sort((a, b) => String(b.creato).localeCompare(String(a.creato)));
  const v = dati?.strategie?.vix_premio;

  return (
    <>
      <Pannello titolo="Conto demo Alpaca" colore={coloreDi(34)} info={descrizione} etichetta={etichetta}>
        <div className="cr-riquadri">
          <Riquadro nome="Valore" valore={soldi(m.valore, valuta)} />
          <Riquadro nome="Oggi" valore={<Delta x={m.oggi} />} />
          <Riquadro nome={m.setteEtichetta} valore={<Delta x={m.sette} />} />
          <Riquadro nome="Dall'inizio" valore={<Delta x={m.dallInizio} />} sotto={giorni.length ? `dal ${giornoBreve(giorni[0])} (New York)` : null} />
          <Riquadro nome="Giorni in guadagno" valore={m.giorniTot ? `${m.giorniSu} su ${m.giorniTot}` : '—'} />
          <Riquadro nome="Contanti" valore={soldi(demo.contanti ?? null, valuta)} />
          <Riquadro nome="Borsa" valore={demo.mercato_aperto ? 'aperta' : 'chiusa'}
            sotto={demo.mercato_aperto ? `chiude ${oraNY(demo.prossima_chiusura)}` : `apre ${oraNY(demo.prossima_apertura)}`} />
        </div>
      </Pannello>

      <Pannello titolo="Regola sul VIX (prova 34)" destra={v?.ora ? oraItaliana(v.ora) : null}
        info="Decide ogni giorno di borsa verso le 15:40 di New York (21:40 in Italia): nello SPY oppure fuori.">
        {!v ? <p className="cr-nota">Nessun giro ancora: la regola decide ogni giorno di borsa verso le 15:40 di New York (21:40 in Italia).</p> : v.giorno_segnale ? (
          <div className="cr-riquadri">
            <Riquadro nome="Segnale" valore={v.acceso ? 'acceso' : 'spento'} sotto={`${v.acceso ? 'comprati SPY' : 'fuori'}, chiusure del ${giornoBreve(v.giorno_segnale)}`} />
            <Riquadro nome="VIX" valore={virgola(v.vix, 2)} sotto={v.fonte_vix ? `da ${v.fonte_vix}` : null} />
            <Riquadro nome="Premio" valore={virgola(v.premio, 1)} />
            <Riquadro nome="Quote di SPY" valore={quanti(v.quote_attuali ?? 0)} />
            {v.ordine && <Riquadro nome="Ordine a mercato" valore={`${v.ordine.lato === 'buy' ? 'compra' : 'vendi'} ${quanti(v.ordine.quantita)}`} sotto={STATO[v.ordine.stato ?? ''] ?? v.ordine.stato} />}
          </div>
        ) : <p className="cr-nota">Ultimo giro {v.giorno}: {v.nota ?? '—'}</p>}
      </Pannello>

      <Pannello titolo="Posizioni" destra={<b>{posizioni.length}</b>}>
        {posizioni.length === 0 ? <p className="cr-nota">Nessuna posizione aperta.</p> : (
          <div className="cr-scorre">
            <table className="cr-tabella">
              <thead><tr><th>Azione</th><th>Lato</th><th>Quantità</th><th>Valore</th><th>Guadagno</th></tr></thead>
              <tbody>
                {posizioni.map((p) => (
                  <tr key={p.simbolo}>
                    <td>{p.simbolo}</td><td>{p.lato === 'short' ? 'venduta' : 'comprata'}</td><td>{quanti(p.quantita)}</td>
                    <td>{soldi(p.valore ?? null, valuta)}</td><td className={segno(p.guadagno)}>{soldi(p.guadagno ?? null, valuta)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Pannello>

      <Pannello titolo="Ordini di oggi" destra={<b>{ordini.length}</b>}>
        {ordini.length === 0 ? <p className="cr-nota">Nessun ordine oggi.</p> : (
          <div className="cr-scorre">
            <table className="cr-tabella">
              <thead><tr><th>Ora</th><th>Azione</th><th>Lato</th><th>Quantità</th><th>Prezzo</th><th>Stato</th></tr></thead>
              <tbody>
                {ordini.map((o, i) => (
                  <tr key={`${o.creato}-${i}`}>
                    <td>{oraNY(o.creato)}</td><td>{o.simbolo}</td><td>{o.lato === 'sell' ? 'vendita' : 'acquisto'}</td>
                    <td>{quanti(o.eseguita ?? 0)} di {quanti(o.quantita)}</td><td>{soldi(o.prezzo_medio ?? null, valuta)}</td><td>{STATO[o.stato ?? ''] ?? o.stato}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Pannello>
      <p className="cr-nota">Fonte: {demo.fonte ?? 'Alpaca, conto demo'}. Le ore sono italiane.</p>
    </>
  );
}
