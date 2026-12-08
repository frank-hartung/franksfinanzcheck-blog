// ============================================================
//  SPEC: STARTSEITE – Rendering, Teaser, Fehlerfreiheit, Bilder
//  Projekt: desktop + mobile
// ============================================================

import { test, expect } from './fixtures.mjs';
import { watchErrors, assertNoErrors, scrollThrough, waitForImages, newestArticlePath } from './helpers.mjs';

test.describe('Startseite', () => {
  test('rendert Kernstruktur: Titel, genau ein H1, Teaser, Footer-Rechtliches', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveTitle(/FranksFinanzcheck/);

    const h1 = page.locator('h1');
    expect(await h1.count(), 'Startseite: genau ein H1').toBe(1);
    expect((await h1.first().textContent()).trim().length).toBeGreaterThan(10);

    const auswahl = page.getByRole('region', { name: 'Vier Ratgeber für deinen Fixkosten-Check' });
    await expect(auswahl.getByRole('link')).toHaveCount(4);
    await expect(page.getByRole('link', { name: 'Fixkosten-Check starten' })).toHaveAttribute('href', /\/cockpit\/$/);
    await expect(page.getByRole('heading', { name: 'Weitere Spartipps', exact: true })).toBeVisible();

    const einstieg = page.getByRole('region', { name: 'Du brauchst kein Vorwissen – nur eine Rechnung.' });
    await expect(einstieg).toBeVisible();
    await expect(einstieg.getByRole('listitem')).toHaveCount(3);
    await expect(einstieg.getByRole('link', { name: /Schritt-für-Schritt-Anleitung/ })).toHaveAttribute('href', /\/start\/$/);
    await expect(page.getByRole('link', { name: 'Einfacher Einstieg' })).toHaveAttribute('href', /\/start\/$/);

    // Teaser: Pager zeigt 8 Beiträge pro Seite – mindestens 6 erwartet
    const teasers = page.locator('article.post-entry');
    expect(await teasers.count(), 'Startseite: Artikel-Teaser sichtbar').toBeGreaterThanOrEqual(6);

    // Pflicht-Verlinkung (DSGVO-Üblichkeit): Impressum + Datenschutz erreichbar
    const impressum = page.locator('a[href*="/impressum"]');
    const datenschutz = page.locator('a[href*="/datenschutz"]');
    expect(await impressum.count(), 'Impressum-Link vorhanden').toBeGreaterThan(0);
    expect(await datenschutz.count(), 'Datenschutz-Link vorhanden').toBeGreaterThan(0);
  });

  test('Anfänger-Anleitung erklärt sicheren Start, Begriffe und KI-Einsatz', async ({ page }) => {
    await page.goto('/start/');
    await expect(page).toHaveTitle(/einfacher Einstieg/i);
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Neu hier?');
    await expect(page.getByRole('heading', { name: 'In drei kleinen Schritten anfangen' })).toBeVisible();
    const anleitung = page.locator('#main-content');
    await expect(anleitung.getByRole('link', { name: /Fixkosten-Cockpit/ })).toHaveAttribute('href', /\/cockpit\/$/);
    await expect(anleitung.getByRole('link', { name: /kostenlosen Werkzeugen/ })).toHaveAttribute('href', /\/werkzeuge\/$/);
    await expect(page.getByText(/mit KI erstellt oder bearbeitet/i)).toBeVisible();
    await expect(page.getByText(/keine individuelle Finanz-, Steuer- oder Rechtsberatung/i)).toBeVisible();
  });

  test('Bildpriorität folgt der echten Sichtbarkeit: Listen lazy, Artikel eager', async ({ page }) => {
    for (const path of ['/', '/posts/']) {
      await page.goto(path);
      await expect(page.locator('link[rel="preload"][as="image"]'),
        `${path}: Listen-Cover steht weit unter dem Fold`).toHaveCount(0);
      const erstes = page.locator('article.post-entry .entry-cover img').first();
      await expect(erstes).toHaveAttribute('loading', 'lazy');
      await expect(erstes).toHaveAttribute('fetchpriority', 'low');
      expect(await erstes.getAttribute('data-ff-lcp'), `${path}: kein Bild-LCP`).toBeNull();
      expect(await page.locator('script[src*="gsap.min.js"]').count(),
        'GSAP nur dort laden, wo ein Startseiten-Hero animiert wird').toBe(path === '/' ? 1 : 0);
    }
    await page.goto('/page/2/');
    await expect(page.locator('script[src*="gsap.min.js"]'),
      'auf Pager-Seite 2 gibt es keinen saisonalen Hero').toHaveCount(0);
    const artikel = await newestArticlePath(page);
    await page.goto(artikel);
    const cover = page.locator('article.post-single .entry-cover img').first();
    await expect(cover).toHaveAttribute('loading', 'eager');
    await expect(cover).toHaveAttribute('fetchpriority', 'high');
    await expect(cover).toHaveAttribute('data-ff-lcp', 'candidate');
    await expect(page.locator('link[rel="preload"][as="image"][data-ff-lcp-optimizer="true"]'))
      .toHaveCount(1);
    await expect(page.locator('script[src*="gsap.min.js"]')).toHaveCount(0);
  });

  test('lädt ohne JS-Fehler und ohne defekte Same-Origin-Anfragen', async ({ page }) => {
    const errors = watchErrors(page);
    const failedRequests = [];
    const externalFailures = [];
    const isLocal = (url) => /127\.0\.0\.1|localhost/.test(url);

    page.on('requestfailed', (req) => {
      const failure = req.failure()?.errorText || '';
      const entry = `${req.url()} (${failure})`;
      if (isLocal(req.url())) {
        if (!failure.includes('ERR_ABORTED')) failedRequests.push(entry);
      } else {
        externalFailures.push(entry);
      }
    });
    page.on('response', (res) => {
      if (res.status() >= 400 && isLocal(res.url())) {
        failedRequests.push(`${res.status()} ${res.url()}`);
      }
    });

    await page.goto('/', { waitUntil: 'load' });
    await scrollThrough(page);
    await waitForImages(page);
    await page.waitForLoadState('networkidle');

    assertNoErrors(errors, 'Startseite');
    expect(
      failedRequests,
      'Startseite: keine 4xx/5xx-Antworten und keine fehlgeschlagenen Anfragen'
    ).toEqual([]);
    if (externalFailures.length) {
      console.log(`ℹ Startseite: ${externalFailures.length} ignorierte Drittanbieter-Anfragen`);
    }
  });

  test('alle Bilder laden vollständig und tragen alt-Texte', async ({ page }) => {
    await page.goto('/', { waitUntil: 'load' });
    await scrollThrough(page);
    await waitForImages(page);

    const imgs = page.locator('img');
    const count = await imgs.count();
    expect(count, 'Startseite: Bilder vorhanden').toBeGreaterThan(3);

    const probleme = [];
    for (let i = 0; i < count; i++) {
      const img = imgs.nth(i);
      const src = await img.evaluate((el) => el.currentSrc || el.src);
      const ok = await img.evaluate((el) => el.complete && el.naturalWidth > 0);
      if (!ok) probleme.push(`nicht geladen: ${src}`);
      // Deko-Bilder (Logo, alt="") sind erlaubt – Inhaltsbilder brauchen alt
      const alt = await img.getAttribute('alt');
      const istDeko = (await img.getAttribute('aria-hidden')) === 'true' || (await img.evaluate((el) => el.closest('[aria-hidden="true"]') !== null));
      if ((alt === null || alt.trim() === '') && !istDeko) {
        probleme.push(`ohne alt-Text: ${src}`);
      }
    }
    expect(probleme, 'Startseite: Bilder geladen & barrierefrei').toEqual([]);
  });

  // ============================================================
  //  HERAUSGEBER-PILL – Regressionswächter (27.09.2026)
  //  ------------------------------------------------------------
  //  Anlass: „Herausgegeben von Frank Hartung ragte über die innere
  //  Box im Willkommenstext“ (Live-Befund 27.09.2026). Zwei Ursachen:
  //  ein <br> erzeugt in einem Flex-Item KEINEN Umbruch (wird selbst
  //  nullbreites Flex-Item), und white-space:nowrap verbot jeden
  //  Textumbruch → eine unumbrechbare Zeile, breiter als das Fakten-
  //  Panel der Hero-Variante. Repariert durch Struktur: Label und
  //  Autoren-Link als Flex-Spalte (.ff-trust-editorial).
  //  Dieser Test hält BEIDE Eigenschaften fest – die zweizeilige
  //  Verantwortungsangabe (fängt die tote-<br>-Bugklasse) und die
  //  geometrische Enthaltsamkeit in Panel und Hero (fängt die
  //  Overflow-Bugklasse). Läuft in beiden Projekten (Desktop-Panel
  //  und Mobile-Wrap-Reihe).
  //  ============================================================
  test('Kostenprofil: Autor zweizeilig und vollständig innerhalb der Markenbühne', async ({ page }) => {
    await page.goto('/', { waitUntil: 'load' });
    await page.evaluate(() => document.fonts.ready);

    const profil = page.locator('.ff-kostenprofil--home');
    await expect(profil, 'FF Kostenprofil existiert').toHaveCount(1);

    const geo = await page.evaluate(() => {
      const profil = document.querySelector('.ff-kostenprofil--home');
      const row = document.querySelector('.ff-trust-row');
      const box = document.querySelector('.first-entry.home-info');
      const author = profil?.querySelector('.ff-kostenprofil__author');
      const label = author?.querySelector('small');
      const name = author?.querySelector('strong');
      if (!profil || !row || !box || !author || !label || !name) return { fehlt: true };

      const p = profil.getBoundingClientRect();
      const r = row.getBoundingClientRect();
      const b = box.getBoundingClientRect();
      const l = label.getBoundingClientRect();
      const n = name.getBoundingClientRect();
      return {
        fehlt: false,
        zweiZeilen: n.top >= l.bottom - 2,
        abstand: +(n.top - l.bottom).toFixed(1),
        profilInRow: p.right <= r.right + 1 && p.left >= r.left - 1,
        profilInBox: p.right <= b.right + 1 && p.left >= b.left - 1,
        innerlichSauber: profil.scrollWidth <= profil.clientWidth + 1,
        autorVerlinkt: author instanceof HTMLAnchorElement && /\/ueber\/?$/.test(author.pathname),
        docOverflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      };
    });

    expect(geo.fehlt, 'Kostenprofil mit Autorenstruktur im Markup').toBe(false);
    expect(geo.zweiZeilen, `Autorenname muss unter dem Label stehen, Abstand war ${geo.abstand}px`).toBe(true);
    expect(geo.autorVerlinkt, 'Autoren-Entity bleibt auf /ueber/ verlinkt (E-E-A-T)').toBe(true);
    expect(geo.profilInRow, 'Kostenprofil muss innerhalb seiner Grid-Zelle liegen').toBe(true);
    expect(geo.profilInBox, 'Kostenprofil muss innerhalb der Markenbühne liegen').toBe(true);
    expect(geo.innerlichSauber, 'Kostenprofil darf intern nicht horizontal überlaufen').toBe(true);
    expect(geo.docOverflowX, 'Startseite darf keinen horizontalen Dokument-Overflow haben').toBeLessThanOrEqual(1);
  });
});
