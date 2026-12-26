'use strict';

// Parses only the stable, purpose-built workflow annotation. Annotation text is
// untrusted input when copied into a public issue, so keep the class allowlist
// closed and flatten/limit all descriptive text before rendering it as Markdown.
const KLASSEN = new Set([
  'DROSSELUNG', 'NETZ', 'API', 'TEILWEISE', 'KEINE_FELDDATEN',
  'TEILWEISE_FELDDATEN',
]);

function sichererText(value, max = 500) {
  return String(value == null ? '' : value)
    .replace(/[\u0000-\u001f\u007f\u200b-\u200f\u202a-\u202e\ufeff]/g, ' ')
    .replace(/[<>`\[\]*_|]/g, '·')
    .replace(/@/g, '@\u2060')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, max);
}

/**
 * Return the first recognized CWV field verdict from a check-run annotation.
 * Unknown or missing annotation formats are deliberately not guessed.
 */
function parseWebVitalsAnnotation(annotations) {
  for (const annotation of Array.isArray(annotations) ? annotations : []) {
    const message = String(annotation && annotation.message || '').trim();
    const classified = /^Feldmessung:\s*([A-Z_]+)\s*[–-]\s*(.*?)\s+Nächster Schritt:\s*(.+)$/iu.exec(message);
    if (classified && KLASSEN.has(classified[1].toUpperCase())) {
      return {
        klasse: classified[1].toUpperCase(),
        text: sichererText(classified[2]),
        naechsterSchritt: sichererText(classified[3]),
      };
    }

    // Exit 1 is a measured production finding, not a failed measurement.
    if (/^Felddaten schlecht \(CrUX\)/iu.test(message)) {
      return {
        klasse: 'FELDBEFUND',
        text: sichererText(message),
        naechsterSchritt: 'CrUX-Befund und betroffene Seite im Feldbericht/Artefakt prüfen; nicht mit einem Messweg-Ausfall verwechseln.',
      };
    }

    if (/^Feldmessung hat kein Urteil abgegeben/iu.test(message)) {
      return {
        klasse: 'KEIN_URTEIL',
        text: sichererText(message),
        naechsterSchritt: 'Job-Ausgabe und Artefakt prüfen; die konkrete Ursache ist in dieser Annotation nicht klassifiziert.',
      };
    }
  }
  return null;
}

module.exports = { parseWebVitalsAnnotation, sichererText };
