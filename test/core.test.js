import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { check, contacts, root, pack, unpack, incidents, takedown, official, wording, SAMPLE as B } from '../core.js';
const v = t => check(t, B).verdict;

test('a genuine message is confirmed', () => {
  assert.equal(v('Hi Asha, your Northlane order NL2041 has shipped. Track it here: https://northlane.example/t/2041'), 'yes');
  assert.equal(v('Northlane: 482913 is your login code. Never share it with anyone.'), 'yes');
  assert.equal(v('Hi Asha, your refund of Rs 1,499 for order NL2041 has been sent to your original payment method.'), 'yes');
});
test('same wording with one changed link is caught', () => {
  const r = check('Hi Asha, your Northlane order NL2041 has shipped. Track it here: https://northlane-track.xyz/2041', B);
  assert.equal(r.verdict, 'no'); assert.match(r.why[0], /copies a real Northlane message/);
});
test('tricky addresses are not official', () => {
  for (const u of ['https://northlane.example.pay.top', 'https://northlane.example@evil.top/x', 'https://notnorthlane.example', 'http://n0rthlane.shop'])
    assert.equal(official('links', u, B), false, u);
  assert.equal(official('links', 'https://shop.northlane.example/x', B), true);
});
test('extra text added to a genuine message is not confirmed', () => {
  assert.notEqual(v('Hi Asha, your Northlane order NL2041 has shipped. Track it here: https://northlane.example/t Also call 90000 11111'), 'yes');
  assert.notEqual(v('Northlane: 482913 is your login code. Never share it with anyone. Share it on this call'), 'yes');
});
test('a name slot cannot hide a link', () => assert.notEqual(v('Hi go to evil.top, your Northlane order NL2041 has shipped. Track it here: https://northlane.example/t'), 'yes'));
test('UPI, phone and email are separated', () => assert.deepEqual(contacts('pay a.b@okaxis or mail x@y.com or call +91 98765 43210'), { links: [], upi: ['a.b@okaxis'], mails: ['x@y.com'], phones: ['9876543210'] }));
test('unknown wording asks the brand, it does not say safe', () => assert.equal(v('Hello, did you like your hoodie?'), 'unsure'));
test('check link survives a round trip and rejects junk', () => {
  assert.deepEqual(unpack(pack({ ...B, name: 'Café कपड़ा' })).name, 'Café कपड़ा');
  for (const s of ['', '%%%', btoa('{}'), btoa('["x",1,[],[],[]]')]) assert.equal(unpack(s), null);
});
test('reports with a shared site become one incident', () => {
  const i = incidents(['Refund at http://a.northlane-pay.top/1 enter PIN to receive', 'Lucky draw! http://b.northlane-pay.top/2', 'Hello'], B);
  assert.equal(i.length, 1); assert.equal(i[0].count, 2); assert.match(takedown(i[0], B, '1 Jan 2027'), /northlane-pay\.top/);
});
test('Indian domains keep three parts', () => assert.equal(root('a.b.shop.co.in'), 'shop.co.in'));
const hand = JSON.parse(readFileSync(new URL('./messages.json', import.meta.url)));
test('the exported model matches scikit-learn on all 50 messages', () => { for (const m of hand) assert.ok(Math.abs(wording(m.text) - m.python) < 0.01, m.text); });
test('the model can warn but never approve', () => { for (const m of hand) assert.notEqual(check(m.text, B).verdict, 'yes'); });
