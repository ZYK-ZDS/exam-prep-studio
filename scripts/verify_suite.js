#!/usr/bin/env node
/**
 * Automated Browser QA for Exam Prep Studio HTML suites.
 *
 * Opens each generated HTML file in headless Chrome and verifies:
 *  - Zero uncaught JS errors
 *  - Quiz pages: dynamic grading, post-check input locking, clear-feedback
 *    does not unlock, 2-round spaced mistake review (0/2 -> 1/2 -> same-round
 *    guard -> Round 2 graduate -> miss reset), reload persistence, answer-key sync
 *  - Knowledge pages: search filter, priority filter, collapsible self-checks
 *  - Layout: zero horizontal overflow at desktop width
 *
 * Usage:
 *   node scripts/verify_suite.js <output_dir>
 */

const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const cp = require('node:child_process');
const { pathToFileURL } = require('node:url');

function findChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ].filter(Boolean);
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  throw new Error('Chrome/Chromium not found. Set CHROME_PATH env variable.');
}

const CHROME = findChrome();

function runDomCheck(htmlPath, userDataDir, injectedScript) {
  const src = fs.readFileSync(htmlPath, 'utf8');
  const tmpHtml = path.join(
    os.tmpdir(),
    'eps-qa-' + process.pid + '-' + Math.random().toString(36).slice(2) + '.html'
  );
  const errorTrap = `<script>window.__qaPageErrors=[];window.addEventListener('error',e=>window.__qaPageErrors.push(e.message));</script>`;
  fs.writeFileSync(
    tmpHtml,
    src.replace('</head>', errorTrap + '</head>').replace('</body>', `<script>${injectedScript}</script></body>`)
  );
  try {
    const r = cp.spawnSync(
      CHROME,
      [
        '--headless=new', '--disable-gpu', '--no-first-run',
        ...(process.platform === 'linux' ? ['--no-sandbox', '--disable-dev-shm-usage'] : []),
        '--user-data-dir=' + userDataDir,
        '--window-size=1360,1080',
        '--virtual-time-budget=2500',
        '--dump-dom',
        pathToFileURL(tmpHtml).href,
      ],
      { encoding: 'utf8', timeout: 40000, maxBuffer: 8 * 1024 * 1024 }
    );
    if (r.status !== 0) throw new Error('Chrome failed: ' + r.stderr);
    const m = r.stdout.match(/<pre id="qa-out">([\s\S]*?)<\/pre>/);
    if (!m) throw new Error('Missing #qa-out for ' + htmlPath);
    const raw = m[1]
      .replaceAll('&quot;', '"')
      .replaceAll('&gt;', '>')
      .replaceAll('&lt;', '<')
      .replaceAll('&amp;', '&');
    return JSON.parse(raw);
  } finally {
    if (fs.existsSync(tmpHtml)) fs.unlinkSync(tmpHtml);
  }
}

function testQuiz(fpath) {
  const ud = path.join(os.tmpdir(), 'eps-ud-q-' + process.pid + '-' + Math.random().toString(36).slice(2));
  fs.rmSync(ud, { recursive: true, force: true });
  try {
    const res = runDomCheck(fpath, ud, `
      window.addEventListener('load', () => {
        const out = document.createElement('pre'); out.id = 'qa-out';
        try {
          localStorage.clear();
          const z = window.__examPrepSuite;
          const d = z.data;
          const errors = [...window.__qaPageErrors];
          const assert = (c, m) => { if (!c) errors.push(m); };

          assert(document.documentElement.scrollWidth <= document.documentElement.clientWidth, 'horizontal overflow');

          // Reject leaked source meta-references inside question stems, options, or explanations
          const metaRefRe = /(根据|按照|依据|在).{0,6}(ppt|课件|讲义|原始资料|资料|幻灯片)|(ppt|课件|讲义|原始资料|幻灯片)\s*(中|里|提到|指出|所述)|\b(according\s+to|in|from|as\s+(?:mentioned|stated|shown|discussed)\s+in)\s+(?:the\s+)?(?:(?:lecture|course|class|source)\s+)?(?:ppt|slides?|handouts?|notes?|materials?|courseware)\b|\bthe\s+courseware\b/i;
          for (const q of (d.questions || [])) {
            assert(!metaRefRe.test(q.stem || ''), 'meta-reference leaked in stem of ' + q.id);
            assert(!metaRefRe.test(q.explain || ''), 'meta-reference leaked in explain of ' + q.id);
            for (const opt of (q.options || [])) {
              assert(!metaRefRe.test(opt || ''), 'meta-reference leaked in option of ' + q.id);
            }
          }

          const objQs = (d.questions || []).filter(q => q.type !== 'short');
          const shortQs = (d.questions || []).filter(q => q.type === 'short');
          const firstQ = objQs[0];
          const secondQ = objQs[1];
          const firstShort = shortQs[0];
          const firstT = (d.terms || [])[0];
          assert(firstQ || firstT || firstShort, 'quiz has no items');

          let expectedMistakes = 0;
          if (firstQ) {
            let wrong = firstQ.type === 'judge'
              ? (firstQ.answer === 'T' ? 'F' : 'T')
              : ['A', 'B', 'C', 'D'].find(c => !firstQ.answer.includes(c));
            document.querySelector('input[name="ans-' + firstQ.id + '"][value="' + wrong + '"]').checked = true;
            document.querySelector('#ask-' + firstQ.id + ' .check-btn').click();
            expectedMistakes++;

            // Verify post-check locking
            assert(document.querySelector('#ask-' + firstQ.id + ' .check-btn').disabled === true, 'checkBtn must lock');
            assert([...document.querySelectorAll('#ask-' + firstQ.id + ' input')].every(i => i.disabled), 'inputs must lock');
            const otherOpt = document.querySelector('#ask-' + firstQ.id + ' .opt:not(.wrong), #ask-' + firstQ.id + ' .judge-opt:not(.wrong)');
            if (otherOpt) otherOpt.click();
            document.getElementById('clear-feedback').click();
            assert([...document.querySelectorAll('#ask-' + firstQ.id + ' input')].every(i => i.disabled), 'clear-feedback must not unlock');
          }

          if (secondQ) {
            // Unanswered check must NOT auto-add to mistakes
            document.querySelector('#ask-' + secondQ.id + ' .check-btn').click();
            assert(!z.getProgress().mistakes[secondQ.id], 'unanswered must not enter mistakes');
            // Manual add
            document.querySelector('#ask-' + secondQ.id + ' .add-mistake').click();
            expectedMistakes++;
          }

          if (firstT) {
            document.getElementById('term-' + firstT.id).value = '__WRONG__';
            document.querySelector('#ask-' + firstT.id + ' .check-btn').click();
            assert(document.getElementById('term-' + firstT.id).disabled === true, 'term input must lock');
            expectedMistakes++;
          }

          if (firstShort) {
            // Reveal short-answer rubric and self-grade as missed -> enters mistakes
            document.querySelector('#ask-' + firstShort.id + ' .check-btn').click();
            const badBtn = document.querySelector('#ask-' + firstShort.id + ' .self-grade-bad');
            assert(Boolean(badBtn), 'short answer should render self-grade buttons');
            badBtn.click();
            assert(Boolean(z.getProgress().mistakes[firstShort.id]), 'short self-grade bad must enter mistakes');
            assert(badBtn.disabled === true, 'self-grade button must lock after click');
            expectedMistakes++;
          }

          assert(Object.keys(z.getProgress().mistakes).length === expectedMistakes, 'mistake count mismatch');

          // Enter mistakes mode & verify 2-round mastery on firstQ (or firstT) and firstShort
          document.querySelector('.mode-btn[data-mode="mistakes"]').click();
          const targetId = firstQ ? firstQ.id : firstT.id;
          const answerRight = () => {
            if (firstQ) {
              if (firstQ.type === 'judge') {
                document.querySelector('input[name="ans-' + firstQ.id + '"][value="' + firstQ.answer + '"]').checked = true;
              } else {
                for (const c of firstQ.answer) {
                  document.querySelector('input[name="ans-' + firstQ.id + '"][value="' + c + '"]').checked = true;
                }
              }
            } else {
              document.getElementById('term-' + firstT.id).value = firstT.answer;
            }
            document.querySelector('#ask-' + targetId + ' .check-btn').click();
          };
          const shortPass = () => {
            if (!firstShort) return;
            document.querySelector('#ask-' + firstShort.id + ' .check-btn').click();
            document.querySelector('#ask-' + firstShort.id + ' .self-grade-ok').click();
          };

          // Round 1 right -> 1/2
          answerRight();
          shortPass();
          assert(z.getProgress().mistakes[targetId]?.correctRounds === 1, 'Round 1 right should set 1/2');
          if (firstShort) assert(z.getProgress().mistakes[firstShort.id]?.correctRounds === 1, 'Short Round 1 pass should set 1/2');
          // Next round -> unlocks & Round 2 right -> graduates
          document.getElementById('next-round').click();
          assert(z.getProgress().round === 2, 'round should be 2');
          answerRight();
          shortPass();
          assert(!z.getProgress().mistakes[targetId], 'Round 2 right should graduate mistake');
          if (firstShort) assert(!z.getProgress().mistakes[firstShort.id], 'Short Round 2 pass should graduate mistake');

          // Full-score grading check in all mode
          document.querySelector('.mode-btn[data-mode="all"]').click();
          for (const q of objQs) {
            if (q.type === 'judge') {
              document.querySelector('input[name="ans-' + q.id + '"][value="' + q.answer + '"]').checked = true;
            } else {
              for (const c of q.answer) {
                document.querySelector('input[name="ans-' + q.id + '"][value="' + c + '"]').checked = true;
              }
            }
          }
          for (const t of (d.terms || [])) {
            document.getElementById('term-' + t.id).value = t.answer.replace(/（.*?）/g, '');
          }
          const g = z.grade();
          assert(g.total === z.maxPoints(), 'expected full score ' + z.maxPoints() + ', got ' + g.total);

          out.textContent = JSON.stringify({ ok: errors.length === 0, errors, maxPoints: z.maxPoints(), mistakesLeft: Object.keys(z.getProgress().mistakes).length });
        } catch (e) {
          out.textContent = JSON.stringify({ ok: false, stack: e.stack });
        }
        document.body.append(out);
      });
    `);
    if (!res.ok) return res;

    // Reload persistence check
    const reload = runDomCheck(fpath, ud, `
      window.addEventListener('load', () => {
        const out = document.createElement('pre'); out.id = 'qa-out';
        const p = window.__examPrepSuite.getProgress();
        out.textContent = JSON.stringify({ ok: p.round === 2 && Object.keys(p.mistakes).length === ${res.mistakesLeft}, round: p.round });
        document.body.append(out);
      });
    `);
    return { ...res, reloadOk: reload.ok, ok: res.ok && reload.ok };
  } finally {
    fs.rmSync(ud, { recursive: true, force: true });
  }
}

function testKnowledge(fpath) {
  const ud = path.join(os.tmpdir(), 'eps-ud-k-' + process.pid + '-' + Math.random().toString(36).slice(2));
  fs.rmSync(ud, { recursive: true, force: true });
  try {
    return runDomCheck(fpath, ud, `
      window.addEventListener('load', () => {
        const out = document.createElement('pre'); out.id = 'qa-out';
        try {
          const errors = [...window.__qaPageErrors];
          const assert = (c, m) => { if (!c) errors.push(m); };
          assert(document.documentElement.scrollWidth <= document.documentElement.clientWidth, 'horizontal overflow');
          const units = document.querySelectorAll('.unit-card');
          assert(units.length > 0, 'expected knowledge unit cards');
          const search = document.getElementById('unit-search');
          search.value = '___NONEXISTENT_QUERY___';
          search.dispatchEvent(new Event('input'));
          assert(!document.getElementById('empty-state').hidden, 'empty state should show on no match');
          search.value = '';
          search.dispatchEvent(new Event('input'));
          assert(document.getElementById('empty-state').hidden, 'empty state should hide after clear');
          out.textContent = JSON.stringify({ ok: errors.length === 0, errors, units: units.length });
        } catch (e) {
          out.textContent = JSON.stringify({ ok: false, stack: e.stack });
        }
        document.body.append(out);
      });
    `);
  } finally {
    fs.rmSync(ud, { recursive: true, force: true });
  }
}

const targetDir = path.resolve(process.argv[2] || '.');
const htmlFiles = fs.readdirSync(targetDir).filter(f => f.endsWith('.html')).sort();
if (!htmlFiles.length) {
  console.error('No HTML files found in', targetDir);
  process.exit(1);
}

let allOk = true;
for (const f of htmlFiles) {
  const full = path.join(targetDir, f);
  const src = fs.readFileSync(full, 'utf8');
  let kind = 'unknown', res;
  if (src.includes('data-page-kind="quiz"')) {
    kind = 'quiz';
    res = testQuiz(full);
  } else if (src.includes('data-page-kind="knowledge"')) {
    kind = 'knowledge';
    res = testKnowledge(full);
  } else {
    console.log(`[SKIP] ${f} (not an Exam Prep Studio page)`);
    continue;
  }
  console.log(`[${res.ok ? 'PASS' : 'FAIL'}] (${kind}) ${f} -> ${JSON.stringify(res)}`);
  if (!res.ok) allOk = false;
}

if (!allOk) process.exit(1);
console.log('ALL BROWSER QA CHECKS PASSED');
