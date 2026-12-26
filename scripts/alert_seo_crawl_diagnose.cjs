'use strict';

// Klassifiziert die zweckgebundenen Annotationen des Live-SEO-Crawls (WF-6BCB /
// Issue #1399). Der zentrale Alarm schrieb fünf Wochen lang „API-Key abgelaufen,
// GitHub-Ausfall prüfen, Workflow neu starten“ – drei Ursachen, die dieser Lauf
// gar nicht kennt: Er hat keinen Schlüssel, kein Modell und ruft nur die eigene
// Website auf. Die Antwort stand die ganze Zeit in der Annotation des roten Jobs.
//
// Wie beim Web-Vitals-Vorbild (WF-0032 / #1152) gilt deshalb:
//   · geschlossene Klassenliste – Unbekanntes wird NICHT gedeutet,
//   · Annotationstext ist fremde Eingabe: vor der Aufnahme in ein öffentliches
//     Issue flachklopfen, Mention-Injektion neutralisieren, kürzen,
//   · kein Beleg = keine Ursachenbehauptung (Rückfall bleibt „nicht klassifiziert“).

const KLASSEN = new Set(['WERKZEUG', 'BLOCKIERT', 'BEFUND']);

// Nur Zeichen, die in einer URL vorkommen dürfen; alles andere ist entweder
// Formatierung oder Einschleusversuch.
const URL_ZEICHEN = /[^A-Za-z0-9/:._?%&=#+-]/g;

function sichererText(value, max = 500) {
  return String(value == null ? '' : value)
    .replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\ufeff]/g, ' ')
    .replace(/[<>`\[\]*_|]/g, '·')
    .replace(/@/g, '@\u2060')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, max);
}

function sichereUrl(value) {
  return String(value == null ? '' : value).replace(URL_ZEICHEN, '').slice(0, 200);
}

/**
 * Eine Trefferliste pro Klasse sammeln, dann nach Beweiswert ordnen:
 * Werkzeug vor Blockade vor Befund. Ein Absturz des Crawlers erklärt alles,
 * eine Bot-Prüfung macht den Befund unvollständig, ein Befund ist die
 * eigentliche Messung.
 */
function parseSeoCrawlAnnotation(annotations) {
  const liste = Array.isArray(annotations) ? annotations : [];
  const urls = [];
  let weitere = 0;
  let blockgrund = '';
  let blockanzahl = 0;
  let werkzeug = '';

  for (const annotation of liste) {
    const message = String(annotation && annotation.message || '').trim();

    const crasch = /^Spider-Werkzeugfehler \(([^)]{1,80})\):\s*(.*)$/us.exec(message);
    if (crasch) {
      werkzeug = `${crasch[1]}: ${sichererText(crasch[2], 240)}`;
      continue;
    }

    const blockade = /^Bot-Prüfung erkannt(?:\s*\(([^)]{1,80})\))?\s*auf\s*(\d+)\s*Antworten/iu.exec(message);
    if (blockade) {
      blockgrund = blockade[1] ? sichererText(blockade[1], 80) : 'Bot-Schutz';
      blockanzahl = Number(blockade[2]) || blockanzahl;
      continue;
    }

    // Blockiert sein heißt: gemessen wurde nichts – auch ohne Bot-Prüfung
    // (robots.txt ließ keine Seite zu, Start-URL nicht erreichbar).
    const ohneMessung = /^Crawl blockiert(?:\s*\(([^)]{1,80})\))?/iu.exec(message);
    if (ohneMessung) {
      blockgrund = ohneMessung[1] ? sichererText(ohneMessung[1], 80) : 'kein Messergebnis';
      blockanzahl = blockanzahl || 1;
      continue;
    }

    const fehler = /^Live-Crawl\s+(\S{1,20}):\s*(\S+)\s*\(verlinkt von\s+(\d+)/iu.exec(message);
    if (fehler) {
      urls.push({ status: sichererText(fehler[1], 20), url: sichereUrl(fehler[2]), quellen: Number(fehler[3]) || 0 });
      continue;
    }

    const rest = /^und\s+(\d+)\s+weitere fehlerhafte URLs/iu.exec(message);
    if (rest) weitere = Number(rest[1]) || weitere;
  }

  if (werkzeug) {
    return {
      klasse: 'WERKZEUG',
      text: sichererText(`Der Crawler selbst ist gebrochen (${werkzeug}) – kein Urteil über die Website.`),
      naechsterSchritt: 'Werkzeug prüfen: python3 scripts/seo_spider.py --selftest, dann python3 -m unittest discover -s tools/seo-spider -p "test_*.py".',
      urls: [],
    };
  }
  if (blockanzahl || blockgrund) {
    return {
      klasse: 'BLOCKIERT',
      text: sichererText(blockgrund === 'kein Messergebnis'
        ? 'Der Lauf erhielt keine einzige Antwort unter HTTP 400 – gemessen wurde nichts (Start-URL nicht erreichbar oder robots.txt ließ keine Seite zu).'
        : `Der Bot-Schutz der Website hat ${blockanzahl || 'mehrere'} Antworten als Prüfung ausgeliefert statt als Inhalt – der Lauf hat nichts gemessen.`),
      naechsterSchritt: `Im CDN den User-Agent "FF-SEO-Spider/2.0" freigeben bzw. die WAF-Regel für GitHub-Actions-Zuflüsse prüfen (${blockgrund || 'Bot-Schutz'}); Website-Inhalt ist nicht betroffen.`,
      urls: [],
    };
  }
  if (urls.length) {
    const treffer = urls.slice(0, 5).map((eintrag) => `${eintrag.status} ${eintrag.url} (${eintrag.quellen} Fundstellen)`).join(' · ');
    return {
      klasse: 'BEFUND',
      text: sichererText(`${urls.length + weitere} fehlerhafte URL(s) im Live-Crawl: ${treffer}${weitere ? ` · ${weitere} weitere` : ''}`),
      naechsterSchritt: 'Betroffene Seite und verlinkende Stelle im Artefakt-Bericht (seo-spider.json / -links.csv) nachfahren; lokal: python3 scripts/seo_spider.py --url https://franksfinanzcheck.de/ --fail-on-errors.',
      urls: urls.slice(0, 5),
    };
  }
  return null;
}

module.exports = { parseSeoCrawlAnnotation, sichererText, sichereUrl, KLASSEN };
