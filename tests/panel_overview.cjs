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
  await plan();
  await steady();
  await reports();
  await days();
  await settingsPage();
  await details();
  await look();

  await collect();
  if (en) assert.deepEqual([...missing].filter((x) => !/^(T\d+ · \w+|Codex|Claude Code|OpenCode|Prefill|Decode|undefined|Sin respuesta|No se pudo|generando|npm test|mi-proyecto|docs\/TODO.md|python3 .*|\/.*|\d+|\d+ in total|)$/.test(x)), []);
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
    await offers('Fuera', () => simulate('external', { status: 'done' }), null);
    assert.ok((await locate('#page > .buttons button').allInnerTexts()).includes(L('Lanzar supervisor', 'Launch supervisor')));
    await simulate('project', { name: 'Estado', status: 'paused' });

    // Pausar y reanudar de verdad, sin salir de Resumen.
    await go('home');
    await locate('#screen').selectOption({ label: 'Manual' });
    for (const [label, status] of [[queue, 'queued'], [pause, 'paused'], [resume, 'queued'], [pause, 'paused']]) {
      await locate('.hero .buttons').getByRole('button', { name: label, exact: true }).click();
      await page.waitForFunction((x) => onScreen().name === 'Manual' && onScreen().status === x, status);
      assert.equal(await page.evaluate(() => view), 'home');
    }
    // Una acción rechazada avisa y devuelve el foco a su botón.
    await page.route('**/api/action', (route) => route.fulfill({ status: 400, json: { error: 'No se pudo' } }));
    await locate('.hero [data-do=resume]').focus();
    await page.keyboard.press('Enter');
    await page.waitForFunction(() => document.querySelector('#toast').textContent === 'No se pudo');
    await page.waitForFunction(() => document.activeElement.dataset.do === 'resume');
    await page.unroute('**/api/action');
    assert.match(errors.splice(0).join(), /^Failed to load resource[^,]*$/);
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
    await simulate('project', { name: 'Ampliado', status: 'blocked', stage: 'docs', doc: { status: 'running' }, tasks: ['blocked'] });
    await go('home');
    const texts = await locate('.alert').allInnerTexts();
    assert.equal(texts.length, 4);
    assert.ok(texts.some((x) => x.includes('Ampliado')));
    for (const x of [L('Motor local sin conexión', 'Local engine offline'), 'Parado <b>x</b>', L('Documentación fallida', 'Documentation failed')])
      assert.ok(texts.some((y) => y.includes(x)), x);
    assert.equal(await locate('.alert b').count(), 0);
    for (const [i, target] of [['Parado', 'detail'], [L('Motor', 'engine'), 'gear'], ['Nube', 'detail']]) {
      await go('home');
      await locate('.alert').filter({ hasText: i }).click();
      await page.waitForFunction((x) => view === x, target);
    }
    for (const name of ['Nube', 'Espera', 'Ampliado', 'Parado <b>x</b>']) await simulate('remove', { name });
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
    // Una fase recién empezada conserva la cifra anterior: se indica la fase y también la antigüedad.
    await at('home', { live: { name: 'Rápido', speed: { ...old, phase: 'prefill', streaming: true } }, now: {}, fresh: {}, age: {}, phase: 'prefill' });
    assert.deepEqual(await locate('.gauge .activity').allTextContents(), [L('Leyendo', 'Reading'), '']);
    assert.deepEqual(await locate('.gauge .moment').allTextContents(), [L('hace 55 s', '55 s ago'), L('hace 40 s', '40 s ago')]);
    assert.match(await gauge('prefill').locator('svg').getAttribute('aria-label'), new RegExp(L('Leyendo · hace 55 s', 'Reading · 55 s ago')));
    assert.match(await locate('.project-rates .rate.prefill').innerText(), new RegExp(L('hace 55 s', '55 s ago')));
    for (const [phase, now, ages] of [['prefill', [L('Leyendo', 'Reading'), ''], ['', L('hace 40 s', '40 s ago')]], ['decode', ['', L('Escribiendo', 'Writing')], [L('hace 55 s', '55 s ago'), '']]]) {
      await at('home', { live: { name: 'Rápido', speed: { ...old, phase, fresh: { prefill: phase === 'prefill', decode: phase === 'decode' }, streaming: true } }, now: {}, fresh: {}, age: {}, phase });
      assert.deepEqual(await locate('.gauge .activity').allTextContents(), now);
      assert.deepEqual(await locate('.gauge .moment').allTextContents(), ages);
      assert.doesNotMatch(await gauge(phase).getAttribute('class'), /stale/);
    }
    // El tope deja un 10 % de margen, no baja con el mismo motor y se reinicia al cambiarlo.
    const highest = () => gauge('decode').locator('.hi').textContent();
    const engine = (peak) => ({ now: { decode: peak }, peak: { decode: peak }, fresh: { decode: true }, age: { decode: 0 }, phase: 'decode',
      history: [[1, null, null], [2, 900, null], [3, null, 40], [4, null, 50], [5, null, null], [6, null, 60]] });
    for (const [peak, top] of [[null, '600'], [70, '150'], [500, '600'], [700, L('1200', '1,200')], [70, L('1200', '1,200')]]) {
      await simulate('speed', { ...engine(peak) });
      if (!(await page.evaluate(() => view === 'gauge'))) await go('gauge');
      await page.evaluate(() => pulse());
      await page.waitForFunction((x) => document.querySelector('.gauge.decode .hi').textContent.replace('.', '') === x, top);
    }
    // Al cambiar de motor, la escala no hereda el pico anterior aunque el panel ya conozca la configuración nueva.
    await page.evaluate(() => { S.config.model = 'local/otro'; paintGauges(); });
    await simulate('speed', { ...engine(70), target: '8001 local/otro' });
    await page.evaluate(() => pulse());
    await page.waitForFunction(() => document.querySelector('.gauge.decode .hi').textContent === '150');
    assert.equal(await highest(), '150');
    // Actividad de otra aplicación: hay medida viva y no se conoce la fase.
    await simulate('speed', { ...engine(70), target: '8001 local/otro', phase: null });
    await page.evaluate(() => pulse());
    await page.waitForFunction((x) => document.querySelector('#meter-source').textContent === x, L('Midiendo ahora', 'Measuring now'));
    const path = await locate('#spark path.decode').getAttribute('d');
    assert.deepEqual([path.match(/M/g).length, path.match(/L/g).length], [2, 1]);
    assert.match(await locate('#spark path.prefill').getAttribute('d'), /^\s*M\S+ \S+h4\s*$/);
    await simulate('speed');
    await simulate('remove', { name: 'Rápido' });
  }

  async function open(name) {
    await go('home');
    await go('detail/' + await page.evaluate((x) => S.projects.find((p) => p.name === x).id, name));
  }
  function rows(group) {
    return locate(`#plan ${group} .job:not([hidden])`);
  }

  // Un plan largo empieza por lo que está en marcha y termina con lo aprobado, que se puede plegar.
  async function plan() {
    for (const stones of [false, true]) {
      await simulate('plan', { name: 'Largo', stones, done: 100 });
      await open('Largo');
      assert.match(await locate('#plan .job:not([hidden])').first().innerText(), /T101/);
      assert.equal(await rows('[data-group=current]').count(), 2);
      assert.equal(await rows('[data-group=pending]').count(), 40);
      assert.equal(await rows('.approved[open]').count(), 100);
      assert.deepEqual(await locate('#plan .tabs b').allInnerTexts(), ['225', '124', '100', '1']);
      if (stones) assert.deepEqual(await locate('#plan [data-milestone]').evaluateAll((all) => all.map((x) => [x.dataset.milestone, x.hidden])),
        [['M1', false], ['M2', false], ['none', true], ['audit', true]]);
      assert.match(await locate('#rest').innerText(), /\(83\)/);
      // Pulsar Todas recién abierta la ficha retira el límite aunque ya sea el filtro activo.
      await locate('#plan [data-do=filter][data-id=""]').click();
      assert.equal(await rows('').count(), 225);
      assert.ok(await locate('#rest').isHidden());
      await go('home');
      await open('Largo');
      await locate('#rest').click();
      assert.equal(await rows('[data-group=pending]').count(), 123);
      assert.ok(await locate('#rest').isHidden());
      assert.match(await page.evaluate(() => document.activeElement.dataset.task), /^T1\d\d$/);
      await locate('#search').fill('tárea 50 ');
      assert.deepEqual(await rows('').evaluateAll((all) => all.map((x) => x.dataset.task)), ['T050']);
      assert.ok(await rows('.approved[open]').first().isVisible());
      await locate('#search').fill('t103');
      assert.equal(await rows('').count(), 1);
      await locate('#search').fill('nada');
      assert.ok(await locate('#nohits').isVisible());
      await locate('#search').fill('');
      assert.ok(await locate('#nohits').isHidden());
      for (const [id, count] of [['done', 100], ['blocked', 1], ['pending', 41], ['', 225]]) {
        await locate(`#plan [data-do=filter][data-id="${id}"]`).click();
        assert.equal(await locate('#plan .tabs [aria-pressed=true]').getAttribute('data-id'), id);
        assert.equal(await locate('#plan .job').evaluateAll((all) => all.filter((x) => x.checkVisibility()).length), count);
        assert.equal(await locate('#rest').isVisible(), id === 'pending');
      }
      await fits();
    }
  }

  // Un refresco cambia la vista y conserva desplegables, foco, texto y cursor.
  async function steady() {
    await open('Largo');
    const fold = (key) => locate(`details[data-key="${key}"]`);
    const states = () => page.evaluate(() => ['done-M1', 'assumptions', 'request'].map((k) => document.querySelector(`details[data-key="${k}"]`).open));
    assert.deepEqual(await states(), [true, true, false]);
    await fold('done-M1').locator('summary').click();
    await fold('assumptions').locator('summary').click();
    await locate('[data-do=session]').focus();
    const advance = async (done) => {
      await simulate('plan', { name: 'Largo', stones: true, done });
      await page.evaluate(() => refresh());
      await page.waitForFunction((x) => document.querySelector('#plan .tabs [data-id=done] b').textContent === String(x), done);
    };
    await advance(101);
    assert.deepEqual(await states(), [false, false, false]);
    assert.equal(await page.evaluate(() => document.activeElement.dataset.do), 'session');
    await fold('done-M1').locator('summary').focus();
    await advance(102);
    assert.equal(await page.evaluate(() => document.activeElement.parentElement.dataset.key), 'done-M1');
    // Si la tarea enfocada se aprueba, el foco va al desplegable cerrado que la recoge.
    await locate('#plan .job[data-task=T103]').focus();
    await advance(103);
    assert.equal(await page.evaluate(() => document.activeElement.parentElement.dataset.key), 'done-M1');
    await fold('done-M1').locator('summary').click();
    await locate('#search').fill('tarea 11');
    await locate('#search').evaluate((x) => x.setSelectionRange(3, 5));
    await advance(104);
    assert.deepEqual(await page.evaluate(() => [document.activeElement.id, document.activeElement.value, document.activeElement.selectionStart, document.activeElement.selectionEnd]),
      ['search', 'tarea 11', 3, 5]);
    assert.equal(await rows('').count(), 11);
    // Una composición de texto aplaza la vista hasta que termina.
    await locate('#search').dispatchEvent('compositionstart');
    await simulate('plan', { name: 'Largo', stones: true, done: 105 });
    await page.evaluate(() => refresh());
    assert.equal(await locate('#plan .tabs [data-id=done] b').innerText(), '104');
    await locate('#search').dispatchEvent('compositionend');
    await page.evaluate(() => refresh());
    assert.equal(await locate('#plan .tabs [data-id=done] b').innerText(), '105');
    await locate('#search').fill('');
    assert.deepEqual(await states(), [true, false, false]);
    await open('Manual');
    assert.equal(await locate('#search').inputValue(), '');
  }

  async function reports() {
    await simulate('measures', { name: 'Medido', inference: { requests: 2, cached: 10, prefill: { count: 2, total: 8400, peak: 5200, tokens: 8400, ms: 2000 },
      decode: { count: 2, total: 120, peak: 71, tokens: 640, ms: 10000 } } });
    await simulate('project', { name: 'Sin datos', status: 'running', tasks: ['pending'] });
    await go('gauge');
    const line = locate('.report').filter({ hasText: 'Medido' });
    const head = await line.locator('summary').innerText();
    for (const x of [L('4.200', '4,200'), '64', L('8.912.000', '8,912,000'), '2 h 37 min']) assert.ok(head.replace(/\s+/g, ' ').includes(x), x + ' en ' + head);
    assert.ok(await line.locator('.report-data').isHidden());
    await line.locator('summary').click();
    assert.match(await line.locator('.report-data').innerText(), new RegExp(L('5\\.200', '5,200')));
    await page.evaluate(() => refresh());
    assert.ok(await line.locator('.report-data').isVisible());
    const none = locate('.report').filter({ hasText: 'Sin datos' });
    assert.equal(await none.locator('.hint').innerText(), L('Sin mediciones', 'No measurements'));
    assert.ok(!(await none.innerText()).includes('—'));
    // Las cifras largas no se salen de su columna.
    assert.ok(await line.locator('summary > span').evaluateAll((all) => all.every((x) => x.scrollWidth <= x.clientWidth + 1 || !x.clientWidth)));
    assert.equal(await none.locator('summary').count(), 0);
    assert.ok(await none.evaluate((x) => {
      const [pill, hint] = [x.querySelector('.pill'), x.querySelector('.hint')].map((y) => y.getBoundingClientRect());
      return pill.right <= hint.left || pill.bottom <= hint.top;
    }), 'la píldora tapa el texto');
    await fits();
    for (const name of ['Medido', 'Sin datos']) await simulate('remove', { name });
  }

  async function days() {
    await simulate('events', { name: 'Ayuda', events: [['run', 'Primero', 1], ['error', 'Roto', 1], ['run', 'Segundo', 0]] });
    await simulate('events', { name: 'Otro', events: [['error', 'Ajeno', 0]] });
    await go('pulse');
    await locate('#only').selectOption({ label: 'Ayuda' });
    const shown = () => locate('.day').evaluateAll((all) => all.map((x) => [x.querySelector('h3').textContent, ...[...x.querySelectorAll('.event strong')].map((y) => y.textContent)]));
    const [today, yesterday] = [L('Hoy', 'Today'), L('Ayer', 'Yesterday')];
    assert.deepEqual(await shown(), [[today, 'Segundo'], [yesterday, 'Primero', 'Roto']]);
    // Un evento nuevo no mueve el foco a otro.
    await locate('.event').filter({ hasText: 'Primero' }).focus();
    await simulate('events', { name: 'Ayuda', events: [['run', 'Primero', 1], ['error', 'Roto', 1], ['run', 'Segundo', 0], ['run', 'Tercero', 0]], keep: true });
    await page.evaluate(() => refresh());
    assert.equal(await locate('.event').count(), 4);
    assert.match(await page.evaluate(() => document.activeElement.textContent), /Primero/);
    await locate('[data-do=filter][data-id=error]').click();
    assert.deepEqual(await shown(), [[yesterday, 'Roto']]);
    await page.evaluate(() => refresh());
    assert.deepEqual(await shown(), [[yesterday, 'Roto']]);
    await locate('#only').selectOption('');
    assert.deepEqual(await shown(), [[today, 'Ajeno'], [yesterday, 'Roto']]);
    await fits();
    // Los eventos anteriores se piden de 200 en 200. Un refresco no los recoge y un cambio de vista empieza de nuevo.
    const many = Array.from({ length: 1000 }, (_, i) => [i % 2 ? 'run' : 'error', 'Evento ' + i, i / 100]);
    await simulate('events', { name: 'Ayuda', events: many });
    await go('home');
    await go('pulse');
    const more = locate('[data-do=older]'), count = () => locate('.event').count();
    await locate('#only').selectOption({ label: 'Ayuda' });
    for (const total of [200, 400, 600, 800, 1000]) {
      const last = total === 1000;
      assert.equal(await count(), total);
      assert.equal(await more.count(), last ? 0 : 1);
      await page.evaluate(() => refresh());
      assert.equal(await count(), total);
      await fits();
      if (last) break;
      assert.equal(await more.innerText(), L('Mostrar más', 'Show more'));
      await more.click();
      assert.equal(await page.evaluate(() => document.activeElement.querySelector('strong').textContent), 'Evento ' + total);
    }
    await locate('[data-do=filter][data-id=error]').click();
    assert.equal(await count(), 200);
    await more.click();
    assert.equal(await count(), 400);
    // Pulsar el filtro activo no recoge la lista.
    await locate('[data-do=filter][data-id=error]').click();
    assert.equal(await count(), 400);
    await locate('#only').selectOption('');
    assert.equal(await count(), 200);
    await more.click();
    assert.equal(await count(), 400);
    await go('home');
    assert.equal(await more.count(), 0);
    await go('pulse');
    assert.equal(await count(), 200);
  }

  async function settingsPage() {
    await simulate('agent', { name: 'codex', installed: false, session: false });
    await simulate('models', { levels: ['medium'] });
    await go('gear');
    const names = await locate('.checks dt > span').allInnerTexts();
    assert.equal(new Set(names).size, names.length);
    assert.deepEqual(names.slice(0, 3), ['Claude Code', 'Codex', 'OpenCode']);
    assert.ok((await locate('.checks').first().innerText()).includes(L('Instálalo y pulsa Comprobar.', 'Install it and click Check.')));
    assert.ok(await locate('#unsaved').isHidden());
    await locate('#settings [name=after_block]').selectOption('stop');
    assert.ok(await locate('#unsaved').isVisible());
    assert.ok(await page.evaluate(() => {
      scrollTo(0, 0);
      const box = document.querySelector('.savebar').getBoundingClientRect();
      return box.bottom <= innerHeight + 1 && box.top >= 0;
    }), 'la barra de guardado no se ve');
    // Mientras hay cambios, un refresco no toca el formulario. Descartar los retira.
    await page.evaluate(() => { document.activeElement.blur(); return refresh(); });
    assert.equal(await locate('#settings [name=after_block]').inputValue(), 'stop');
    // Tampoco se pierden al cambiar el tema o el idioma, ni el nivel propio de otro modelo.
    await locate('[data-do=usemodel]').click();
    await locate('#settings [name=reasoning_effort]').selectOption('medium');
    await simulate('engine', { ok: false });
    await page.evaluate(() => refresh());
    for (const [button, times] of [['theme', 3], ['lang', 2]]) for (let i = 0; i < times; i += 1) {
      await page.evaluate((x) => document.querySelector(`[data-do=${x}]`).click(), button);
      assert.equal(await locate('#settings [name=after_block]').inputValue(), 'stop');
      assert.equal(await locate('#settings [name=model]').inputValue(), 'local/otro');
      assert.equal(await locate('#settings [name=reasoning_effort]').inputValue(), 'medium');
      assert.ok(await locate('#unsaved').isVisible());
    }
    await simulate('engine', { ok: true });
    await locate('[data-do=undo]').click();
    assert.equal(await locate('#settings [name=after_block]').inputValue(), 'next');
    assert.ok(await locate('#unsaved').isHidden());
    // Al guardar se ve lo que ha aceptado el servidor.
    const endpoint = await locate('#settings [name=endpoint]').inputValue();
    await locate('#settings [name=endpoint]').fill(endpoint + '/');
    await locate('#settings button.primary').click();
    await locate('#unsaved').waitFor({ state: 'hidden' });
    await page.waitForFunction((x) => document.querySelector('#settings [name=endpoint]').value === x, endpoint, { timeout: 600 });
    await simulate('models', { levels: null });
    await simulate('engine', { ok: true });
    if (width > 745) for (const [a, b] of await locate('.formrow').evaluateAll((all) => all.map((x) => [...x.querySelectorAll('input,select')].map((y) => Math.round(y.getBoundingClientRect().top))))) assert.equal(a, b);
    await fits();
  }

  // El resto de los hallazgos de la auditoría: navegación, cifras, Resumen y Cola.
  async function details() {
    await open('Largo');
    assert.equal(await locate('#bar .link').evaluate((x) => x.firstElementChild.tagName), 'svg');
    assert.match(await locate('#plan .heading b').innerText(), /^\d+ \/ 225 · \d+([.,]\d)? ?%$/);
    assert.equal(await page.evaluate(() => percentage(99.99)), L('99,9 %', '99.9 %'));
    assert.equal(await locate('#side [aria-current=page]').getAttribute('href'), '#folder');
    if (width > 960) {
      const heights = new Set();
      for (const view of ['home', 'queue']) {
        await go(view);
        for (const x of await locate('#side a:not(.brand)').evaluateAll((all) => all.map((a) => a.querySelector('b') ? 0 : Math.round(a.offsetHeight)))) heights.add(x);
        assert.ok(await locate('#side a[href="#queue"]').evaluate((x) => x.scrollWidth <= x.clientWidth && x.offsetHeight < 50));
      }
      assert.equal(heights.size, 2);
    }
    await go('home');
    assert.equal(await locate('.engine dl > div').count(), 4);
    assert.equal(await locate('.engine [data-do=gear]').count(), 1);
    assert.match(await locate('.local').textContent(), new RegExp(L('Conectado', 'Connected')));
    await collect();
    await page.reload();
    await locate('.hero').waitFor();
    await page.keyboard.press('Tab');
    assert.equal(await page.evaluate(() => document.activeElement.id), 'skip');
    assert.equal(await locate('#skip').innerText(), L('Saltar al contenido', 'Skip to content'));
    await page.keyboard.press('Enter');
    assert.deepEqual(await page.evaluate(() => [document.activeElement.tagName, view]), ['MAIN', 'home']);
    if (width <= 960) {
      assert.equal(await locate('#bar .menu').getAttribute('aria-label'), L('Menú', 'Menu'));
      assert.ok(await locate('#side').isHidden());
      await locate('#bar .menu').click();
      await locate('#side a').first().waitFor();
      await page.keyboard.press('Escape');
      await locate('#side').waitFor({ state: 'hidden' });
    }
    await simulate('speed', { live: { name: 'Largo', speed: { prefill: 4200, decode: 64, fresh: { decode: true }, age: { prefill: 9, decode: 0 }, phase: 'decode' } }, now: {}, phase: 'decode' });
    await go('queue');
    const pause = locate('.turn [data-do=pause]');
    // El contador incluye la documentación en espera y omite los supervisores externos. Cada caso va
    // por separado, porque los dos errores se compensarían.
    const counted = async (change) => {
      await page.evaluate(() => refresh(true));
      const listed = await locate('#page .turn, #page .queueitem').count();
      assert.equal(await locate('#side a[href="#queue"] b').textContent(), String(listed));
      assert.equal(listed, before + change);
    };
    const before = await locate('#page .turn, #page .queueitem').count();
    await simulate('project', { name: 'Doc', stage: 'docs', doc: { status: 'queued', prompt: 'x', attempts: 0, kind: 'new' }, tasks: [] });
    await counted(1);
    await simulate('remove', { name: 'Doc' });
    await simulate('external', { status: 'running' });
    await counted(0);
    // Con una ampliación en documentación, el plan no se puede cambiar.
    for (const stage of ['docs', 'build']) {
      await simulate('project', { name: 'Fases', stage, status: 'blocked', tasks: ['done', 'blocked'], doc: { status: 'draft', prompt: 'x', attempts: 0, kind: 'feature' } });
      await open('Fases');
      assert.equal(await locate('#page [data-do=edit]').count(), stage === 'docs' ? 0 : 1);
      await locate('#plan .job[data-task=T002]').click();
      await locate('dialog[open]').waitFor();
      assert.equal(await locate('dialog [data-do=unblock]').count(), stage === 'docs' ? 0 : 1);
      await closed();
    }
    await simulate('remove', { name: 'Fases' });
    await simulate('external', { status: 'paused', task: 'blocked' });
    await open('Fuera');
    await locate('#plan .job').click();
    await locate('dialog[open]').waitFor();
    assert.equal(await locate('dialog [data-do=unblock]').count(), 0);
    await closed();
    await go('detail/inexistente');
    assert.equal(await locate('#bar h1').innerText(), L('Proyecto', 'Project'));
    await go('queue');
    assert.equal(await pause.innerText(), L('Pausar', 'Pause'));
    await fits();
  }

  // Contraste, foco, nombres y estados de cada vista en los dos temas.
  async function look() {
    const lab = await browser.newPage();
    const found = [];
    await page.addStyleTag({ content: '*, *::before, *::after { transition: none !important; animation: none !important }' });
    await simulate('project', { name: 'Parado', status: 'blocked', tasks: ['done', 'blocked'] });
    await simulate('project', { name: 'Espera', status: 'queued', tasks: ['pending'] });
    const long = await page.evaluate(() => S.projects.find((p) => p.name === 'Largo').id);
    for (const theme of ['light', 'dark']) {
      await page.evaluate((x) => { window.eval('theme = ' + JSON.stringify(x)); applyTheme(); }, theme);
      for (const view of ['home', 'folder', 'detail/' + long, 'queue', 'gauge', 'pulse', 'gear', 'help', 'dialog', 'dialog plan']) {
        const modal = view.startsWith('dialog');
        // Con la ventana alta, un diálogo largo cabe entero en la captura.
        await page.setViewportSize({ width: Number(width), height: modal ? 2600 : 844 });
        if (modal) {
          await go('folder');
          await locate('#bar [data-do=new]').click();
          if (view === 'dialog plan') {
            await locate('#editor summary').first().click();
            await locate('#editor [name=origin][value=plan]').check({ force: true });
            await locate('#editor button.primary').click();
            await locate('#editor .file').waitFor();
          }
        } else {
          await go(view);
          await page.evaluate(() => pulse());
        }
        const root = modal ? 'dialog' : 'body';
        await page.keyboard.press('Tab');
        const { texts, rings, problems } = await page.evaluate(survey, root);
        const style = await page.addStyleTag({ content: `*, *::before, *::after { text-shadow: none !important; outline: none !important }
          body * { color: transparent !important } svg text { fill: transparent !important } input::placeholder { color: transparent !important }` });
        const png = (await page.screenshot({ fullPage: true })).toString('base64');
        await style.evaluate((x) => x.remove());
        const where = `${theme} ${view.split('/')[0]}`;
        assert.ok(texts.length > 5 && rings.length > 0, where);
        const low = (await contrast(lab, png, [...texts, ...rings])).map((x) => `${x.about}: ${x.ratio.toFixed(2)} (${x.color} sobre ${x.back})`);
        found.push(...[...problems, ...low].map((x) => where + ' · ' + x));
        if (modal) await closed();
      }
    }
    await lab.close();
    assert.equal(found.join('\n'), '');
    for (const name of ['Largo', 'Parado', 'Espera', 'Ayuda', 'Otro']) await simulate('remove', { name });
    await simulate('speed');
  }
}

// Se ejecuta en el navegador: textos con su color, contornos de foco y controles sin nombre.
function survey(root) {
  scrollTo(0, 0);
  const problems = [], texts = [], rings = [];
  const seen = (el) => el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) && !el.closest('.sr, :disabled, #toast, #skip');
  const parse = (c) => {
    const [r, g, b, a = 1] = c.match(/[\d.]+/g).map(Number);
    return [r, g, b, a];
  };
  const dim = (el) => {
    let value = 1;
    for (let x = el; x; x = x.parentElement) value *= +getComputedStyle(x).opacity;
    return value;
  };
  const grid = (r) => Array.from({ length: 60 }, (_, i) => [Math.round(r.left + r.width * ((i % 12) + 0.5) / 12), Math.round(r.top + r.height * (Math.floor(i / 12) + 0.5) / 5)]);
  const add = (el, about, rect, color) => {
    if (rect.width < 2 || rect.height < 2) return;
    const style = getComputedStyle(el), [r, g, b, a] = parse(color), size = parseFloat(style.fontSize);
    const large = !el.closest('svg') && (size >= 24 || (size >= 18.66 && +style.fontWeight >= 700));
    texts.push({ about, need: large ? 3 : 4.5, rank: 0.1, color: [r, g, b, a * dim(el)], points: grid(rect) });
  };
  const scope = document.querySelector(root);
  const walker = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, el = node.parentElement;
    if (!node.data.trim() || el.closest('option, script') || !seen(el)) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const clip = [...range.getClientRects()][0];
    if (clip) add(el, node.data.trim().slice(0, 40), clip, el.closest('svg') ? getComputedStyle(el).fill : getComputedStyle(el).color);
  }
  for (const el of scope.querySelectorAll('.pill, .dot, .chip')) if (seen(el) && !(el.closest('.job') || el).textContent.trim()) problems.push('sin texto: ' + el.className);
  for (const el of scope.querySelectorAll('button, a, input, select, textarea, summary')) {
    // Un archivo o una opción se dibujan en su etiqueta, que también recibe el contorno.
    const box = el.matches('.file input, .choice input') ? el.closest('label') : el;
    if (!seen(box) || el.disabled) continue;
    const name = el.getAttribute('aria-label') || (el.matches('input, select, textarea') ? el.labels?.[0]?.textContent : el.textContent) || el.title;
    if (!name?.trim()) problems.push('sin nombre: ' + el.outerHTML.slice(0, 90));
    if (el.matches('select, input:not([type=checkbox], [type=radio], [type=file])')) add(el, el.name + '=' + el.value, el.getBoundingClientRect(), getComputedStyle(el).color);
    el.focus({ preventScroll: true });
    const style = getComputedStyle(box), width = parseFloat(style.outlineWidth), offset = parseFloat(style.outlineOffset);
    if (style.outlineStyle !== 'solid' || width < 2) {
      problems.push('sin contorno: ' + el.outerHTML.slice(0, 90));
      continue;
    }
    const r = box.getBoundingClientRect(), edge = offset + width, out = offset < 0 ? offset - 1 : edge + 1;
    for (let c = box.parentElement; c && c !== document.body; c = c.parentElement) {
      if (getComputedStyle(c).overflowX === 'visible') continue;
      const o = c.getBoundingClientRect(), x = r.left - o.left - c.clientLeft + c.scrollLeft, y = r.top - o.top - c.clientTop + c.scrollTop;
      if (x - edge < -0.6 || y - edge < -0.6 || x + r.width + edge > c.scrollWidth + 0.6 || y + r.height + edge > c.scrollHeight + 0.6)
        problems.push('contorno recortado: ' + name.trim().slice(0, 40));
    }
    const points = Array.from({ length: 24 }, (_, i) => {
      const at = ((i % 6) + 0.5) / 6;
      return [[r.left + r.width * at, r.top - out], [r.left + r.width * at, r.bottom + out], [r.left - out, r.top + r.height * at], [r.right + out, r.top + r.height * at]][Math.floor(i / 6)].map(Math.round);
    });
    for (let i = 0; i < 24; i += 6) rings.push({ about: 'foco de ' + name.trim().slice(0, 40), need: 3, rank: 0.25, color: parse(style.outlineColor), points: points.slice(i, i + 6) });
  }
  document.activeElement.blur();
  return { texts, rings, problems };
}

// Se mide sobre los píxeles: una captura sin textos da el fondo real, también sobre la ilustración.
async function contrast(lab, png, items) {
  return lab.evaluate(async ({ png, items }) => {
    const image = new Image();
    image.src = 'data:image/png;base64,' + png;
    await image.decode();
    const canvas = Object.assign(document.createElement('canvas'), { width: image.width, height: image.height });
    const context = canvas.getContext('2d', { willReadFrequently: true });
    context.drawImage(image, 0, 0);
    const level = (c) => c.slice(0, 3).map((v) => v / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
      .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
    return items.map((item) => {
      const ratios = item.points.filter(([x, y]) => x >= 0 && y >= 0 && x < image.width && y < image.height).map(([x, y]) => {
        const back = [...context.getImageData(x, y, 1, 1).data];
        const [a, b] = [level(item.color.slice(0, 3).map((v, i) => v * item.color[3] + back[i] * (1 - item.color[3]))), level(back)];
        return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
      }).sort((a, b) => a - b);
      return { about: item.about, need: item.need, back: [...context.getImageData(...(item.points[0].map((v) => Math.max(0, v))), 1, 1).data].join(), color: item.color.join(), ratio: ratios.length ? ratios[Math.floor(ratios.length * item.rank)] : 99 };
    }).filter((x) => x.ratio < x.need);
  }, { png, items });
}

(async () => {
  const browser = await chromium.launch();
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch((err) => { console.error(err); process.exitCode = 1; });
