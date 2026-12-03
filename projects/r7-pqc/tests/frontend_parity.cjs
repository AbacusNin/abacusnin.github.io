/* Internal runner for scripts/verify_frontend.py. Reads synthetic cases on stdin. */
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const fixture = JSON.parse(fs.readFileSync(0, 'utf8'));
global.R7_POLICY = fixture.policy;
const app = require(path.resolve(__dirname, '..', 'web', 'app.js'));

fixture.cases.forEach((test, index) => {
  const context = `case ${index}: ${test.asset.algorithm} / ${test.asset.purpose} / ${test.engagement.profile}`;
  assert.deepEqual(app.assessAsset(test.asset, test.engagement), test.expected, context);
});

process.stdout.write(`${fixture.cases.length} exact Python/JavaScript assessment parity cases passed.\n`);
