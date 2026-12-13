const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const [url, width, lang, id] = process.argv.slice(2);
const en = lang === 'en';

async function check(browser) {
  const page = await browser.newPage({ viewport: { width: Number(width), height: 844 } });
  const errors = [];
  page.on('pageerror', (err) => errors.push(err.message));
  page.setDefaultTimeout(7500);
  await page.addInitScript((value) => localStorage.setItem('custodia.lang', value), lang);
  const locate = (selector) => page.locator(selector);
  const fits = async () => assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  const go = async (target) => {
    await page.goto(url + '/#' + target);
    await page.waitForFunction((v) => typeof S !== 'undefined' && S && view === v, target.split('/')[0]);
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
  await select.press('ArrowUp');
  assert.equal(await select.inputValue(), 'adaptive');
  assert.ok((await hint.innerText()).includes(en ? 'Local documentation · Disabled' : 'Documentación local · Desactivado'));
  assert.ok((await hint.innerText()).includes(en ? 'next attempt' : 'siguiente intento'));
  await save.click();
  await page.waitForFunction(() => S.config.reasoning_policy === 'adaptive' && S.config.reasoning_effort === 'off');
  await go('home');
  assert.ok((await locate('.engine').innerText()).includes(en ? 'Adaptive' : 'Adaptativo'));
  await go('gauge');
  assert.match(await locate('.reasoning-stats').innerText(), /4\/5/);
  await page.waitForFunction(() => document.querySelector('#telemetrylive')?.innerText.includes('4/5'));
  await fits();
  await go('detail/' + id);
  await session();
  assert.ok((await locate('#logeffort').innerText()).includes(en ? 'Disabled' : 'Desactivado'));
  assert.ok((await locate('#logcounts').innerText()).includes(en ? 'partial' : 'parciales'));
  await page.keyboard.press('Escape');
  await click('pause');
  await page.waitForFunction((id) => project(id)?.status === 'paused', id);
  await click('resume');
  await page.waitForFunction((id) => project(id)?.live?.reasoning.effort === 'low', id);
  await session();
  assert.ok((await locate('#logeffort').innerText()).includes(en ? 'Low' : 'Bajo'));
  assert.ok((await locate('#logcounts').innerText()).includes(en ? 'No measurement' : 'Sin medición'));
  await page.keyboard.press('Escape');
  await go('pulse');
  assert.ok((await locate('.timeline').innerText()).includes(en ? 'Starting level' : 'Nivel inicial'));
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
}

(async () => {
  const browser = await chromium.launch();
  try {
    await check(browser);
  } finally {
    await browser.close();
  }
})().catch((err) => { console.error(err); process.exitCode = 1; });
