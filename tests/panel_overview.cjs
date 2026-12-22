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
  const locate = (selector) => page.locator(selector);
  const fits = async () => assert.ok(await page.evaluate(() => {
    const d = document.querySelector('dialog[open]');
    return document.documentElement.scrollWidth <= innerWidth + 1 && (!d || d.scrollWidth <= d.clientWidth + 1);
  }), 'desborda');
  const go = async (target) => {
    await page.goto(url + '/#' + target);
    await page.waitForFunction((v) => typeof S !== 'undefined' && S && view === v, target.split('/')[0]);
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
