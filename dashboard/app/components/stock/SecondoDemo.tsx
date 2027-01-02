'use client';

import { Pannello, Riquadro, giornoBreve, soldi } from '../comuni';
import { giroSaltato, type DatiDemo2, type Parte, type Passato } from './datiDemo2';

/**
 * I pannelli delle strategie che girano sul secondo conto demo (18 dicembre 2026). Dal 31 dicembre ogni strategia ha la sua pagina (il proprietario: «dobbiamo
 * avere una scheda per strategia»): qui la posizione, la prossima mossa e il passato di una; gli ordini del conto stanno una volta sola, nel confronto.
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

/* ------------------------------------------------------------------ una strategia */
/** Posizione, prossima mossa e passato contro la borsa di una strategia del secondo conto (`numero`). */
export function StrategieDentro({ dati, numero }: { dati: DatiDemo2; numero: number }) {
  const p: Parte | undefined = dati.parti.find((x) => x.numero === numero);
  if (!p) return null;
  return (
    <div className="dt-due">
      <Pannello titolo="Posizione e prossima mossa" destra={p.dentro ? `dentro · ${p.simbolo}` : p.fondo ? `fuori · soldi in ${p.fondo.simbolo}` : 'in contanti'}>
        <div className="cr-riquadri">
          <Riquadro nome="Posizione" valore={p.dentro ? `${cifre(p.quote, 2)} ${p.simbolo}` : p.fondo ? `${cifre(p.fondo.quote, 2)} ${p.fondo.simbolo}` : 'contanti'}
            sotto={p.dentro && ok(p.investito) ? `vale ${dollari(p.investito)}` : !p.dentro && p.fondo ? `vale ${dollari(p.fondo.valore)}, rende come i titoli di Stato a 3 mesi` : null} />
          <Riquadro nome="In prestito" valore={p.dentro && p.prestito > 0 ? dollari(p.prestito) : '—'} />
        </div>
        <div className="cr-mossa" style={{ marginTop: 10 }}><span>Prossima mossa</span>{p.prossima.testo}</div>
        {p.ferma ? <p className="cr-nota cr-vecchio">All&apos;ultimo giro era ferma (un dato non era arrivato): ha tenuto le sue quote.</p> : null}
      </Pannello>
      {p.passato.length ? (
        <Pannello titolo="Il passato contro la borsa" destra={`a leva ${dati.conto.leva}`} info="L'obiettivo: rendere più dello SPY senza scendere di più. In verde dove il passato lo rispetta.">
          <Obiettivo righe={p.passato} />
        </Pannello>
      ) : null}
    </div>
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

/** Il conto Alpaca su cui girano queste strategie: è uno solo, e comprano lo stesso fondo, quindi l'ordine è la somma. */
export function ContoSecondoDemo({ dati }: { dati: DatiDemo2 }) {
  const c = dati.conto;
  return (
    <>
      <Pannello titolo="Gli ordini sul conto demo" destra={<b>{dati.ordini.length}</b>}
        info="Le strategie del secondo demo stanno sullo stesso conto Alpaca e comprano lo stesso fondo: l'ordine al giorno è uno solo, la somma. I soldi e i risultati di ognuna sono separati.">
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

      <Pannello titolo="Il conto demo" info="Sul conto ci sono circa 100.000 $ finti: ne lavorano 10.000 per strategia, il resto non si usa.">
        <div className="cr-riquadri">
          {ok(c.valore) ? <Riquadro nome="Conto intero" valore={dollari(c.valore)} /> : null}
          {ok(c.contanti) ? <Riquadro nome="Contanti nel conto" valore={dollari(c.contanti)} /> : null}
          <Riquadro nome="In prestito" valore={dollari(c.debito_parti)} sotto={c.debito_parti > 0 ? `interessi ${dollari(c.interessi_al_giorno, 2)} al giorno` : null} />
          <Riquadro nome={dati.ultimo_giro ? 'Ultimo giro' : 'Primo giro'} valore={giornoBreve((dati.ultimo_giro ?? dati.prossimo_giro).slice(0, 10))}
            sotto={dati.ultimo_giro ? `prossimo ${giornoBreve(dati.prossimo_giro.slice(0, 10))}` : null} />
        </div>
      </Pannello>

    </>
  );
}
