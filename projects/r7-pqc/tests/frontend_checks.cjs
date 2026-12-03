/* Run directly with node tests/frontend_checks.cjs, or use verify_frontend.py. */
'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const root = path.resolve(__dirname, '..');
global.R7_POLICY = JSON.parse(fs.readFileSync(path.join(root, 'policy', 'policy.json'), 'utf8'));
const app = require(path.join(root, 'web', 'app.js'));
const checks = [];

function check(name, fn) {
  fn();
  checks.push(name);
  process.stdout.write(`PASS ${name}\n`);
}

function fixture() {
  const document = app.newDocument();
  document.engagement.id = 'eng-frontend-test';
  document.engagement.quantum_horizon_years = 10;
  const asset = app.newAsset({
    id: 'asset-frontend-test', name: 'Synthetic test observation',
    algorithm: 'RSA', purpose: 'key_establishment',
    evidence_type: 'observed', evidence_ref: 'TEST-EVIDENCE-001',
    confidentiality_years: 8, migration_years: 2,
  });
  document.assets.push(asset);
  return {document, asset};
}

check('new engagement satisfies the interchange schema', () => {
  assert.deepEqual(app.validateDocument(app.newDocument()), []);
});

check('an explicit confidentiality horizon produces first-wave planning', () => {
  const {document, asset} = fixture();
  const result = app.assessAsset(asset, document.engagement);
  assert.equal(result.priority, 'P1');
  assert.equal(result.horizon_flag, true);
});

check('missing evidence overrides a recognized algorithm', () => {
  const {document, asset} = fixture();
  assert.equal(app.assessAsset({...asset, evidence_ref: ''}, document.engagement).category, 'unknown');
});

check('algorithm matching rejects an unrelated substring', () => {
  const {document, asset} = fixture();
  assert.equal(app.assessAsset({...asset, algorithm: 'someRSAthing'}, document.engagement).category, 'unknown');
});

check('blank scenario inputs remain undetermined', () => {
  const {document, asset} = fixture();
  assert.equal(app.assessAsset({...asset, confidentiality_years: null}, document.engagement).horizon_flag, null);
});

check('AES-128 remains a symmetric review rather than an automatic break', () => {
  const {document, asset} = fixture();
  const result = app.assessAsset({...asset, algorithm: 'AES-128', purpose: 'data_encryption'}, document.engagement);
  assert.equal(result.category, 'symmetric_review');
  assert(result.reasons.includes('AES-128 is not inherently broken merely because AES-256 exists.'));
});

check('unknown extension fields survive JSON round trips', () => {
  const {document} = fixture();
  document.extension = {custom: 'preserved', value: 0, nested: ['example', null]};
  assert.deepEqual(app.parseDocument(JSON.stringify(document)).extension, document.extension);
});

check('duplicate JSON properties are rejected', () => {
  assert.throws(() => app.parseDocument('{"schema_version":"1.0","schema_version":"1.0"}'), /Duplicate JSON property/);
});

check('JSON numeric overflow is rejected', () => {
  assert.throws(() => app.parseDocument('{"n":1e309}'), /non-finite/);
});

check('absent dependency references are rejected', () => {
  const {document, asset} = fixture();
  asset.depends_on = ['missing-asset'];
  assert(app.validateDocument(document).some(error => error.includes('depends_on references an absent asset')));
});

check('self dependencies are rejected', () => {
  const {document, asset} = fixture();
  asset.depends_on = [asset.id];
  assert(app.validateDocument(document).some(error => error.includes('depends_on must not reference itself')));
});

check('CSV export quotes cells and neutralizes spreadsheet formulas', () => {
  assert.equal(app.safeCsv('=HYPERLINK("x")'), '"\'=HYPERLINK(""x"")"');
  assert.equal(app.safeCsv('  @SUM(A1)'), '"\'  @SUM(A1)"');
});

process.stdout.write(`\n${checks.length} targeted frontend checks passed.\n`);
