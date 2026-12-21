# OS-Abgleich Acta Nova GEVER → Acta Nova E-Gov

Werkzeug und Dokumentation für den Abgleich des Ordnungssystems (OS) BAKOM zwischen **Acta Nova GEVER** (Master,
synchronisiert mit StrucTool) und der Fachapplikation **Acta Nova E-Gov**.

**Status: Prototyp und Lösungsvorschlag zur Prüfung.** Der Import in Acta Nova wurde noch nicht getestet.

## Was das Werkzeug macht

Aus einem GEVER-Export und einem E-Gov-Export des Ordnungssystems erzeugt `os_abgleich.py`

1. eine **Importdatei für E-Gov** – mit den TransportIDs von E-Gov, den Aktenführungs-Metadaten aus GEVER
   (Archivwürdigkeit, Fristen, Datenschutz …) und **invertiertem aktenführendem System** (was GEVER an E-Gov
   abgetreten hat, ist in E-Gov aktiv; alles andere inaktiv);
2. einen **Prüfbericht** (Excel) mit jeder geplanten Änderung und einer Entscheidliste für Konfliktfälle.

Das Werkzeug ändert nichts in Acta Nova. Importiert wird von Hand, nach Kontrolle des Prüfberichts.

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [docs/01_Analyse.md](docs/01_Analyse.md) | Was in den Exporten steckt: Aufbau, TransportIDs, Metadaten, Unstimmigkeiten |
| [docs/02_Loesungsvorschlag.md](docs/02_Loesungsvorschlag.md) | Vorgeschlagene Regeln, Ergebnis, offene Entscheide, Annahmen, Betriebsvarianten |
| [docs/03_Anleitung_Schritt_fuer_Schritt.md](docs/03_Anleitung_Schritt_fuer_Schritt.md) | Anleitung für Anwenderinnen und Anwender (Entwurf) |
| [docs/04_Systemspezifische_Technik.md](docs/04_Systemspezifische_Technik.md) | Welche Spalten in E-Gov bleiben und warum; Übersetzung der Gruppen für die federführende Organisationseinheit |

## Schnellstart

Voraussetzung: Python 3.8 oder neuer. Es werden keine Zusatzpakete benötigt.

1. Die beiden Exporte des Ordnungssystems **unverändert** in den Ordner `eingang` legen (freiwillig zusätzlich die
   Gruppen-Exporte beider Systeme, dann wird auch die federführende Organisationseinheit übernommen).
2. Unter Windows `OS-Abgleich starten.cmd` doppelklicken – oder:

```bash
python os_abgleich.py
```

3. Im Ordner `ausgabe` den Prüfbericht öffnen und kontrollieren.

Mit ausdrücklichen Angaben:

```bash
python os_abgleich.py --gever GEVER.xlsx --egov EGOV.xlsx --gruppen-gever GRUPPEN_GEVER.xlsx --gruppen-egov GRUPPEN_EGOV.xlsx --entscheide Pruefbericht_alt.xlsx --ausgabe ausgabe
```

| Option | Bedeutung |
|---|---|
| `--gever`, `--egov` | die beiden Exporte (sonst: Ordner `eingang`) |
| `--gruppen-gever`, `--gruppen-egov` | Exporte der Gruppen beider Systeme (freiwillig, nur gemeinsam): die federführende Organisationseinheit wird aus GEVER übernommen |
| `--entscheide` | Prüfbericht eines früheren Laufs mit ausgefülltem Blatt «Entscheide» (und von Hand zugeordneten Gruppen im Blatt «Gruppen») |
| `--ausgabe` | Zielordner (Standard: `ausgabe`) |
| `--belassen EIGENSCHAFT` | eine Eigenschaft ausnahmsweise nicht übernehmen, z. B. `PublicDisclosureIntention` oder `LeadingGroup` |
| `--referenz-erlauben WERT` | technischen GEVER-Wert freigeben, der im E-Gov-Export nicht vorkommt |

## Aufbau

```
os-abgleich/
├── os_abgleich.py              das Werkzeug (eine Datei, nur Python-Standardbibliothek)
├── OS-Abgleich starten.cmd     Start per Doppelklick unter Windows
├── eingang/                    hier die Exporte ablegen (nicht im Repository)
├── ausgabe/                    hier entstehen Prüfbericht und Importdatei (nicht im Repository)
├── docs/                       Analyse, Lösungsvorschlag, Anleitung
└── tests/                      automatische Tests mit künstlichen Mini-Exporten
```

Die fachlichen Regeln stehen am Anfang von `os_abgleich.py` (Abschnitt «Fachliche Regeln»).

## Tests

```bash
python -m unittest discover -s tests -v
```

Die Tests brauchen keine echten Exporte. Ist `openpyxl` installiert, dient es zusätzlich als unabhängiger zweiter
Leser zur Gegenkontrolle; ohne `openpyxl` werden diese Tests übersprungen.

## Daten

Exporte, Prüfberichte und Importdateien enthalten Geschäftsdaten und werden bewusst **nicht** ins Repository
aufgenommen (`.gitignore`).
