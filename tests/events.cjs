// Node 18+ and Python 3.8+. No package installation, browser or server required.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
const { execFileSync } = require('node:child_process');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const script = html.match(/<script id="queue-engine">([\s\S]*?)<\/script>/);
assert.ok(script, 'Missing inline simulation engine');
// Evaluate only the bundled model. User-supplied receipts are JSON.
const lab = vm.runInNewContext(script[1] + '\nLab', {}, {timeout: 1500});
const grid = lab.grid();
assert.deepEqual(Array.from(grid.counts), [100, 20, 78, 2]);
assert.equal(grid.rows.length, 200);
for (const [n, service, cap] of grid.rows) {
  for (const first of [true, false]) {
    const r = lab.run(n, service, cap, first);
    assert.equal(r.done + r.drops.length, n);
    assert.equal(r.log.length, n + r.done);
    assert.equal(r.log.at(-1).active, null);
    for (const [i, event] of r.log.entries()) {
      assert.ok(event.waiting.length <= cap);
      if (!i) continue;
      const prev = r.log[i-1];
      assert.ok(prev.time <= event.time);
      if (event.time === prev.time) {
        assert.equal(prev.action === '推理结束', first);
      }
    }
    const accepted = r.rows.filter(row => row.start !== null);
    for (const [i, item] of accepted.entries()) {
      assert.equal(item.start, Math.max(accepted[i-1]?.end || 0, item.ready));
      assert.equal(item.end, item.start + service);
      assert.equal(item.latency, item.end + 15 - item.feed);
    }
    assert.equal(r.p95, accepted.map(x=>x.latency).sort((x,y)=>x-y)[Math.ceil(accepted.length*0.95)-1]);
  }
}
for (const args of [[1,20,1,true],[3,-1,1,true],[3,20,9,true],[3,20,1,'true']]) {
  assert.throws(()=>lab.run(...args));
}
const text = JSON.stringify(lab.receipt());
assert.equal(lab.validate(text), 'event-js');
const altered = JSON.parse(text);
altered.rows[16][3]++;
assert.throws(()=>lab.validate(JSON.stringify(altered)), /第 17 组/);
for (const raw of ['', '[]', '{bad', ' '.repeat(65537), text.replace('{','{"format":"Q28.1",'), text.replace('Q28.1','Q28.0')]) {
  assert.throws(()=>lab.validate(raw));
}
const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'q28-lab-'));
try {
  const exe = path.join(temp, 'verify.py');
  fs.copyFileSync(path.join(root, 'verify.py'), exe);
  const windows = process.platform==='win32';
  execFileSync(windows?'py':'python3', [...(windows?['-3']:[]),'-I','-B',exe], {cwd:temp});
  const receipt = fs.readFileSync(path.join(temp,'Q28-python-01.json'),'utf8');
  assert.equal(lab.validate(receipt),'finish-py');
  assert.deepEqual(JSON.parse(receipt).rows, JSON.parse(text).rows);
  console.log('PASS: 200 paired cases, 400 event traces, Python parity, receipt validation.');
} finally {
  fs.rmSync(temp, {recursive:true, force:true});
}
