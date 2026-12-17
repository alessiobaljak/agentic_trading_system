'use client';
// Pagina «Strategie» dell'area Azioni (17 dicembre 2026).

import { Fragment, useState } from 'react';
import type { CSSProperties } from 'react';
import { Info, soldi } from '../comuni';
import datiGrezzi from './strategie.json';

/**
 * La pagina «Strategie» dell'area Azioni (17 dicembre 2026): la tabella di `stock/ELENCO_PROVE.md` con tutte le prove 1-85, i
 * numeri 2016-2024, il periodo chiuso 2025-2026 dove è stato aperto, e un capitale ipotetico di 10.000 $. I dati li scrive
 * `stock/strategie_dashboard.py` in `strategie.json` (si rilancia quando la tabella cambia): la pagina non legge Firebase.
 */
interface Motivo { lettera: string; frase: string }
interface Capitale { iniziale: number; finale: number | null; profitto: number | null; dal: string | null; al: string | null }
interface Chiuso { versione: string; sharpe: number | null; annuo: number | null; discesa: number | null; giorni_guadagno: number | null; fine: string | null; file: string }
interface Prova {
  numero: number | string; nome: string; esito: string; perche: string; motivi: Motivo[]; con_numeri: boolean;
  riga_tabella: string | null; versione: string | null; sharpe: number | null; annuo: number | null; discesa: number | null;
  giorni_guadagno: number | null; giorni_n: number | null; giorni_nota: string | null;
  anni: Record<string, number | null>; chiuso: Chiuso | null; capitale: Capitale;
}
interface Dati {
  aggiornato: string; aggiornato_elenco: string; fonte: string; capitale_ipotesi: number; fine_2026: string | null;
  motivi: Motivo[]; spy: Prova; prove: Prova[];
}

const dati = datiGrezzi as unknown as Dati;
const ANNI = ['2016', '2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', '2026'];
type Filtro = 'tutte' | 'numeri' | 'non';

function colore(x: number | null | undefined): string | undefined {
  if (x == null || !Number.isFinite(x) || x === 0) return undefined;
  return x > 0 ? 'var(--giorno-su)' : 'var(--giorno-giu)';
}

function num(x: number | null | undefined, cifre = 2, segno = false): string {
  if (x == null || !Number.isFinite(x)) return '';
  const s = Math.abs(x).toFixed(cifre).replace('.', ',');
  if (x < 0) return `−${s}`;
  return segno && x > 0 ? `+${s}` : s;
}

function perc(x: number | null | undefined, cifre = 1): string {
  const s = num(x, cifre, true);
  return s ? `${s}%` : '';
}

function dollari(x: number | null | undefined): string {
  if (x == null || !Number.isFinite(x)) return '';
  return soldi(Math.round(x), '$', 0);
}

const fisso: CSSProperties = {
  position: 'sticky', left: 0, zIndex: 1, background: 'var(--bg-panel)', textAlign: 'left', whiteSpace: 'normal',
  minWidth: 150, maxWidth: 190,
};

function Riga({ p, aperta, tocca, spy = false }: { p: Prova; aperta: boolean; tocca: () => void; spy?: boolean }) {
  const lettere = p.motivi.map((m) => m.lettera).join(', ');
  const esito = spy ? 'confronto' : p.esito === 'no' ? 'bocciata' : p.motivi.some((m) => m.lettera === 'F') ? 'non misurabile' : p.esito;
  const sfondo: CSSProperties = spy ? { background: 'var(--bg-panel-2)', fontWeight: 600 } : {};
  const giorni = p.giorni_guadagno == null ? '' : `${num(p.giorni_guadagno, 1)}%`;
  return (
    <Fragment>
      <tr onClick={tocca} style={{ cursor: 'pointer', ...sfondo }} aria-expanded={aperta}>
        <td style={{ ...fisso, ...sfondo }}>
          <b>{spy ? 'SPY' : p.numero}</b> {p.nome}
        </td>
        <td style={{ textAlign: 'left' }}>{esito}{lettere ? ` · ${lettere}` : ''}</td>
        <td style={{ color: colore(p.sharpe) }}>{num(p.sharpe)}</td>
        <td style={{ color: colore(p.annuo) }}>{perc(p.annuo)}</td>
        <td style={{ color: colore(p.discesa) }}>{perc(p.discesa)}</td>
        <td>{giorni}{p.giorni_n != null ? <span className="cr-fase">{p.giorni_n.toLocaleString('it-IT')} giorni</span> : null}</td>
        {ANNI.map((a) => <td key={a} style={{ color: colore(p.anni[a]) }}>{num(p.anni[a], 1, true)}</td>)}
        <td>{dollari(p.capitale.finale)}{p.capitale.dal ? <span className="cr-fase">{p.capitale.dal}-{p.capitale.al}</span> : null}</td>
        <td style={{ color: colore(p.capitale.profitto) }}>{p.capitale.profitto == null ? '' : `${p.capitale.profitto > 0 ? '+' : ''}${dollari(p.capitale.profitto)}`}</td>
      </tr>
      {aperta ? (
        <tr style={sfondo}>
          <td colSpan={8 + ANNI.length} style={{ textAlign: 'left', whiteSpace: 'normal', lineHeight: 1.6 }}>
            <div style={{ position: 'sticky', left: 0, maxWidth: 'min(88vw, 720px)' }}>
              {p.perche ? <>Perché: {p.perche}<br /></> : null}
              {p.motivi.map((m) => <span key={m.lettera}>{m.lettera}. {m.frase}<br /></span>)}
              {p.versione ? <>Versione in tabella: {p.versione}{p.riga_tabella && p.riga_tabella !== String(p.numero) ? ` (riga ${p.riga_tabella})` : ''}<br /></> : null}
              {p.giorni_nota ? <>Giorni in guadagno: {p.giorni_nota}<br /></> : null}
              {p.chiuso ? (
                <>2025-2026 (periodo chiuso, fino al {p.chiuso.fine ?? dati.fine_2026 ?? '—'}): versione {p.chiuso.versione}
                  {p.chiuso.sharpe != null ? <> · Sharpe {num(p.chiuso.sharpe)}</> : null}
                  {p.chiuso.annuo != null ? <> · annuo {perc(p.chiuso.annuo)}</> : null}
                  {p.chiuso.discesa != null ? <> · discesa max {perc(p.chiuso.discesa)}</> : null}
                  {p.chiuso.giorni_guadagno != null ? <> · giorni in guadagno {num(p.chiuso.giorni_guadagno, 1)}%</> : null}
                  <br /><small>Fonte: {p.chiuso.file}</small><br />
                </>
              ) : spy ? null : <>2025-2026: periodo chiuso non ancora aperto per questa prova.<br /></>}
              {!p.con_numeri && !spy ? <>Nessuna serie di numeri salvata.</> : null}
            </div>
          </td>
        </tr>
      ) : null}
    </Fragment>
  );
}

export default function Strategie() {
  const [filtro, setFiltro] = useState<Filtro>('tutte');
  const [aperta, setAperta] = useState<string | null>(null);
  const prove = dati.prove.filter((p) => (filtro === 'tutte' ? true : filtro === 'numeri' ? p.con_numeri : !p.con_numeri));
  const conNumeri = dati.prove.filter((p) => p.con_numeri).length;
  const bottone = (f: Filtro, testo: string) => (
    <button type="button" onClick={() => setFiltro(f)} aria-pressed={filtro === f}
      style={{
        padding: '6px 12px', borderRadius: 999, border: '1px solid var(--border-soft)', cursor: 'pointer',
        background: filtro === f ? 'var(--serie-1)' : 'var(--bg-panel)', color: filtro === f ? '#fff' : 'var(--text)', fontSize: 13,
      }}>{testo}</button>
  );
  const tocca = (k: string) => () => setAperta((a) => (a === k ? null : k));

  return (
    <div style={{ padding: '12px 16px', display: 'grid', gap: 14, maxWidth: 1200, minWidth: 0 }}>
      <section>
        <h3 style={{ margin: '0 0 6px' }}>Le prove sulle azioni americane ({dati.prove.length})</h3>
        <p style={{ margin: 0, lineHeight: 1.5 }}>
          Per passare una strategia deve guadagnare ogni anno, avere una probabilità di almeno 0,80 che non sia fortuna e battere la
          borsa (lo SPY) con probabilità di almeno 0,80. Oggi nessuna ci riesce. Tocca una riga per i dettagli.
        </p>
      </section>

      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {bottone('tutte', `Tutte (${dati.prove.length})`)}
        {bottone('numeri', `Con numeri (${conNumeri})`)}
        {bottone('non', `Non misurabili (${dati.prove.length - conNumeri})`)}
      </div>

      <div className="cr-scorre" style={{ maxWidth: '100%' }}>
        <table className="cr-tabella" style={{ maxWidth: 'none' }}>
          <thead>
            <tr>
              <th style={{ ...fisso, zIndex: 2 }}># e cosa provava</th>
              <th style={{ textAlign: 'left' }}>Esito</th>
              <th>Sharpe</th>
              <th>Annuo</th>
              <th>Discesa max</th>
              <th>Giorni in guadagno</th>
              {ANNI.map((a) => <th key={a}>{a}{a === '2026' ? '*' : ''}</th>)}
              <th>10.000 $ diventano</th>
              <th>Profitto</th>
            </tr>
          </thead>
          <tbody>
            <Riga p={dati.spy} spy aperta={aperta === 'spy'} tocca={tocca('spy')} />
            {prove.map((p) => (
              <Riga key={String(p.numero)} p={p} aperta={aperta === String(p.numero)} tocca={tocca(String(p.numero))} />
            ))}
          </tbody>
        </table>
      </div>

      <section aria-label="legenda" style={{ lineHeight: 1.6, fontSize: 13.5 }}>
        <h3 style={{ margin: '0 0 6px' }}>Perché non passano</h3>
        {dati.motivi.map((m) => <div key={m.lettera}><b>{m.lettera}.</b> {m.frase}.</div>)}
        <h3 style={{ margin: '12px 0 6px' }}>
          Le colonne <Info etichetta="come sono calcolate">
            Per ogni prova c&apos;è la versione con lo Sharpe più alto sul 2016-2024: è la più favorevole, quindi i numeri sono più belli del
            vero. Il 2025 e il 2026 vengono dal periodo chiuso, aperto prova per prova: per le altre sono vuoti.
          </Info>
        </h3>
        <div><b>Sharpe</b>: guadagno per unità di rischio, oltre gli interessi dei soldi fermi (2016-2024). La borsa tenuta fa {num(dati.spy.sharpe)}.</div>
        <div><b>Annuo</b>: quanto è cresciuto il conto in media ogni anno, interessi compresi (2016-2024).</div>
        <div><b>Discesa max</b>: la perdita più grande dal punto più alto.</div>
        <div><b>Giorni in guadagno</b>: su quanti giorni con una posizione aperta si è guadagnato (sotto, quanti giorni sono).</div>
        <div><b>Anni</b>: guadagno o perdita del conto in quell&apos;anno, in punti percentuali; in verde i guadagni, in arancione le perdite. Vuoto = non coperto.
          {' '}*Il 2026 arriva fino al {dati.fine_2026 ?? '—'}.</div>
        <div><b>10.000 $ diventano / Profitto</b>: <i>un&apos;ipotesi di calcolo, non un conto vero</i>. 10.000 $ messi il 1° gennaio del primo
          anno coperto (al più presto il 2016) e fatti crescere con i guadagni anno per anno che ci sono; sotto, gli anni usati.</div>
        <p style={{ margin: '10px 0 0' }}><small>Fonte: {dati.fonte} (elenco aggiornato al {dati.aggiornato_elenco}; dati scritti il {dati.aggiornato}
          da stock/strategie_dashboard.py).</small></p>
      </section>
    </div>
  );
}
