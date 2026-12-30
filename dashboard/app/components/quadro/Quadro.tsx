'use client';

import { useMemo, useState } from 'react';
import { pct, soldi, type Giorni } from '../../lib/conti';
import { ETICHETTE_TIPO, type TipoScheda } from '../comuni/SchedaBase';
import Ruota from './Ruota';

/**
 * Il quadro in cima alla pagina Strategie (30 dicembre 2026, il proprietario: «qualcosa di più professionale tipo Jarvis ma senza perdere nessuno dei
 * dettagli»): a sinistra la ruota di oggi, a destra la classifica di tutte le strategie, che si ordina toccando una colonna. Passare su uno spicchio
 * accende la riga, e viceversa. Il resto di ogni strategia sta in Dettagli. Uguale per crypto e azioni: cambiano solo le voci.
 */
export interface VoceQuadro {
  chiave: string;
  nome: string;
  breve: string;
  colore: string;
  tipo: TipoScheda;
  link: string | null;
  unita: string;
  valore: number | null;
  oggi: number | null;
  sette: number | null;
  inizio: number | null;
  /** l'ultima colonna: giorni in guadagno per le crypto, punti contro la borsa per le azioni */
  ultima: { numero: number | null; testo: string; segno?: boolean };
  serie: Giorni;
}
type Colonna = 'valore' | 'oggi' | 'sette' | 'inizio' | 'ultima';

function Curvina({ serie, colore }: { serie: Giorni; colore: string }) {
  const v = Object.keys(serie).sort().slice(-30).map((g) => serie[g]);
  if (v.length < 2) return <span className="q-curva-vuota">—</span>;
  const [min, max] = [Math.min(...v), Math.max(...v)];
  const y = (n: number) => 22 - ((n - min) / (max - min || 1)) * 18;
  const x = (i: number) => 2 + (i / (v.length - 1)) * 92;
  return (
    <svg className="q-curva" viewBox="0 0 98 26" aria-hidden="true">
      <line x1="2" x2="94" y1={y(v[0])} y2={y(v[0])} className="q-curva-base" />
      <polyline points={v.map((n, i) => `${x(i).toFixed(1)},${y(n).toFixed(1)}`).join(' ')} style={{ stroke: colore }} />
      <circle cx={x(v.length - 1)} cy={y(v[v.length - 1])} r="2.6" style={{ fill: colore }} />
    </svg>
  );
}

const cls = (x: number | null) => (x == null || Math.abs(x) < 0.00005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

export default function Quadro({ voci, nomeOggi, nomeUltima, quando, eta, soglia = 900, nota }: {
  voci: VoceQuadro[];
  /** il nome della colonna del giorno: «Oggi» o «Ultimo giorno» */
  nomeOggi: string;
  nomeUltima: string;
  quando: string;
  eta: number | null;
  soglia?: number;
  nota?: string;
}) {
  const [acceso, setAcceso] = useState<string | null>(null);
  const [ordine, setOrdine] = useState<{ di: Colonna; giu: boolean }>({ di: 'oggi', giu: true });
  const colonne: { id: Colonna; nome: string; cls?: string }[] = [
    { id: 'valore', nome: 'Valore', cls: 'q-largo' }, { id: 'oggi', nome: nomeOggi }, { id: 'sette', nome: '7 giorni' }, { id: 'inizio', nome: "Dall'inizio" },
    { id: 'ultima', nome: nomeUltima, cls: 'q-largo' },
  ];
  // il valore si ordina in rapporto alla partenza: 1.000 USDT e 10.000 dollari non si confrontano
  const righe = useMemo(() => {
    const n = (v: VoceQuadro) => (ordine.di === 'valore' ? v.inizio : ordine.di === 'ultima' ? v.ultima.numero : v[ordine.di]);
    return [...voci].sort((a, b) => {
      const [x, y] = [n(a), n(b)];
      if (x == null || y == null) return x == null ? (y == null ? 0 : 1) : -1;
      return ordine.giu ? y - x : x - y;
    });
  }, [voci, ordine]);

  return (
    <section className="cr-pannello q-quadro" aria-label="tutte le strategie in un colpo d'occhio">
      <Ruota voci={voci} acceso={acceso} onAcceso={setAcceso} quando={quando} eta={eta} soglia={soglia} />
      <div className="q-classifica">
        <table>
          <thead>
            <tr>
              <th scope="col">Strategia</th>
              <th scope="col" className="q-largo q-c-curva">30 giorni</th>
              {colonne.map((c) => (
                <th key={c.id} scope="col" className={c.cls} aria-sort={ordine.di === c.id ? (ordine.giu ? 'descending' : 'ascending') : undefined}>
                  <button type="button" onClick={() => setOrdine((o) => ({ di: c.id, giu: o.di === c.id ? !o.giu : true }))}>
                    {c.nome}<i aria-hidden="true">{ordine.di === c.id ? (ordine.giu ? '▾' : '▴') : ''}</i>
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {righe.map((v) => (
              <tr key={v.chiave} className={acceso === v.chiave ? 'acceso' : undefined} onMouseEnter={() => setAcceso(v.chiave)} onMouseLeave={() => setAcceso(null)}
                onClick={() => { if (v.link) window.location.hash = v.link.slice(1); }}>
                <th scope="row">
                  <span className="cr-chiave" style={{ background: v.colore }} aria-hidden="true" />
                  {v.link ? <a href={v.link} title={v.nome}>{v.breve}</a> : v.breve}
                  {v.tipo !== 'paper' && <small>{v.tipo === 'demo' ? 'ordini veri' : ETICHETTE_TIPO[v.tipo]}</small>}
                </th>
                <td className="q-largo q-c-curva"><Curvina serie={v.serie} colore={v.colore} /></td>
                <td className="q-largo">{soldi(v.valore, v.unita, 0)}</td>
                <td className={cls(v.oggi)}>{pct(v.oggi)}</td>
                <td className={cls(v.sette)}>{pct(v.sette)}</td>
                <td className={cls(v.inizio)}>{pct(v.inizio)}</td>
                <td className={`q-largo ${v.ultima.segno ? cls(v.ultima.numero) ?? '' : ''}`}>{v.ultima.testo}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {nota && <p className="cr-sotto q-nota">{nota}</p>}
      </div>
    </section>
  );
}
