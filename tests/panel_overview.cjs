const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const [url, width, lang] = process.argv.slice(2);
const en = lang === 'en';
const L = (es, english) => (en ? english : es);

async function check(browser) {
  const page = await browser.newPage({ viewport: { width: Number(width), height: 844 } });
  const errors = [];
  page.on('pageerror', (err) => errors.push(err.message));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(msg.text());
  });
  page.setDefaultTimeout(7500);
  await page.addInitScript((value) => localStorage.setItem('custodia.lang', value), lang);
  // Cada cadena que el panel pide traducir y no está en EN.
  const missing = new Set();
  const watch = () => page.evaluate(() => {
    if (window.missing) return;
    window.missing = [];
    Object.setPrototypeOf(EN, new Proxy({}, { get(_, key) { if (typeof key === 'string') window.missing.push(key); } }));
  });
  const collect = async () => (await page.evaluate(() => window.missing || [])).forEach((x) => missing.add(x));
  const locate = (selector) => page.locator(selector);
  const fits = async () => assert.ok(await page.evaluate(() => {
    const d = document.querySelector('dialog[open]');
    return document.documentElement.scrollWidth <= innerWidth + 1 && (!d || d.scrollWidth <= d.clientWidth + 1);
  }), 'desborda');
  const go = async (target) => {
    await page.goto(url + '/#' + target);
    await page.waitForFunction((v) => typeof S !== 'undefined' && S && view === v, target.split('/')[0]);
    await watch();
    await page.evaluate(() => refresh(true));
    await fits();
  };
  const closed = async () => {
    await page.keyboard.press('Escape');
    await page.waitForFunction(() => !document.querySelector('dialog').innerHTML);
  };
  const simulate = (caso, data = {}) => page.evaluate((x) => request('action', { action: 'simular', ...x }), { caso, ...data });

  // Los tres estados de un agente de nube, en Configuración, en el asistente y en Documentar.
  await go('gear');
  for (const [installed, session, text] of [
    [false, false, L('No instalado', 'Not installed')],
    [true, false, L('Sin sesión iniciada · ejecuta claude', 'Not signed in · run claude')],
    [true, true, L('Disponible', 'Available')],
  ]) {
    await simulate('agent', { name: 'claude', installed, session });
    await go('gear');
    const row = locate('#page dl > div').filter({ has: page.getByText('Claude Code', { exact: true }) });
    assert.equal(await row.locator('dd').innerText(), text);
    await go('folder');
    await locate('#bar [data-do=new]').click();
    const card = locate('#editor label.choice').filter({ has: page.locator('[name=agent][value=claude]') });
    assert.equal(await card.locator('input').isDisabled(), !session);
    if (!session) assert.equal(await card.locator('small').textContent(), text);
    await closed();
    await page.evaluate(() => editor('document', { id: 'x', doc: { agent: 'opencode' } }));
    const option = await locate('#editor option[value=claude]').textContent();
    assert.equal(option, 'Claude Code' + (session ? '' : ' · ' + text));
    await fits();
    await closed();
  }
  for (const installed of [false, true]) {
    await simulate('agent', { name: 'opencode', installed, session: true });
    await go('folder');
    await locate('#bar [data-do=new]').click();
    const card = locate('#editor label.choice').filter({ has: page.locator('[name=agent][value=opencode]') });
    assert.equal(await card.locator('input').isDisabled(), !installed);
    assert.equal((await card.locator('small').textContent()) === L('No instalado', 'Not installed'), !installed);
    await closed();
  }

  await controls();
  await screen();
  await notices();
  await speeds();

  await collect();
  if (en) assert.deepEqual([...missing].filter((x) => !/^(Codex|Claude Code|OpenCode|Prefill|Decode|undefined|Sin respuesta|generando|npm test|mi-proyecto|docs\/TODO.md|python3 .*|\/.*|\d+|\d+ in total|)$/.test(x)), []);
  assert.deepEqual(errors, []);

  // Cada estado ofrece su acción en Resumen, y la ficha usa la misma etiqueta.
  async function controls() {
    const [queue, resume, pause, retry, stop, again] = [L('Poner en cola', 'Add to queue'), L('Reanudar', 'Resume'), L('Pausar', 'Pause'),
      L('Reintentar', 'Retry'), L('Detener', 'Stop'), L('Volver a documentar', 'Document again')];
    const plan = ['done', 'pending'];
    for (const [state, label, sent] of [
      [{ status: 'running', tasks: plan }, pause, 'pause'], [{ status: 'queued', tasks: plan }, pause, 'pause'],
      [{ tasks: plan, begun: true }, resume, 'resume'], [{ tasks: plan }, queue, 'resume'],
      [{ tasks: plan, sessions: 3 }, resume, 'resume'], [{ tasks: plan, sessions: 3, doc: { kind: 'feature', status: 'valid' } }, queue, 'resume'],
      [{ status: 'blocked', tasks: ['blocked'] }, retry, 'resume'], [{ status: 'done', tasks: ['done'] }, null],
      [{ status: 'running', pause: true, tasks: plan }, null], [{ pause: false, stage: 'docs', doc: { status: 'draft' } }, L('Documentar', 'Document'), 'document'],
      [{ stage: 'docs', doc: { status: 'running' } }, stop, 'stopdocs'], [{ stage: 'docs', doc: { status: 'failed' } }, again, 'document'],
      [{ stage: 'docs', doc: { status: 'stopping' } }, null],
    ]) await offers('Estado', () => simulate('project', { name: 'Estado', ...state }), label, sent, JSON.stringify(state));
    await offers('Fuera', () => simulate('external', { status: 'running' }), L('Detener supervisor', 'Stop supervisor'), 'haltProject');
    await offers('Fuera', () => simulate('external', { status: 'paused' }), L('Lanzar supervisor', 'Launch supervisor'), 'launch');
    await simulate('project', { name: 'Estado', status: 'paused' });

    // Pausar y reanudar de verdad, sin salir de Resumen.
    await go('home');
    await locate('#screen').selectOption({ label: 'Manual' });
    for (const [label, status] of [[queue, 'queued'], [pause, 'paused'], [resume, 'queued'], [pause, 'paused']]) {
      await locate('.hero .buttons').getByRole('button', { name: label, exact: true }).click();
      await page.waitForFunction((x) => onScreen().name === 'Manual' && onScreen().status === x, status);
      assert.equal(await page.evaluate(() => view), 'home');
    }
    await locate('#screen').selectOption('');
    await simulate('remove', { name: 'Estado' });
  }
  async function offers(name, prepare, label, sent, about = label) {
    await prepare();
    await go('home');
    await locate('#screen').selectOption({ label: name });
    const buttons = locate('.hero .buttons button');
    const [first] = await buttons.allInnerTexts();
    assert.equal(first, label ?? L('Proyecto', 'Project'), about);
    await fits();
    if (label) {
      const bodies = [];
      await page.route('**/api/action', (route) => {
        bodies.push(route.request().postDataJSON());
        return route.fulfill({ json: { result: null } });
      });
      await buttons.first().click();
      if (sent === 'document') await locate('#editor button.primary').waitFor();
      else {
        if (sent === 'haltProject') await locate('dialog .danger').click();
        await page.waitForFunction(() => !document.querySelector('.hero button:disabled'));
        assert.deepEqual(bodies.map((x) => x.action), [sent === 'haltProject' ? 'halt' : sent], about);
      }
      await page.unroute('**/api/action');
      await page.evaluate(() => dialog.close());
    }
    const id = await page.evaluate(() => onScreen().id);
    await go('detail/' + id);
    const shown = await locate('#page > .buttons button').allInnerTexts();
    if (label) assert.equal(shown[0], label, about);
    else assert.ok(![L('Pausar', 'Pause'), L('Reanudar', 'Resume'), L('Poner en cola', 'Add to queue')].includes(shown[0]), about);
  }

  // El proyecto en pantalla: automático, fijado al actuar y elegido.
  async function screen() {
    const evil = '<img src=x onerror=alert(1)>';
    await simulate('project', { name: 'Uno', tasks: ['pending'], status: 'queued' });
    await simulate('project', { name: evil, tasks: ['pending'], status: 'queued' });
    await go('home');
    const title = () => locate('.hero h2').innerText();
    await collect();
    await page.reload();
    await locate('.hero').waitFor();
    assert.equal(await locate('#screen').inputValue(), '');
    assert.equal(await title(), 'Uno');
    await locate('.hero [data-do=pause]').click();
    await locate('.hero [data-do=resume]').waitFor();
    assert.equal(await title(), 'Uno');
    assert.equal(await page.evaluate(() => S.projects.find((p) => p.status === 'queued')?.name), evil);
    await collect();
    await page.reload();
    await locate('.hero').waitFor();
    assert.equal(await title(), evil);
    assert.equal(await locate('main img').count(), 0);
    await locate('#screen').selectOption({ label: 'Uno' });
    await collect();
    await page.reload();
    await locate('.hero').waitFor();
    assert.equal(await title(), 'Uno');
    // Con el foco en el selector, la tarjeta sigue actualizándose.
    await locate('#screen').focus();
    await simulate('project', { name: 'Uno', tasks: ['done', 'pending'], status: 'running' });
    await page.evaluate(() => refresh());
    await page.waitForFunction(() => document.querySelector('.hero .pill').classList.contains('running'));
    assert.equal(await page.evaluate(() => document.activeElement.id), 'screen');
    await simulate('remove', { name: 'Uno' });
    await page.evaluate(() => refresh());
    await page.waitForFunction((x) => document.querySelector('.hero h2').innerText === x, evil);
    assert.equal(await locate('#screen').inputValue(), '');
    assert.equal(await page.evaluate(() => localStorage.getItem('custodia.home')), null);
    await simulate('remove', { name: evil });
  }

  async function notices() {
    await go('home');
    assert.equal(await locate('.alerts').count(), 0);
    await simulate('engine', { ok: false });
    await simulate('project', { name: 'Nube', stage: 'docs', doc: { status: 'queued' } });
    await go('home');
    assert.equal(await locate('.alerts').count(), 0);
    await simulate('project', { name: 'Parado <b>x</b>', status: 'blocked', tasks: ['done', 'blocked'] });
    await simulate('project', { name: 'Nube', stage: 'docs', doc: { status: 'failed' } });
    await simulate('project', { name: 'Espera', status: 'queued', tasks: ['pending'] });
    await go('home');
    const texts = await locate('.alert').allInnerTexts();
    assert.equal(texts.length, 3);
    for (const x of [L('Motor local sin conexión', 'Local engine offline'), 'Parado <b>x</b>', L('Documentación fallida', 'Documentation failed')])
      assert.ok(texts.some((y) => y.includes(x)), x);
    assert.equal(await locate('.alert b').count(), 0);
    for (const [i, target] of [['Parado', 'detail'], [L('Motor', 'engine'), 'gear'], ['Nube', 'detail']]) {
      await go('home');
      await locate('.alert').filter({ hasText: i }).click();
      await page.waitForFunction((x) => view === x, target);
    }
    for (const name of ['Nube', 'Espera', 'Parado <b>x</b>']) await simulate('remove', { name });
    await simulate('engine', { ok: true });
  }

  async function speeds() {
    await simulate('project', { name: 'Rápido', status: 'running', tasks: ['running'] });
    const at = async (target, data) => {
      await simulate('speed', data);
      await go(target);
      await page.evaluate(() => pulse());
      await page.waitForTimeout(80);
    };
    const old = { prefill: 4200, decode: 64, fresh: { prefill: false, decode: false }, age: { prefill: 55, decode: 40 }, phase: null, streaming: false };
    await at('home', { live: { name: 'Rápido', speed: old }, now: {}, fresh: {}, age: {}, phase: null });
    const gauge = (kind) => locate('.gauge.' + kind);
    for (const [kind, value, age] of [['prefill', L('4200', '4,200'), '55 s'], ['decode', '64', '40 s']]) {
      assert.equal((await gauge(kind).locator('.val').textContent()).replace('.', ''), value);
      assert.equal(await gauge(kind).locator('.moment').textContent(), L('hace ' + age, age + ' ago'));
      assert.match(await gauge(kind).getAttribute('class'), /stale/);
      assert.match(await locate('.project-rates .rate.' + kind).innerText(), new RegExp(L('hace ' + age, age + ' ago')));
    }
    for (const [phase, texts] of [['prefill', [L('Leyendo', 'Reading'), L('hace 40 s', '40 s ago')]], ['decode', [L('hace 55 s', '55 s ago'), L('Escribiendo', 'Writing')]]]) {
      await at('home', { live: { name: 'Rápido', speed: { ...old, phase, fresh: { prefill: phase === 'prefill', decode: phase === 'decode' }, streaming: true } }, now: {}, fresh: {}, age: {}, phase });
      assert.deepEqual(await locate('.gauge .moment').allTextContents(), texts);
      assert.doesNotMatch(await gauge(phase).getAttribute('class'), /stale/);
    }
    // El tope deja un 10 % de margen, no baja con el mismo motor y se reinicia al cambiarlo.
    const highest = () => gauge('decode').locator('.hi').textContent();
    const engine = (peak) => ({ now: { decode: peak }, peak: { decode: peak }, fresh: { decode: true }, age: { decode: 0 }, phase: 'decode',
      history: [[1, null, null], [2, 900, null], [3, null, 40], [4, null, 50], [5, null, null], [6, null, 60]] });
    const reset = () => page.evaluate(() => { peaksFor = 'otro motor'; paintGauges(); });
    for (const [peak, top] of [[null, '600'], [70, '150'], [500, '600'], [700, L('1200', '1,200')], [70, L('1200', '1,200')]]) {
      await simulate('speed', { ...engine(peak) });
      if (!(await page.evaluate(() => view === 'gauge'))) await go('gauge');
      await page.evaluate(() => pulse());
      if (!peak) await reset();
      await page.waitForFunction((x) => document.querySelector('.gauge.decode .hi').textContent.replace('.', '') === x, top);
    }
    await reset();
    assert.equal(await highest(), '150');
    const path = await locate('#spark path.decode').getAttribute('d');
    assert.deepEqual([path.match(/M/g).length, path.match(/L/g).length], [2, 1]);
    assert.match(await locate('#spark path.prefill').getAttribute('d'), /^\s*M\S+ \S+h4\s*$/);
    await simulate('speed');
    await simulate('remove', { name: 'Rápido' });
  }
}

(async () => {
  const browser = await chromium.launch();
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch((err) => { console.error(err); process.exitCode = 1; });
