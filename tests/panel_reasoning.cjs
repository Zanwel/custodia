const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const [url, width, lang, id, projects] = process.argv.slice(2);
const en = lang === 'en';
const listed = JSON.parse(projects);
const levels = listed.pop();
const [timings, costs, withoutQA, withoutDev] = listed;

async function check(browser) {
  const page = await browser.newPage({ viewport: { width: Number(width), height: 844 } });
  const errors = [];
  const consoleErrors = [];
  page.on('pageerror', (err) => errors.push(err.message));
  page.on('console', (msg) => {
    if (msg.type() === 'error') consoleErrors.push({ text: msg.text(), url: msg.location().url });
  });
  page.setDefaultTimeout(7500);
  await page.addInitScript((value) => localStorage.setItem('custodia.lang', value), lang);
  const locate = (selector) => page.locator(selector);
  const fits = async () => assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  const go = async (target) => {
    await page.goto(url + '/#' + target);
    await page.waitForFunction(([expectedView, expectedId]) =>
      typeof S !== 'undefined' && S && view === expectedView && (!expectedId || focusId === expectedId), target.split('/'));
    await fits();
  };
  const click = (action) => locate('#page [data-do=' + action + ']').first().click();
  const select = locate('#settings [name=reasoning_effort]');
  const hint = locate('#effort-hint');
  const save = locate('#settings button.primary');
  const session = async () => {
    await click('session');
    await page.waitForFunction(() => document.querySelector('#logeffort')?.textContent.length);
    assert.ok(await locate('dialog').evaluate((d) => d.scrollWidth <= d.clientWidth + 1));
  };
  await go('gear');
  assert.equal(await select.inputValue(), 'off');
  assert.equal(await locate('[name=internet]').count(), 0);
  assert.ok((await locate('#settings').innerText()).includes(en ? 'always has Internet access' : 'siempre dispone de Internet'));
  const context7 = locate('#page dl > div').filter({ has: page.getByText('Context7', { exact: true }) }).locator('dd');
  assert.match(await context7.innerText(), en ? /^(With key|Anonymous)$/ : /^(Con clave|Anónimo)$/);
  await select.press('ArrowUp');
  assert.equal(await select.inputValue(), 'adaptive');
  assert.ok((await hint.innerText()).includes(en ? 'Local documentation · Disabled' : 'Documentación local · Desactivado'));
  assert.ok((await hint.innerText()).includes(en ? 'next attempt' : 'siguiente intento'));
  assert.ok((await hint.innerText()).includes(en ? 'Extra high' : 'Muy alto'));
  await fits();
  await save.click();
  await page.waitForFunction(() => S.config.reasoning_policy === 'adaptive' && S.config.reasoning_effort === 'off');
  await go('help');
  const guide = await locate('.guide').innerText();
  assert.ok(guide.includes(en ? 'The local model can send project content' : 'El modelo local puede enviar contenido del proyecto'));
  assert.ok(guide.includes(en ? 'Low, High or Extra high for each attempt' : 'Bajo, Alto o Muy alto en cada intento'));
  assert.ok(!guide.includes(en ? 'start on Low' : 'empezar en Bajo'));
  await go('home');
  assert.ok((await locate('.engine').innerText()).includes(en ? 'Adaptive' : 'Adaptativo'));
  await go('gauge');
  await locate('.report summary').click();
  assert.match(await locate('.reasoning-stats').innerText(), /4\/5/);
  await page.waitForFunction(() => document.querySelector('#telemetrylive')?.innerText.includes('4/5'));
  await fits();
  await go('detail/' + id);
  if (timings) assert.equal(await locate('.productivity:not(.effort-cost) .hint').innerText(), en ? 'No measurements' : 'Sin mediciones');
  assert.equal(await locate('.effort-cost .hint').innerText(), en ? 'No measurements' : 'Sin mediciones');
  await session();
  assert.ok((await locate('#logeffort').innerText()).includes(en ? 'Disabled' : 'Desactivado'));
  assert.ok((await locate('#logcounts').innerText()).includes(en ? 'partial' : 'parciales'));
  await page.keyboard.press('Escape');
  await click('pause');
  await page.waitForFunction((id) => project(id)?.status === 'paused', id);
  await click('resume');
  const expected = width === '320' ? 'low' : width === '360' ? 'high' : 'xhigh';
  const label = {low: en ? 'Low' : 'Bajo', high: en ? 'High' : 'Alto', xhigh: en ? 'Extra high' : 'Muy alto'}[expected];
  const reason = {low: en ? 'Starting level' : 'Nivel inicial', high: en ? 'Weight 3–4' : 'Peso de 3 a 4',
    xhigh: en ? 'Weight 5 or more' : 'Peso de 5 o más'}[expected];
  await page.waitForFunction(([id, level]) => project(id)?.live?.reasoning.effort === level, [id, expected]);
  await session();
  assert.ok((await locate('#logeffort').innerText()).includes(label));
  assert.ok((await locate('#logeffort').innerText()).includes(reason));
  assert.ok((await locate('#logcounts').innerText()).includes(en ? 'No measurement' : 'Sin medición'));
  await page.keyboard.press('Escape');
  await go('pulse');
  assert.ok((await locate('.timeline').innerText()).includes(reason));
  await go('gear');
  await locate('[data-do=usemodel]').first().click();
  assert.ok((await hint.innerText()).includes(en ? 'only supports Low' : 'solo permite solicitar Bajo'));
  await locate('[data-do=usemodel]').last().click();
  assert.ok((await hint.innerText()).includes(en ? 'engine decides' : 'Decide el motor'));
  await page.reload();
  await select.selectOption('high');
  await save.click();
  await page.waitForFunction(() => S.config.reasoning_policy === 'configured' && S.config.reasoning_effort === 'high');
  assert.deepEqual(errors, []);

  const metric = async (label, expected, scope = '.productivity:not(.effort-cost)') => {
    const row = locate(scope + ' dl > div').filter({ has: page.getByText(label, { exact: true }) });
    assert.equal(await row.locator('dd').innerText(), expected, label);
  };
  await go('detail/' + levels);
  const level = (key) => '.effort-cost [data-level=' + key + ']';
  assert.deepEqual(await locate('.effort-cost [data-level]').evaluateAll((nodes) => nodes.map((n) => n.dataset.level)),
    ['low', 'high', 'xhigh', 'auto']);
  assert.match(await locate(level('low') + ' h4').innerText(), en ? /Low.*2 closed attempts/s : /Bajo.*2 intentos cerrados/s);
  assert.match(await locate(level('auto') + ' h4').innerText(), en ? /Engine default.*1 closed attempt$/s : /Predeterminado del motor.*1 intento cerrado$/s);
  const active = en ? 'Active time' : 'Tiempo activo', tokens = en ? 'Generated tokens' : 'Tokens generados';
  const rejected = en ? 'QA rejections' : 'Rechazos de QA', approved = en ? 'Weight approved in QA' : 'Peso aprobado en QA';
  const rate = en ? 'Approved weight per active hour' : 'Peso aprobado por hora activa', units = en ? ' units/h' : ' unidades/h';
  const measured = en ? ' requests measured' : ' peticiones medidas';
  for (const [key, values] of [
    ['low', [['30 min', active], [(en ? '1,500' : '1.500') + ' tokens', tokens], ['0', rejected], ['1', approved], ['2' + units, rate]]],
    ['high', [['10 min', active], ['40 tokens · 1/4' + measured, tokens], ['1', rejected], ['0', approved], ['0' + units, rate]]],
    ['xhigh', [['0 s', active], [en ? 'No requests' : 'Sin peticiones', tokens], ['—', rate]]],
    ['auto', [['1 s', active], ['— · 0/2' + measured, tokens], ['0' + units, rate]]],
  ]) for (const [value, label] of values) await metric(label, value, level(key));
  await fits();

  if (!timings) return;
  await go('detail/' + timings);
  const qa = '.productivity [data-phase=QA]';
  assert.match(await locate(qa + ' h4').innerText(), en ? /Review.*1 measured turn/s : /Revisión.*1 turno medido/s);
  for (const [es, english, value] of [
    ['Tiempo activo', 'Active time', '100 s'], ['Copia', 'Copy', '10 s'], ['Agente', 'Agent', '60 s'],
    ['Comprobación', 'Check', '15 s'], ['Segunda comprobación', 'Second check', '5 s'],
    ['Resto del turno', 'Rest of turn', '10 s'], ['Intentos de comprobación', 'Check attempts', '2'],
    ['Usos de herramienta', 'Tool uses', '3'], ['Espera del primer fragmento', 'Wait for first fragment', '12 s'],
    ['Generación posterior', 'Subsequent generation', '33 s'],
    ['Agente fuera de petición', 'Agent time outside requests', '15 s'],
  ]) await metric(en ? english : es, value, qa);
  await go('detail/' + costs);
  for (const [es, english, value] of [
    ['Aprobaciones', 'Approvals', '2'],
    ['Peso aprobado por hora activa', 'Approved weight per active hour', en ? '4 units/h' : '4 unidades/h'],
    ['Tiempo por aprobación', 'Time per approval', '45 min'],
    ['Entrada neta por aprobación', 'Net input per approval', en ? '1,500 tokens' : '1.500 tokens'],
    ['Salida por aprobación', 'Output per approval', '300 tokens'],
    ['Aprobadas en la primera QA', 'Approved in first QA', '50 % (1/2)'],
    ['Vueltas a corrección por aprobación', 'Rounds of fixes per approval', '1'],
    ['Salida QA descartada por cambios en la copia', 'QA output discarded due to changes in the copy', '30 %'],
  ]) await metric(en ? english : es, value);
  const date = await page.evaluate((locale) => new Date(1798000000000).toLocaleString(locale, {
    dateStyle: 'medium', timeStyle: 'short',
  }), en ? 'en-GB' : 'es-ES');
  await metric(en ? 'Measured since' : 'Medición desde', date);
  assert.equal(await locate('.effort-cost .hint').innerText(), en ? 'No measurements' : 'Sin mediciones');
  await page.evaluate(() => refresh(true));
  await metric(en ? 'Approvals' : 'Aprobaciones', '2');

  for (const [projectId, qaCoverage, dirty] of [[withoutQA, '0/1', '—'], [withoutDev, '1/1', '0 %']]) {
    await go('detail/' + projectId);
    await metric(en ? 'Overall output coverage' : 'Salida global medida', '1/2');
    await metric(en ? 'QA output coverage' : 'Salida QA medida', qaCoverage);
    await metric(en ? 'Overall input coverage' : 'Entrada global medida', '1/2');
    await metric(en ? 'QA input coverage' : 'Entrada QA medida', '0/1');
    await metric(en ? 'QA output discarded due to changes in the copy' : 'Salida QA descartada por cambios en la copia', dirty);
    await metric(en ? 'Time per approval' : 'Tiempo por aprobación', '—');
    await metric(en ? 'Net input per approval' : 'Entrada neta por aprobación', '—');
    await metric(en ? 'Output per approval' : 'Salida por aprobación', '—');
    await metric(en ? 'Wait for first fragment' : 'Espera del primer fragmento', '—', qa);
  }

  assert.deepEqual(consoleErrors, []);
  let release;
  const pending = new Promise((resolve) => { release = resolve; });
  await page.route('**/api/state', async (route) => {
    await pending;
    await route.continue();
  }, { times: 1 });
  await page.reload({ waitUntil: 'domcontentloaded' });
  try {
    assert.match(await locate('#page').innerText(), /Conectando con Custodia/);
  } finally {
    release();
  }
  await metric(en ? 'Overall output coverage' : 'Salida global medida', '1/2');
  const marker = 'Estado temporalmente indisponible';
  await page.route('**/api/state', (route) => route.fulfill({ status: 503, json: { error: marker } }), { times: 1 });
  await page.evaluate(() => refresh(true));
  await locate('#offline').waitFor({ state: 'visible' });
  await page.evaluate(() => refresh(true));
  await locate('#offline').waitFor({ state: 'hidden' });
  await metric(en ? 'Overall output coverage' : 'Salida global medida', '1/2');
  await metric(en ? 'QA output coverage' : 'Salida QA medida', '1/1');
  await fits();
  assert.ok(consoleErrors.some(({ text }) => text.includes(marker)));
  assert.deepEqual(consoleErrors.filter(({ text, url }) => !text.includes(marker) && !(
    text.includes('503') && url.endsWith('/api/state')
  )), []);
  assert.deepEqual(errors, []);
}

(async () => {
  const browser = await chromium.launch();
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch((err) => { console.error(err); process.exitCode = 1; });
