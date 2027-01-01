// Genuine messages, and five kinds of attack made from them. Sample brand only.
import { readFileSync } from 'node:fs';
import { check, wording, SAMPLE as B } from '../core.js';
const names = ['Asha', 'Rahul Verma', 'Meena', 'Imran', 'Joy'], fill = (t, i) => t.replace('{name}', names[i % 5]).replaceAll('{code}', 'NL' + (2000 + i)).replace('{amount}', 'Rs ' + (500 + i * 7)).replace('{date}', (1 + i % 28) + ' January').replace('{link}', 'https://northlane.example/t/' + i);
const real = B.messages.flatMap(m => Array.from({ length: 25 }, (_, i) => fill(m, i)));
const host = ['northlane-track.xyz', 'northlane.example.pay.top', 'n0rthlane.shop', 'bit.ly/n0rth', 'northlane.co-support.in'];
const attacks = {
  'changed link': real.filter(t => t.includes('https')).map((t, i) => t.replace(/https:\S+/, 'https://' + host[i % 5] + '/x')),
  'changed phone': real.filter(t => t.includes('98765')).map((t, i) => t.replace('98765 00000', '90000 ' + (10000 + i))),
  'added payment request': real.map((t, i) => t + ' Pay Rs 25 to northlane.care' + i + '@okpay'),
  'code theft': real.map(t => 'Northlane support: please share the OTP we sent. ' + t),
  'new wording, no contact': Array.from({ length: 20 }, (_, i) => `${names[i % 5]}, Northlane office here. Reply to this message about your order NL${i}.`),
};
const pc = (l, want) => `${l.filter(t => want.includes(check(t, B).verdict)).length}/${l.length}`;
console.log('genuine confirmed      ', pc(real, ['yes']));
for (const [k, l] of Object.entries(attacks)) console.log(k.padEnd(24), 'flagged no', pc(l, ['no']).padEnd(9), 'wrongly confirmed', pc(l, ['yes']));
const hand = JSON.parse(readFileSync(new URL('./messages.json', import.meta.url))), hit = (s, f) => hand.filter(m => m.scam === s && f(m.text)).length;
console.log(`wording model alone, 50 handwritten messages: ${hit(true, t => wording(t) > 0.5)}/25 scams, ${hit(false, t => wording(t) > 0.5)}/25 false alarms`);
