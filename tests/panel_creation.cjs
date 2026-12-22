const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { execFileSync } = require('node:child_process');
const [url, width, lang, root, gate, manual] = process.argv.slice(2);
const en = lang === 'en';
const L = (es, english) => (en ? english : es);
// Palabras españolas que delatan un texto que no pasa por la traducción. Los datos de la prueba se excluyen en cada caso.
const spanish = /[áéíóúñ¿¡]|\b(el|la|los|las|una|con|para|que|del|proyecto|tareas|archivos)\b/i;

async function check(browser) {
  const page = await browser.newPage({ viewport: { width: Number(width), height: 844 } });
  const errors = [];
  const refused = [];
  page.on('pageerror', (err) => errors.push(err.message));
  page.on('console', (msg) => {
    if (msg.type() === 'error') (msg.text().includes('400 (Bad Request)') ? refused : errors).push(msg.text());
  });
  page.setDefaultTimeout(7500);
  await page.addInitScript((value) => localStorage.setItem('custodia.lang', value), lang);
  const locate = (selector) => page.locator(selector);
  const visible = (selector) => locate(selector + ':visible');
  const translated = async (selector, data = []) => {
    if (!en) return;
    let text = await locate(selector).innerText();
    for (const x of data) text = text.replaceAll(x, '');
    const hit = text.split('\n').filter((x) => spanish.test(x));
    assert.deepEqual(hit, [], 'sin traducir en ' + selector);
    const holders = await visible(selector + ' [placeholder]').evaluateAll((all) => all.map((x) => x.placeholder));
    assert.deepEqual(holders.filter((x) => spanish.test(x) && !x.includes('/')), []);
  };
  const fits = async () => {
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'desborda la página');
    assert.ok(await page.evaluate(() => {
      const d = document.querySelector('dialog[open]');
      return !d || d.scrollWidth <= d.clientWidth + 1;
    }), 'desborda el diálogo');
  };
  const step = async (n) => {
    await page.waitForFunction((x) => document.querySelector('#editor')?.dataset.step === x, String(n));
    await fits();
    await translated('dialog');
  };
  const primary = locate('#editor button.primary');
  const pick = (name, value) => locate(`#editor [name=${name}][value="${value}"]`).check({ force: true });
  const fill = (name, value) => visible(`#editor [name=${name}]`).fill(value);
  const open = async (origin) => {
    await page.goto(url + '/#folder');
    await page.waitForFunction(() => typeof S !== 'undefined' && S && view === 'folder');
    await page.evaluate(() => refresh(true));
    await locate('#bar [data-do=new]').click();
    await step(1);
    if (!['new', 'extend'].includes(origin)) await locate('#editor section[data-step="1"] summary').click();
    if (origin !== 'new') await pick('origin', origin);
  };
  const created = async (name) => {
    await page.waitForFunction((x) => view === 'detail' && !document.querySelector('dialog').open && project(focusId)?.name === x, name);
    return page.evaluate(() => focusId);
  };
  const until = async (rule, id) => {
    let last;
    for (const limit = Date.now() + 15000; Date.now() < limit; await page.waitForTimeout(50)) {
      last = await page.evaluate(async (target) => {
        await refresh(true);
        return project(target);
      }, id);
      if (last && rule(last)) return last;
    }
    throw Error('No se cumplió ' + rule + ' · ' + JSON.stringify([last?.stage, last?.status, last?.doc]).slice(0, 700));
  };
  // Cada cadena que el panel pide traducir y no está en EN. Se excluyen nombres propios, ejemplos y datos.
  const missing = async () => {
    if (!en) return;
    const found = await page.evaluate(() => window.missing);
    assert.deepEqual(found.filter((x) => !/^(Codex|Claude Code|OpenCode|npm test|mi-proyecto|docs\/TODO.md|python3 .*|\/.*|Stop|Prefill|Decode|undefined|\d+ in total|)$/.test(x)), []);
  };
  const pass = () => fs.writeFileSync(gate, '');

  await page.goto(url + '/#folder');
  await page.waitForFunction(() => typeof S !== 'undefined' && S);
  await page.evaluate(() => {
    window.missing = [];
    Object.setPrototypeOf(EN, new Proxy({}, {
      get(_, key) {
        if (typeof key === 'string' && !window.missing.includes(key)) window.missing.push(key);
      },
    }));
  });

  // Proyecto nuevo, con Intro, Atrás y la carpeta deducida del nombre.
  await open('new');
  assert.deepEqual(await visible('#editor [name=origin]').evaluateAll((x) => x.map((i) => i.value)), ['new', 'extend']);
  assert.equal(await visible('.steps li').count(), 3);
  assert.equal(await locate('.steps [aria-current=step]').count(), 1);
  assert.equal(await visible('[data-do=back]').count(), 0);
  assert.equal(await page.evaluate(() => document.activeElement.value), 'new');
  await page.keyboard.press('Enter');
  await step(2);
  await page.keyboard.press('Enter');
  await step(2);
  await fill('name', 'Contador');
  await fill('prompt', 'Un contador con tres botones');
  await locate('#editor section[data-step="2"] details:visible').first().locator('summary').click();
  await fill('stack', 'Python');
  await translated('dialog');
  await fits();
  await visible('[data-do=back]').click();
  await step(1);
  await primary.click();
  await step(2);
  assert.equal(await visible('#editor [name=prompt]').inputValue(), 'Un contador con tres botones');
  await locate('#editor [name=name]').press('Enter');
  await step(3);
  assert.ok(await locate('[name=agent][value=codex]').isDisabled());
  assert.ok(await locate('[name=agent][value=claude]').isChecked());
  assert.ok((await locate('#briefing').innerText()).includes(L('Los límites del modelo local', 'The limits of the local model')));
  assert.ok((await locate('#editor section[data-step="3"]').innerText()).includes(L('también consume cuota', 'also uses quota')));
  assert.equal(await primary.innerText(), L('Crear y documentar', 'Create and document'));
  await primary.click();
  const first = await created('Contador');
  await until((p) => p.doc.status === 'running' && p.doc.review === 'pending', first);
  assert.ok((await locate('.detailhead').innerText()).includes(L('Repasando', 'Reviewing')));
  assert.ok((await locate('.card').filter({ has: page.getByText(L('Petición', 'Request'), { exact: true }) }).first().locator('.pill').first().innerText())
    .includes(L('Repasando', 'Reviewing')));
  assert.equal(await page.evaluate(() => project(focusId).tasks.length), 0);
  pass();
  await until((p) => p.stage === 'build', first);
  assert.equal(await page.evaluate(() => project(focusId).status), 'paused');
  assert.equal(await locate('#docsummary').innerText(),
    L('3 requisitos · 1 decisión · 1 hito · 3 tareas', '3 requirements · 1 decision · 1 milestone · 3 tasks'));
  const card = locate('.card').filter({ has: page.locator('#docsummary') });
  assert.ok((await card.locator('dl').innerText()).includes(L('Proyecto nuevo', 'New project')));
  assert.ok((await card.innerText()).includes('ya está instalado'));
  await card.locator('summary').filter({ hasText: L('Petición', 'Request') }).click();
  assert.ok((await card.innerText()).includes(L('Tecnologías: Python', 'Technologies: Python')));
  assert.equal(await locate('[data-milestone=M1] .job').count(), 3);
  assert.equal(await locate('.milestone .job').count(), 4);
  await fits();

  // Ampliación desde la ficha: conserva el plan y muestra los supuestos como texto.
  await locate('#page [data-do=extend]').click();
  await step(2);
  assert.equal(await locate('[name=target]').inputValue(), first);
  await fill('prompt', 'Añade un tope');
  await primary.click();
  await step(3);
  const briefing = await locate('#briefing').innerText();
  assert.ok(briefing.includes(L('Un mapa del repositorio', 'A map of the repository')) && briefing.includes(L('El plan actual', 'The current plan')));
  await primary.click();
  await created('Contador');
  await until((p) => p.doc.status === 'running' && p.doc.review === 'pending', first);
  pass();
  await until((p) => p.stage === 'build' && p.tasks.length === 5, first);
  assert.ok((await locate('.assumptions').innerText()).includes('<img src=x'));
  assert.equal(await locate('.assumptions img').count(), 0);
  assert.notEqual(await page.title(), 'mal');
  assert.ok((await locate('[data-milestone=M2] h3').innerText()).includes('Tope <b>'));
  assert.match(await locate('[data-milestone=M2] header b').innerText(), /^0 \/ 1 · 0/);
  assert.ok((await locate('dl').filter({ hasText: L('Encargo', 'Request') }).first().innerText()).includes(L('Ampliación', 'Extension')));
  await fits();

  // Cancelar una ampliación recupera el plan.
  await locate('#page [data-do=extend]').click();
  await step(2);
  await fill('prompt', 'Otra idea');
  await primary.click();
  await step(3);
  await locate('#editor [name=start][type=checkbox]').uncheck();
  assert.equal(await primary.innerText(), L('Guardar como borrador', 'Save as draft'));
  await primary.click();
  await until((p) => p.stage === 'docs', first);
  await page.waitForFunction(() => !document.querySelector('dialog').open);
  await locate('#page [data-do=discard]').click();
  await translated('dialog', ['Contador']);
  await fits();
  // El motivo de un rechazo se lee dentro del diálogo, que tapa los avisos flotantes.
  const git = (...args) => execFileSync('git', ['-c', 'user.name=x', '-c', 'user.email=x@example.invalid', ...args], { cwd: root + '/contador' });
  git('commit', '-q', '--allow-empty', '-m', 'trabajo propio');
  await locate('[data-do=discardFeature]').click();
  await page.waitForFunction(() => document.querySelector('dialog .err')?.textContent.includes('commits ajenos'));
  assert.equal(await page.evaluate(() => document.activeElement.dataset.do), 'discardFeature');
  await fits();
  git('reset', '-q', '--hard', 'HEAD~1');
  await locate('[data-do=discardFeature]').click();
  await until((p) => p.stage === 'build' && p.tasks.length === 5, first);

  // Plan manual: el selector solo ofrece proyectos detenidos y las tareas hechas pasan al historial.
  await open('extend');
  await primary.click();
  await step(2);
  const options = await locate('[name=target] option').evaluateAll((all) => all.map((x) => [x.textContent.split(' · ')[0], x.disabled]));
  assert.deepEqual(options.filter(([name]) => ['Activo', 'Manual', 'Contador'].includes(name)).sort(), [['Activo', true], ['Contador', false], ['Manual', false]]);
  await locate('[name=target]').selectOption(manual);
  // Un proyecto gestionado sin código también se documenta como ampliación.
  await page.evaluate(() => examine(document.querySelector('#editor')));
  assert.ok((await locate('#inspection').innerText()).includes('Git'));
  assert.ok(!(await locate('#inspection').innerText()).includes(L('sin código', 'no code')));
  await fill('prompt', 'Añade multiplicación');
  await primary.click();
  await step(3);
  await primary.click();
  await created('Manual');
  await until((p) => p.doc.errors?.length, manual);
  // La documentación simulada reutiliza T001 y T002, así que Custodia la rechaza. El plan anterior sigue a la vista.
  assert.ok((await locate('ul.issues').first().innerText()).includes('T001'));
  assert.equal(await page.evaluate(() => project(focusId).mode), 'plan');

  // Carpetas ajenas: cada una pide solo lo que necesita.
  const boxes = () => visible('#editor section[data-step="2"] input[type=checkbox]').evaluateAll((x) => x.map((i) => i.name));
  await open('extend');
  await primary.click();
  await step(2);
  await locate('[name=target]').selectOption('other');
  await fill('path', root + '/.oculta');
  await locate('[data-do=inspect]').click();
  await page.waitForFunction(() => document.querySelector('#editor .err').textContent);
  assert.ok(await locate('#editor .err').evaluate((x) => x.getBoundingClientRect().bottom <= innerHeight));
  assert.equal(await page.evaluate(() => document.activeElement.dataset.do), 'inspect');
  for (const [folder, box, text] of [
    ['notas', [], L('sin código: se documentará como proyecto nuevo', 'no code: it will be documented as a new project')],
    ['limpio', [], L('2 archivos · Python 2 · con pruebas · Git', '2 files · Python 2 · with tests · Git')],
    ['vacia', [], L('0 archivos · sin pruebas · sin Git', '0 files · no tests · no Git')],
    ['sin-git', ['init'], L('1 archivo · HTML 1 · sin pruebas · sin Git', '1 file · HTML 1 · no tests · no Git')],
    ['sucio', ['baseline'], L('con cambios sin confirmar', 'uncommitted changes')],
  ]) {
    await fill('path', root + '/' + folder);
    assert.deepEqual(await boxes(), []);
    await locate('[data-do=inspect]').click();
    await page.waitForFunction(() => document.querySelector('#inspection').textContent);
    assert.ok((await locate('#inspection').innerText()).includes(text), await locate('#inspection').innerText());
    assert.deepEqual(await boxes(), box);
    assert.equal(await locate('#editor .err').innerText(), '');
    assert.equal((await locate('#inspection').innerText()).includes(L('proyecto nuevo', 'new project')), ['notas', 'vacia'].includes(folder));
    await translated('dialog', [root]);
    await fits();
  }
  await fill('prompt', 'Añade enemigos');
  await fill('path', root + '/notas');
  await primary.click();
  await step(3);
  assert.equal(await primary.innerText(), L('Crear y documentar', 'Create and document'));
  await visible('[data-do=back]').click();
  await step(2);
  await fill('path', root + '/sucio');
  await fill('name', 'sucio');
  await primary.click();
  await page.waitForTimeout(250);
  await step(2);
  await locate('#editor [name=baseline][type=checkbox]').check();
  await primary.click();
  await step(3);
  await locate('#editor [name=start][type=checkbox]').uncheck();
  await primary.click();
  await created('sucio');

  // Una carpeta que no existe no avanza.
  await open('import');
  await primary.click();
  await step(2);
  assert.equal(await visible('.steps li').count(), 2);
  await fill('path', root + '/nada');
  await fill('name', 'x');
  await primary.click();
  await page.waitForFunction(() => document.querySelector('#editor .err').textContent);
  await translated('dialog');
  await fill('path', root + '/con-plan');
  await fill('name', 'con-plan');
  await primary.click();
  await created('con-plan');
  assert.deepEqual(await locate('.milestone').evaluateAll((all) => all.map((x) => [x.querySelector('h3').textContent, x.querySelectorAll('.job').length])),
    [['M1 · Base', 1], [L('Sin hito', 'No milestone'), 2], [L('Cierre', 'Closing'), 1]]);

  await open('watch');
  await primary.click();
  await step(2);
  assert.deepEqual(await visible('#editor [name=prompt]').count(), 0);
  await fill('path', root + '/sin-git');
  await fill('name', 'Vigilado');
  await primary.click();
  await locate('#editor [name=init][type=checkbox]').check();
  await primary.click();
  await created('Vigilado');

  await open('plan');
  await primary.click();
  await step(2);
  await fill('name', 'Tareas');
  await fill('goal', 'Una lista');
  await fill('check', 'true');
  await fill('title', 'Añadir');
  await fill('accept', 'Añade un elemento');
  assert.equal(await primary.innerText(), L('Crear en pausa', 'Create paused'));
  await primary.click();
  const plan = await created('Tareas');
  assert.equal(await locate('[data-milestone]').count(), 0);
  assert.equal(await locate('.job').count(), 1);
  await locate('#page [data-do=append]').click();
  await visible('#editor [name=title]').fill('Quitar');
  await visible('#editor [name=accept]').fill('Quita un elemento');
  await primary.click();
  await until((p) => p.tasks.length === 2, plan);

  await page.goto(url + '/#help');
  await locate('.guide').waitFor();
  const guide = await locate('.guide').innerText();
  assert.ok(guide.includes(L('Cancelar ampliación', 'Cancel extension')) && guide.includes(L('pide un repaso', 'asks for a review')));
  await translated('.guide');
  await fits();
  assert.deepEqual(errors, []);
  // Con el plan manual renombrado, la ampliación termina y conserva el historial.
  fs.writeFileSync(gate + '-manual', '');
  await page.goto(url + '/#detail/' + manual);
  await page.waitForFunction((id) => view === 'detail' && focusId === id, manual);
  await until((p) => p.doc.review === 'pending', manual);
  pass();
  await until((p) => p.mode === 'spec', manual);
  await locate('.previous summary').click();
  assert.ok((await locate('.previous').innerText()).includes('T001 · Suma <i>'));
  await fits();
  await missing();
  assert.deepEqual(errors, []);
  // Solo los dos rechazos provocados: la carpeta oculta y la cancelación con un commit ajeno.
  assert.equal(refused.length, 2);
}

(async () => {
  const browser = await chromium.launch();
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch((err) => { console.error(err); process.exitCode = 1; });
