// Signet engine. Pure functions, no network. It never opens a link.
import { BIAS, TERMS } from './model.js';

const TWO = new Set(['co.in', 'gov.in', 'org.in', 'net.in', 'bank.in', 'fin.in', 'co.uk', 'com.au']);
const URL_RE = /(?:https?:\/\/)?(?:[a-z0-9-]+\.)+[a-z]{2,}(?::\d+)?(?:\/[^\s]*)?/gi;
const UPI_RE = /\b[a-z0-9._-]{2,}@[a-z]{2,}\b(?!\.[a-z])/gi;
const MAIL_RE = /\b[a-z0-9._%+-]+@(?:[a-z0-9-]+\.)+[a-z]{2,}\b/gi;
const TEL_RE = /(?:\+?91[\s-]?)?\b[6-9]\d{4}[\s-]?\d{5}\b|\b1800[\s-]?\d{3}[\s-]?\d{3,4}\b/g;

export const host = u => u.replace(/^https?:\/\//i, '').split(/[/?#]/)[0].split('@').pop().split(':')[0].toLowerCase();
export const root = h => { const p = h.split('.'); return p.slice(TWO.has(p.slice(-2).join('.')) ? -3 : -2).join('.'); };
const tel = s => s.replace(/\D/g, '').replace(/^91(?=\d{10}$)/, '');

/** Pull out everything in a message that could take a customer somewhere or take their money. */
export function contacts(text) {
  const mails = text.match(MAIL_RE) || [], rest = mails.reduce((t, m) => t.replace(m, ' '), text);
  const upi = rest.match(UPI_RE) || [], rest2 = upi.reduce((t, m) => t.replace(m, ' '), rest);
  const links = (rest2.match(URL_RE) || []).map(u => u.replace(/[.,)!?]+$/, '')).filter(u => /^https?:|\//i.test(u) || /\.(com|in|org|net|co|shop|store|xyz|top|app|io|live|site|online|click|info|me|ly|example)$/i.test(host(u)));
  const rest3 = links.reduce((t, m) => t.replace(m, ' '), rest2);
  return { links, upi: upi.map(s => s.toLowerCase()), mails: mails.map(s => s.toLowerCase()), phones: (rest3.match(TEL_RE) || []).map(tel) };
}

export function official(kind, value, b) {
  const own = b.domains.map(d => d.toLowerCase());
  if (kind === 'links') { const h = host(value); return own.some(d => h === d || h.endsWith('.' + d)); }
  if (kind === 'mails') { const h = value.split('@')[1]; return own.some(d => h === d || h.endsWith('.' + d)); }
  if (kind === 'upi') return b.upi.map(s => s.toLowerCase()).includes(value);
  return b.phones.map(tel).includes(value);
}

const SLOT = { link: '\\S+', amount: '(?:rs\\.?|₹|inr)?\\s?[\\d,.]+', code: '[a-z0-9-]{3,12}', date: '.{3,24}?' };
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const tidy = s => s.normalize('NFKC').replace(/[\u200B-\u200D\uFEFF]/g, '').replace(/\s+/g, ' ').trim();
/** "Hi {name}, order {code} shipped" becomes an exact pattern. Anything outside the slots must match. */
export const pattern = t => new RegExp('^' + tidy(t).split(/(\{\w+\})/).map(p => { const m = p.match(/^\{(\w+)\}$/); return m ? `(?:${SLOT[m[1].toLowerCase()] ?? "[^\\n.!?:/]{1,40}?"})` : esc(p).replace(/ /g, '\\s+'); }).join('') + '$', 'i');

const grams = s => { const t = ' ' + tidy(s).toLowerCase().replace(/\S*(?:https?:|\/)\S*|\{\w+\}|[\d₹,]+/g, ' ').replace(/\s+/g, ' ') + ' ', g = new Set(); for (let i = 0; i < t.length - 2; i++) g.add(t.slice(i, i + 3)); return g; };
export const alike = (a, b) => { const x = grams(a), y = grams(b); let n = 0; for (const g of x) if (y.has(g)) n++; return x.size + y.size ? 2 * n / (x.size + y.size) : 0; };

/** What scammers ask for, in English and Hinglish. */
export const TRICKS = [
  [/pin.{0,40}(receive|credit|refund|cashback|milega)|(receive|credit|refund|cashback|paise).{0,60}(enter|dal\w*|dijiye).{0,20}pin/i, 'It asks for a UPI PIN to receive money. A PIN is only ever used to pay.'],
  [/(share|send|tell|forward|bata\w*|bhej\w*|confirm|enter).{0,30}\b(otp|cvv|pin|password|digit code)\b|\botp\b.{0,20}(bata|bhej|share kar)/i, 'It asks for a secret code.'],
  [/any ?desk|team ?viewer|quick ?support|rust ?desk|screen ?shar|share (your )?screen/i, 'It asks to control or see your phone.'],
  [/\bapk\b|\.apk\b/i, 'It asks you to install an app from outside the store.'],
  [/(pay|deposit|transfer|send|jama).{0,40}(processing|registration|clearance|customs|gst|refundable|security|redeliver\w*|delivery) ?(fee|charge|amount|deposit)?/i, 'It asks for a payment before giving you something.'],
  [/\b(won|winner|lucky draw|lottery|selected for)\b/i, 'It says you won something.'],
  [/(account|order|parcel|kyc|number|sim).{0,40}(block\w*|suspend\w*|cancel\w*|expire\w*|band)/i, 'It threatens to block or cancel something.'],
];
const SAFE_TALK = /(do not|don't|never|not)\s+(share|tell|send|ask)[^.!]{0,60}/gi;
export const tricks = text => { const t = text.replace(SAFE_TALK, ' '); return TRICKS.filter(([re]) => re.test(t)).map(x => x[1]); };

/** Logistic regression over word pairs (TF-IDF). A second opinion on wording only: it can add caution, never approval. */
export function wording(text) {
  const w = text.toLowerCase().match(/[\p{L}\p{N}\p{M}_]{2,}/gu) || [], tf = new Map();
  w.forEach((a, i) => { for (const k of i ? [a, w[i - 1] + ' ' + a] : [a]) if (Object.hasOwn(TERMS, k)) tf.set(k, (tf.get(k) || 0) + 1); });
  let dot = 0, sq = 0; for (const [k, n] of tf) { const x = (1 + Math.log(n)) * TERMS[k][0]; dot += x * TERMS[k][1]; sq += x * x; }
  return 1 / (1 + Math.exp(-(BIAS + (sq ? dot / Math.sqrt(sq) : 0))));
}

const LABEL = { links: 'link', upi: 'UPI ID', mails: 'email address', phones: 'phone number' };
/** yes: matches a message the brand sends, and every contact is the brand's. no: it cannot be from the brand. unsure: the brand should confirm. */
export function check(text, brand) {
  text = tidy(text);
  const c = contacts(text), bad = [], good = [];
  for (const k of Object.keys(LABEL)) for (const v of c[k]) (official(k, v, brand) ? good : bad).push({ kind: LABEL[k], value: v });
  const exact = brand.messages.findIndex(m => pattern(m).test(text));
  const near = brand.messages.map((m, i) => [alike(m, text), i]).sort((a, b) => b[0] - a[0])[0];
  const asks = exact >= 0 ? [] : tricks(text);
  const why = bad.map(b => `The ${b.kind} ${b.value} does not belong to ${brand.name}.`).concat(asks);
  if (bad.length && near && near[0] > 0.7) why.unshift(`The wording copies a real ${brand.name} message, with the ${bad[0].kind} changed.`);
  if (bad.length || asks.length) return { verdict: 'no', why, bad };
  if (exact >= 0) return { verdict: 'yes', why: [`The wording matches a message ${brand.name} sends.`, ...good.map(g => `The ${g.kind} ${g.value} belongs to ${brand.name}.`)], bad };
  return { verdict: 'unsure', why: [`${brand.name} has not listed this wording.`, ...(good.length ? [`The ${good[0].kind} does belong to ${brand.name}.`] : ['It has no link, number or payment ID to check.']), ...(wording(text) > 0.5 ? ['The wording is close to scam messages we have studied. Be careful.'] : [])], bad };
}

/** The brand's public details travel inside the check link, so no server or account is needed. */
export const pack = b => btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify([b.name, b.domains, b.upi, b.phones, b.messages, b.help, b.faq || ''])))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export function unpack(s) {
  try {
    const a = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0))));
    const list = x => Array.isArray(x) && x.every(v => typeof v === 'string');
    if (typeof a[0] !== 'string' || !a[0] || ![a[1], a[2], a[3], a[4]].every(list)) return null;
    return { name: a[0], domains: a[1], upi: a[2], phones: a[3], messages: a[4], help: typeof a[5] === 'string' ? a[5] : '', faq: typeof a[6] === 'string' ? a[6].slice(0, 3000) : '' };
  } catch { return null; }
}

/** Turn many customer reports into a short list of incidents, joined by any shared contact. */
export function incidents(reports, brand) {
  const g = [];
  for (const text of reports) {
    const r = check(text, brand); if (r.verdict !== 'no') continue;
    const keys = r.bad.map(b => b.kind === 'link' ? 'site ' + root(host(b.value)) : b.kind + ' ' + b.value);
    const hits = g.filter(x => keys.some(k => x.keys.has(k)) || alike(x.example, text) > 0.75);
    const into = hits[0] || (g.push({ keys: new Set(), count: 0, example: text }), g.at(-1));
    for (const h of hits.slice(1)) { h.keys.forEach(k => into.keys.add(k)); into.count += h.count; g.splice(g.indexOf(h), 1); }
    keys.forEach(k => into.keys.add(k)); into.count++;
  }
  return g.map(x => ({ count: x.count, example: x.example, targets: [...x.keys] })).sort((a, b) => b.count - a.count);
}
export const takedown = (i, b, date) => `Subject: Fraud report: impersonation of ${b.name}\n\nDate: ${date}\n\nTo the abuse team,\n\nMessages using the name ${b.name} are directing our customers to:\n${i.targets.map(t => '- ' + t).join('\n') || '- (no link or number in the message)'}\n\nThese do not belong to us. Our only official websites are: ${b.domains.join(', ')}.\n\n${i.count} customer ${i.count === 1 ? 'report has' : 'reports have'} reached us so far. Example message:\n"${i.example}"\n\nPlease suspend the service and keep the account records for law enforcement.\n\nRegards,\n${b.name}\n${b.help}`;

export const SAMPLE = { name: 'Northlane', domains: ['northlane.example'], upi: ['northlane@okbank'], phones: ['98765 00000'], help: 'help@northlane.example',
  messages: ['Hi {name}, your Northlane order {code} has shipped. Track it here: {link}', 'Northlane: {code} is your login code. Never share it with anyone.', 'Hi {name}, your refund of {amount} for order {code} has been sent to your original payment method.', 'Your Northlane order {code} arrives by {date}. Questions? Call 98765 00000'] };
