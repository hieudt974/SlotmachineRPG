// Turns preview.html into pictures or a film with headless Chrome.
// node jokermask_film.js PREVIEW.html OUTDIR still STATE t,t,...      node jokermask_film.js PREVIEW.html OUTDIR film STATE FPS [part parts]
const { spawn } = require('child_process'), fs = require('fs'), path = require('path'), url = require('url'), os = require('os');
const [, , page, out, mode, state, arg, part = 0, parts = 1] = process.argv; fs.mkdirSync(out, { recursive: true });
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'jm_')), port = 9300 + Math.floor(Math.random() * 600);
const ch = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', '--disable-gpu', '--allow-file-access-from-files', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, url.pathToFileURL(path.resolve(page)).href + '#film'], { stdio: 'ignore' });
const wait = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  let tab; for (let i = 0; i < 80 && !tab; i++) { await wait(150); try { tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page' && x.url.includes('#film')); } catch { } }
  const ws = new WebSocket(tab.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let id = 0; const wtg = {}; ws.onmessage = m => { m = JSON.parse(m.data); if (wtg[m.id]) wtg[m.id](m); };
  const ev = async e => { const n = ++id, p = new Promise(r => wtg[n] = r); ws.send(JSON.stringify({ id: n, method: 'Runtime.evaluate', params: { expression: e, awaitPromise: true, returnByValue: true } })); const r = await p; if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700)); return r.result.result.value; };
  for (let i = 0; i < 80 && !(await ev('typeof window.ready !== "undefined"')); i++) await wait(100); await ev('window.ready');
  const save = (f, d) => fs.writeFileSync(path.join(out, f), Buffer.from(d.split(',')[1], 'base64'));
  if (mode === 'still') for (const t of arg.split(',')) save(`${state}_${t}.png`, await ev(`shot('${state}', ${t})`));
  else { const fps = +arg, n = Math.round(await ev(`STATES['${state}'].dur`) * fps); for (let i = 0; i < n; i++) if (Math.floor(i * parts / n) == part) save(`${state}_${String(i).padStart(4, '0')}.jpg`, await ev(`shot('${state}', ${i / fps}, .93)`)); }
  ws.close();
})().catch(e => { console.error(e.message); process.exitCode = 1; }).finally(async () => { ch.kill(); await wait(400); try { fs.rmSync(prof, { recursive: true, force: true }); } catch { } process.exit(); });
