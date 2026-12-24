'use client';

import type { CSSProperties, ReactNode } from 'react';
import { Pannello, Riquadro, giornoBreve, soldi } from '../comuni';
import { giroSaltato, type DatiDemo2, type Parte, type Passato } from './datiDemo2';
import { STRATEGIE_AZIONI } from './elenco';

/**
 * I pannelli del secondo conto demo nella pagina Dettagli (18 dicembre 2026; stesso aspetto delle crypto dal 24): il conto, le strategie che ci
 * girano con posizione e prossima mossa, l'obiettivo contro lo SPY e gli ultimi ordini. I dati: datiDemo2.ts.
 */

/* ------------------------------------------------------------------ formati (virgola italiana) */
const ok = (x: number | null | undefined): x is number => x != null && Number.isFinite(x);
const migliaia = (t: string) => t.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
function cifre(x: number, n: number): string {
  const [i, d] = Math.abs(x).toFixed(n).split('.');
  return migliaia(i) + (d ? `,${d}` : '');
}
const dollari = (x: number, n = 0) => soldi(x, '$', n).replace('$-', '−$').replace('-', '−');
const dollariConSegno = (x: number, n = 2) => (Math.abs(x) < 0.005 ? soldi(0, '$', n) : `${x > 0 ? '+' : '−'}${soldi(Math.abs(x), '$', n)}`);
const conSegno = (x: number, n = 2) => `${x > 0 ? '+' : x < 0 ? '−' : ''}${cifre(x, n)}`;
const quote = (x: number) => cifre(x, 4).replace(/,?0+$/, '');
const GIORNI = ['domenica', 'lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato'];
function data(iso: string | null | undefined, conGiorno = false): string {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})/.exec(iso) : null;
  if (!m) return '';
  const t = `${Number(m[3])}/${Number(m[2])}/${m[1]}`;
  return conGiorno ? `${GIORNI[new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).getDay()]} ${t}` : t;
}
const segno = (x: number | null | undefined) => (!ok(x) || Math.abs(x) < 0.005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

/* ------------------------------------------------------------------ l'obiettivo: più dello SPY, senza scendere di più (21 dicembre 2026) */
function Obiettivo({ righe }: { righe: Passato[] }) {
  if (!righe.length) return null;
  return (
    <table className="cr-tabella">
      <thead><tr><th scope="col">Sul passato</th><th scope="col">Rende l&apos;anno</th><th scope="col">Discesa peggiore</th></tr></thead>
      <tbody>
        {righe.map((r) => (
          <tr key={r.periodo}>
            <td>{r.periodo}</td>
            <td><b className={r.rende_piu ? 'cr-su' : 'cr-giu'}>{cifre(r.annuo, 1)}%</b><small>SPY {cifre(r.spy_annuo, 1)}%</small></td>
            <td><b className={r.discesa_non_peggiore ? 'cr-su' : 'cr-giu'}>−{cifre(r.discesa, 1)}%</b><small>SPY −{cifre(r.spy_discesa, 1)}%</small></td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

const Nome = ({ numero, children }: { numero: number; children: ReactNode }) => (
  <h3>{numero} · {children}</h3>
);

/* ------------------------------------------------------------------ una parte */
function SchedaParte({ p }: { p: Parte }) {
  const colore = STRATEGIE_AZIONI.find((s) => s.tipo === 'paper' && s.numero === p.numero)?.colore ?? 'var(--text-faint)';
  return (
    <article className="cr-scheda" style={{ '--colore-scheda': colore } as CSSProperties}>
      <div className="cr-scheda-testa">
        <span className="cr-chiave" style={{ background: colore }} aria-hidden="true" />
        <Nome numero={p.numero}>{p.nome}</Nome>
        <span className={`cr-etichetta ${p.dentro ? 'si' : ''}`}>{p.dentro ? `dentro · ${p.simbolo}` : p.chiusa ? 'chiusa' : 'fuori'}</span>
      </div>
      {p.prossima.regola ? <p className="cr-descr">{p.prossima.regola[0].toUpperCase() + p.prossima.regola.slice(1)}</p> : null}

      <div className="cr-valore">
        <span className="cr-valore-num">{dollari(ok(p.valore) ? p.valore : p.partenza, 2)}</span>
        {ok(p.guadagno_pct) ? (
          <span className="cr-valore-delta"><span className={segno(p.guadagno_pct)}>{conSegno(p.guadagno_pct)}%</span> <small>dall&apos;inizio</small></span>
        ) : null}
      </div>

      <dl className="cr-numeri">
        <div><dt>Guadagno</dt><dd className={segno(p.guadagno)}>{ok(p.guadagno) ? dollariConSegno(p.guadagno) : '—'}</dd></div>
        <div><dt>Posizione</dt><dd>{p.dentro ? `${cifre(p.quote, 2)} ${p.simbolo}` : 'contanti'}</dd></div>
        <div><dt>In prestito</dt><dd>{p.dentro && p.prestito > 0 ? dollari(p.prestito) : '—'}</dd></div>
      </dl>

      <div className="cr-mossa"><span>Prossima mossa</span>{p.prossima.testo}</div>
      {p.chiusa ? null : <Obiettivo righe={p.passato} />}

      <div className="cr-righe">
        <span>
          Partita con <b>{dollari(p.partenza)}</b>
          {p.dentro && ok(p.investito) ? <> · investiti {dollari(p.investito)}</> : null}
          {p.dentro && ok(p.prezzo) ? <> · prezzo {dollari(p.prezzo, 2)}{p.prezzo_del ? ` del ${giornoBreve(p.prezzo_del.slice(0, 10))}` : ''}</> : null}
        </span>
        {p.uguale_a.length ? (
          <span>Stessi numeri {p.uguale_a.length > 1 ? 'delle' : 'della'} {p.uguale_a.join(' e ')}: finora hanno comprato lo stesso, negli stessi giorni.</span>
        ) : null}
        {p.ferma ? <span className="cr-vecchio">All&apos;ultimo giro era ferma (un dato non era arrivato): ha tenuto le sue quote.</span> : null}
      </div>
    </article>
  );
}

/** Un giro atteso che non risulta, da mostrare in cima (anche nella pagina Strategie). */
export function AvvisoGiro({ dati, adesso }: { dati: DatiDemo2; adesso: number }) {
  if (!giroSaltato(dati, adesso)) return null;
  return (
    <div className="cr-allarme" role="status" style={{ marginBottom: 10 }}>
      <span><b>Un giro manca.</b> Quello di {data(dati.prossimo_giro, true)} non risulta: i numeri sono quelli di {data(dati.ultimo_giro, true) || 'prima'}.</span>
    </div>
  );
}

export function StrategieDentro({ dati }: { dati: DatiDemo2 }) {
  return (
    <>
      <h2 className="cr-gruppo-titolo">Le strategie dentro <span>$10.000 ciascuna, a leva {dati.conto.leva}</span></h2>
      <div className="cr-griglia-larga">{dati.parti.map((p) => <SchedaParte key={p.chiave} p={p} />)}</div>
    </>
  );
}

export function ContoSecondoDemo({ dati }: { dati: DatiDemo2 }) {
  const c = dati.conto;
  return (
    <>
      <Pannello titolo="Ultimi ordini" destra={<b>{dati.ordini.length}</b>}>
        {dati.ordini.length ? (
          <div className="cr-scorre">
            <table className="cr-tabella">
              <thead><tr><th>New York</th><th>Ordine</th><th>Prezzo</th><th>Stato</th></tr></thead>
              <tbody>
                {dati.ordini.map((o, i) => (
                  <tr key={`${o.data}-${o.simbolo}-${i}`}>
                    <td>{o.data ? giornoBreve(o.data.slice(0, 10)) : '—'}{o.ora_ny ? <small>{o.ora_ny}</small> : null}</td>
                    <td><b>{o.lato}</b> {ok(o.quantita) ? quote(o.quantita) : ''} {o.simbolo}</td>
                    <td>{ok(o.prezzo) ? dollari(o.prezzo, 2) : '—'}</td>
                    <td><span className={`cr-etichetta ${o.stato === 'eseguito' ? 'si' : ''}`}>{o.stato}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <p className="cr-nota">Ancora nessun ordine: il primo parte al primo giro.</p>}
      </Pannello>

      <Pannello titolo="Il conto demo" info="Sul conto ci sono circa 100.000 $ finti: ne lavorano 10.000 per strategia, il resto non si usa. L'interesse si paga solo sul prestito delle parti messe insieme.">
        <div className="cr-riquadri">
          {ok(c.valore) ? <Riquadro nome="Conto intero" valore={dollari(c.valore)} /> : null}
          {ok(c.contanti) ? <Riquadro nome="Contanti nel conto" valore={dollari(c.contanti)} /> : null}
          <Riquadro nome="In prestito" valore={dollari(c.debito_parti)} sotto={c.debito_parti > 0 ? `interessi ${dollari(c.interessi_al_giorno, 2)} al giorno` : null} />
          <Riquadro nome={dati.ultimo_giro ? 'Ultimo giro' : 'Primo giro'} valore={giornoBreve((dati.ultimo_giro ?? dati.prossimo_giro).slice(0, 10))}
            sotto={dati.ultimo_giro ? `prossimo ${giornoBreve(dati.prossimo_giro.slice(0, 10))}` : null} />
        </div>
      </Pannello>

      {c.passato.length ? (
        <Pannello titolo="Il passato contro la borsa" destra={`a leva ${c.leva}`}
          info="L'obiettivo: rendere più dello SPY senza scendere di più. In verde dove il passato lo rispetta. Una strategia chiusa, quando ha venduto tutto, esce dal totale: il suo risultato resta nella sua scheda.">
          <Obiettivo righe={c.passato} />
        </Pannello>
      ) : null}
    </>
  );
}
