'use client';

import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { PERIODI, type Periodo, type Profitto as DatiProfitto, type PuntoProfitto } from '../../lib/dettagli';
import { giornoBreve, pct, soldi, type DefStrategia } from '../../lib/strategie';
import { Suggerimento } from '../comuni/Suggerimento';

/**
 * Il profitto di una strategia nel periodo scelto (il proprietario, 5 dic 2026: «su ogni strategia il grafico dei profitti posso
 * avere 7, 30, dall'inizio»): una curva sola, nel colore della strategia, in percentuale dalla partenza del periodo (0 = la
 * partenza); al tocco il giorno, la percentuale e il guadagno in soldi. Una scala sola; i numeri anche nella tabella sotto.
 */
const segno = (x: number, unita: '$' | 'USDT') => `${x >= 0 ? '+' : '−'}${soldi(Math.abs(x), unita)}`;

/** Il proprietario, 13 dicembre 2026: «io mi aspetto che con il 300% il guadagno o la perdita siano più alti»: il movimento medio delle
 * posizioni del giorno è il guadagno del conto diviso l'esposizione nominale (la leva). Stima: sul demo l'esposizione vera è un po' più bassa
 * (monete che non ci sono, ordini sotto il minimo). 300% da quando vale per ogni strategia (decisione del 7 dicembre: G1 dalla mezzanotte
 * dell'8, F5 dal lunedì 14), prima 200%; niente per gli eventi. */
function esposizione(ramo: string, giorno: string): number | null {
  const daG1 = '2026-12-08', daF5 = '2026-12-14';
  if (/^paper_come_demo\/oa/.test(ramo)) return null;                       // gli ordini in attesa: quasi sempre fermi
  if (['demo_binance', 'paper_g1', 'paper_g1n', 'paper_g11', 'paper_g1t', 'paper_g1tm'].includes(ramo)) return giorno >= daG1 ? 3 : 2;
  if (['paper_f5', 'conto_vero', 'paper_f5t', 'paper_f5tc', 'paper_f5tb', 'paper_f5tl', 'demo_binance_2'].includes(ramo)) return giorno >= daF5 ? 3 : 2;
  return null;
}

/** I pulsanti del periodo, in una riga sopra i grafici (un solo stato per la pagina: vale anche per «Giorno per giorno»). */
export function SceltaPeriodo({ periodo, onPeriodo }: { periodo: Periodo; onPeriodo: (p: Periodo) => void }) {
  return (
    <div className="cr-sottoschede cr-partenze" role="group" aria-label="periodo dei grafici">
      <span className="cr-partenze-nome">Periodo:</span>
      {PERIODI.map((x) => (
        <button key={String(x.valore)} type="button" aria-pressed={periodo === x.valore} onClick={() => onPeriodo(x.valore)}>
          {x.nome}
        </button>
      ))}
    </div>
  );
}

/** I numeri del grafico, giorno per giorno, chiusi finché non si aprono. */
export function TabellaGiorni({ def, dati }: { def: DefStrategia; dati: DatiProfitto }) {
  const righe = dati.punti;
  const conEsposizione = righe.some((r) => esposizione(def.ramo, r.giorno) != null);   // niente colonna vuota per gli eventi e le azioni
  return (
    <details>
      <summary className="cr-link">I numeri del grafico</summary>
      <div className="cr-scorre">
        <table className="cr-tabella">
          <thead>
            <tr><th>Giorno</th><th>Del giorno</th><th>In soldi, del giorno</th>
              {conEsposizione && <th>Le posizioni, del giorno (stima)</th>}
              <th>{dati.dalCapitale ? 'Dalla partenza' : "Dall'inizio del periodo"}</th><th>Valore</th></tr>
          </thead>
          <tbody>
            {/* il proprietario, 13 dicembre 2026: «non si capisce il profitto vero del giorno»: accanto a quello dalla partenza, quello
                del solo giorno (valore del giorno contro quello del giorno prima) */}
            {righe.map((r, i) => ({ r, prima: i > 0 ? righe[i - 1] : null })).reverse().map(({ r, prima }) => (
              <tr key={r.giorno}>
                {/* il proprietario, 15 dicembre 2026: «il grafico è sbagliato, la partenza è il 7 novembre»: con 7 o 30 giorni la prima
                    riga è l'inizio del periodo scelto, non la partenza del conto («Dall'inizio» parte dal capitale) */}
                <td>{giornoBreve(r.giorno)}{r.partenza ? (dati.dalCapitale ? ' (partenza)' : ' (inizio del periodo)') : r.inCorso ? ' (oggi)' : ''}</td>
                <td>{prima && prima.valore ? pct(r.valore / prima.valore - 1) : '—'}</td>
                <td>{prima ? segno(r.valore - prima.valore, def.unita) : '—'}</td>
                {conEsposizione && <td>{prima && prima.valore && esposizione(def.ramo, r.giorno)
                  ? pct((r.valore / prima.valore - 1) / (esposizione(def.ramo, r.giorno) as number)) : '—'}</td>}
                <td>{pct(r.p)} ({segno(r.guadagno, def.unita)})</td>
                <td>{soldi(r.valore, def.unita)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}

export default function Profitto({ def, dati }: { def: DefStrategia; dati: DatiProfitto }) {
  const righe = dati.punti.map((x) => ({ ...x, pPct: 100 * x.p }));
  if (righe.length < 2) {
    return <p className="cr-sotto">Un solo giorno registrato: la curva si disegna da domani.</p>;
  }
  return (
    <>
      <div className="cr-grafico" style={{ height: 220 }}>
        <ResponsiveContainer>
          <LineChart data={righe} margin={{ top: 8, right: 14, bottom: 0, left: 0 }}>
            <CartesianGrid stroke="var(--griglia)" vertical={false} />
            <XAxis dataKey="giorno" stroke="var(--asse)" tick={{ fill: 'var(--text-faint)', fontSize: 11 }} tickLine={false}
              minTickGap={24} tickFormatter={(g: string) => giornoBreve(g)} padding={{ left: 4, right: 18 }} />
            <YAxis stroke="var(--asse)" tick={{ fill: 'var(--text-faint)', fontSize: 11 }} tickLine={false} width={48}
              domain={['auto', 'auto']}
              tickFormatter={(v: number) => `${v.toLocaleString('it-IT', { maximumFractionDigits: 2 })}%`} />
            <ReferenceLine y={0} stroke="var(--asse)" />
            <Tooltip
              cursor={{ stroke: 'var(--text-faint)', strokeWidth: 1 }}
              isAnimationActive={false}
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const g = payload[0].payload as PuntoProfitto;
                return (
                  <Suggerimento
                    titolo={`${giornoBreve(g.giorno)}${g.partenza ? (dati.dalCapitale ? ' · partenza' : ' · inizio del periodo') : g.inCorso ? ' · oggi, in corso' : ''}`}
                    voci={[{ chiave: 'p', nome: def.breve, colore: def.colore, forma: 'linea', valore: pct(g.p) }]}
                    nota={`${segno(g.guadagno, def.unita)} · valore ${soldi(g.valore, def.unita)}`} />
                );
              }}
            />
            <Line dataKey="pPct" name={def.nome} type="linear" stroke={def.colore} strokeWidth={2} strokeLinecap="round"
              strokeLinejoin="round" isAnimationActive={false}
              activeDot={{ r: 5, stroke: 'var(--bg-panel)', strokeWidth: 2, fill: def.colore }}
              dot={(p: { index: number; cx?: number; cy?: number }) =>
                p.index === righe.length - 1 && p.cx != null && p.cy != null
                  ? <circle key="fine" cx={p.cx} cy={p.cy} r={4} fill={def.colore} stroke="var(--bg-panel)" strokeWidth={2} />
                  : <g key={`p-${p.index}`} />} />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <TabellaGiorni def={def} dati={dati} />
    </>
  );
}
