'use client';

import { Area, Bar, BarChart, CartesianGrid, Cell, ComposedChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import type { ReactNode } from 'react';
import type { GiornoRisultato, Periodo, Profitto as DatiProfitto } from '../../lib/dettagli';
import { giornoBreve, pct, soldi, type DefStrategia } from '../../lib/strategie';
import { Colonna } from '../comuni/Colonna';
import { Info } from '../comuni/Info';
import { Suggerimento } from '../comuni/Suggerimento';
import { SceltaPeriodo, TabellaGiorni } from './Profitto';

/**
 * L'andamento di una strategia nel periodo scelto (30 dicembre 2026: prima erano due pannelli, «Il profitto» e «Giorno per giorno», ognuno col suo periodo):
 * sopra la curva dalla partenza del periodo, sotto il risultato di ogni giorno, sugli stessi giorni. Passando sopra si accendono tutti e due.
 */
const segno = (x: number, unita: string) => `${x >= 0 ? '+' : '−'}${soldi(Math.abs(x), unita)}`;
const cls = (x: number | null | undefined) => (x == null || Math.abs(x) < 0.00005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');
const MARGINI = { top: 8, right: 8, bottom: 0, left: 0 };
const asse = { stroke: 'var(--asse)', tick: { fill: 'var(--text-faint)', fontSize: 12 }, tickLine: false } as const;

interface Riga { giorno: string; pPct: number; p: number; guadagno: number; valore: number; partenza: boolean; inCorso: boolean; r: number | null; rPct: number | null }

export default function Andamento({ def, profitto, giorni, discesa, periodo, onPeriodo, info }: {
  def: DefStrategia;
  profitto: DatiProfitto;
  giorni: GiornoRisultato[];
  discesa: number | null;
  periodo: Periodo;
  onPeriodo: (p: Periodo) => void;
  info?: ReactNode;
}) {
  const del = Object.fromEntries(giorni.map((g) => [g.giorno, g]));
  const righe: Riga[] = profitto.punti.map((x) => ({ ...x, pPct: 100 * x.p, r: x.partenza ? null : del[x.giorno]?.r ?? null, rPct: x.partenza || !del[x.giorno] ? null : 100 * del[x.giorno].r }));
  const fine = profitto.punti[profitto.punti.length - 1];
  const chiusi = giorni.filter((g) => !g.inCorso && profitto.punti.some((p) => !p.partenza && p.giorno === g.giorno));
  const inFila = [...chiusi].sort((a, b) => b.r - a.r);
  const media = chiusi.length ? chiusi.reduce((t, g) => t + g.r, 0) / chiusi.length : null;
  const colore = def.colore;
  return (
    <section className="cr-pannello dt-andamento">
      <div className="dt-andamento-testa">
        <div>
          <div className="dt-titolo"><h2>Andamento</h2>{info && <Info etichetta="da dove si conta">{info}</Info>}</div>
          <p><b className={cls(fine.p)}>{pct(fine.p)}</b> {segno(fine.guadagno, def.unita)} {profitto.dalCapitale ? 'dalla partenza' : `dal ${giornoBreve(profitto.dal)}`}</p>
        </div>
        <SceltaPeriodo periodo={periodo} onPeriodo={onPeriodo} />
      </div>
      {righe.length < 2 ? <p className="cr-sotto">Un solo giorno registrato: la curva si disegna da domani.</p> : (
        <>
          <div style={{ height: 250 }}>
            <ResponsiveContainer>
              <ComposedChart data={righe} margin={MARGINI} syncId="andamento">
                <defs>
                  <linearGradient id="dt-sfuma" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0" stopColor={colore} stopOpacity={0.32} /><stop offset="1" stopColor={colore} stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--griglia)" vertical={false} />
                <XAxis dataKey="giorno" scale="band" hide />
                <YAxis {...asse} width={54} domain={['auto', 'auto']} tickFormatter={(v: number) => `${v.toLocaleString('it-IT', { maximumFractionDigits: 1 })}%`} />
                <ReferenceLine y={0} stroke="var(--asse)" />
                <Tooltip cursor={{ stroke: 'var(--accent)', strokeWidth: 1 }} isAnimationActive={false}
                  content={({ active, payload }) => {
                    if (!active || !payload?.length) return null;
                    const g = payload[0].payload as Riga;
                    return (
                      <Suggerimento titolo={`${giornoBreve(g.giorno)}${g.partenza ? (profitto.dalCapitale ? ', partenza' : ', inizio del periodo') : g.inCorso ? ', oggi in corso' : ''}`}
                        voci={[
                          { chiave: 'p', nome: 'in tutto', colore, forma: 'linea', valore: pct(g.p) },
                          ...(g.r == null ? [] : [{ chiave: 'r', nome: 'del giorno', colore: g.r >= 0 ? 'var(--giorno-su)' : 'var(--giorno-giu)', forma: 'quadro' as const, valore: pct(g.r) }]),
                        ]}
                        nota={`${segno(g.guadagno, def.unita)}, valore ${soldi(g.valore, def.unita)}`} />
                    );
                  }} />
                <Area dataKey="pPct" type="linear" stroke={colore} strokeWidth={2.2} fill="url(#dt-sfuma)" isAnimationActive={false}
                  activeDot={{ r: 5, stroke: 'var(--bg-panel)', strokeWidth: 2, fill: colore }}
                  dot={(x: { index: number; cx?: number; cy?: number }) => (x.index === righe.length - 1 && x.cx != null && x.cy != null
                    ? <circle key="fine" cx={x.cx} cy={x.cy} r={4} fill={colore} stroke="var(--bg-panel)" strokeWidth={2} /> : <g key={`p-${x.index}`} />)} />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
          <div style={{ height: 130 }} className="dt-giorni">
            <ResponsiveContainer>
              <BarChart data={righe} margin={MARGINI} syncId="andamento" barCategoryGap="22%">
                <CartesianGrid stroke="var(--griglia)" vertical={false} />
                <XAxis dataKey="giorno" {...asse} minTickGap={26} tickFormatter={(g: string) => giornoBreve(g)} />
                <YAxis {...asse} width={54} tickCount={3} tickFormatter={(v: number) => `${v.toLocaleString('it-IT', { maximumFractionDigits: 1 })}%`} />
                <ReferenceLine y={0} stroke="var(--asse)" />
                <Tooltip cursor={{ fill: 'var(--velo)' }} isAnimationActive={false} content={() => null} />
                <Bar dataKey="rPct" maxBarSize={26} isAnimationActive={false} shape={<Colonna />}>
                  {righe.map((g) => <Cell key={g.giorno} fill={(g.r ?? 0) >= 0 ? 'var(--giorno-su)' : 'var(--giorno-giu)'} fillOpacity={g.inCorso ? 0.5 : 1} />)}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <dl className="dt-fatti">
            <div><dt>Giorni in guadagno</dt><dd>{chiusi.length ? `${chiusi.filter((g) => g.r > 0).length} su ${chiusi.length}` : '—'}</dd></div>
            {inFila.length > 1 && <div><dt>Giorno migliore</dt><dd className={cls(inFila[0].r)}>{pct(inFila[0].r)}<small>{giornoBreve(inFila[0].giorno)}</small></dd></div>}
            {inFila.length > 1 && <div><dt>Giorno peggiore</dt><dd className={cls(inFila[inFila.length - 1].r)}>{pct(inFila[inFila.length - 1].r)}<small>{giornoBreve(inFila[inFila.length - 1].giorno)}</small></dd></div>}
            {media != null && <div><dt>In media al giorno</dt><dd className={cls(media)}>{pct(media)}</dd></div>}
            {discesa != null && <div><dt>Discesa massima<Info etichetta="che cos'è la discesa massima">La caduta più grande da un massimo, dalla partenza, sui valori di fine giorno.</Info></dt><dd>{pct(discesa)}</dd></div>}
          </dl>
          <TabellaGiorni def={def} dati={profitto} />
        </>
      )}
    </section>
  );
}
