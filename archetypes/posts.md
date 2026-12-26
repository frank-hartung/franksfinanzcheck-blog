---
title: "{{ replace .File.ContentBaseName "-" " " | title }}"
description: ""
date: {{ .Date }}
lastmod: {{ .Date }}
draft: true
author: "Frank Hartung"
tags: []
categories: ["Ratgeber"]
pillar: ""
keywords: []
kurzantwort: ""
redaktionelle_pruefung:
  risikoklasse: "standard"
  status: "ausstehend"
  aenderungsgrund: "Erstentwurf – Risikoklasse und fachliche Freigabe offen"
ai_disclosure:
  cover_ai: false # true bei KI-generiertem/fotorealistischem Cover-Bild (dann cover.ki_pruefung-Nachweis nötig)
  cover_label: "Symbolbild (KI-generiert)"
  text_ai_assisted: false # true, falls zusätzlicher Transparenzhinweis im Artikel gewünscht
  editorial_review: false # true nur mit freigegebener redaktionelle_pruefung oben – ersetzt kein Prüfsiegel
pinwand: "Finanzen | Spartipps & Tarifvergleiche"
pin_title: "{{ replace .File.ContentBaseName "-" " " | title }}"
pin_description: ""
cover:
  image: "images/covers/{{ .File.ContentBaseName }}.jpg"
  alt: "{{ replace .File.ContentBaseName "-" " " | title }}"
  caption: "Tipp von FranksFinanzcheck"
---
