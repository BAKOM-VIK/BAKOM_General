# OS-Abgleich Acta Nova GEVER → Acta Nova E-Gov

Werkzeug und Dokumentation für den Abgleich des Ordnungssystems (OS) BAKOM zwischen **Acta Nova GEVER** (Master,
synchronisiert mit StrucTool) und der Fachapplikation **Acta Nova E-Gov**.

**Status: Prototyp und Lösungsvorschlag zur Prüfung.** Der Import in Acta Nova wurde noch nicht getestet.

## Was das Werkzeug macht

Aus einem GEVER-Export und einem E-Gov-Export des Ordnungssystems erzeugt `os_abgleich.py`

1. eine **Importdatei für E-Gov** – mit den TransportIDs von E-Gov, **invertiertem aktenführendem System** (was GEVER
   an E-Gov abgetreten hat, ist in E-Gov aktiv; alles andere inaktiv) und allem Übrigen aus GEVER, soweit E-Gov den
   Wert aufnehmen kann: Aktenführungs-Metadaten (Archivwürdigkeit, Fristen, Datenschutz …), technische Einstellungen
   (Aktenzeichenbildung, Verschachtelungstiefe, «Gültig bis» …) und – mit den Gruppen-Exporten – die federführende
   Organisationseinheit. Nicht überschrieben werden «Gültig von» bestehender Positionen und die Vorlagen; Positionen,
   die es nur in E-Gov gibt, bleiben unverändert (Vorgaben von BAKOM vom 22.12.2026, seit Version 0.4.0);
2. einen **Prüfbericht** (Excel) mit jeder geplanten Änderung, einer Entscheidliste für Konfliktfälle und den
   Punkten, die ein Mensch ausdrücklich prüfen soll («Bitte prüfen»).

Das Werkzeug ändert nichts in Acta Nova. Importiert wird von Hand, nach Kontrolle des Prüfberichts.

Dazu kommt `unstimmigkeiten.py`: eine reine Bestandesaufnahme. Es schreibt eine Excel-Datei mit **allen
Unstimmigkeiten** zwischen GEVER und E-Gov, je Kategorie mit jeder betroffenen Ordnungsposition (siehe unten).

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [docs/01_Analyse.md](docs/01_Analyse.md) | Was in den Exporten steckt: Aufbau, TransportIDs, Metadaten, Unstimmigkeiten |
| [docs/02_Loesungsvorschlag.md](docs/02_Loesungsvorschlag.md) | Vorgeschlagene Regeln, Ergebnis, offene Entscheide, Annahmen, Betriebsvarianten |
| [docs/03_Anleitung_Schritt_fuer_Schritt.md](docs/03_Anleitung_Schritt_fuer_Schritt.md) | Anleitung für Anwenderinnen und Anwender (Entwurf) |
| [docs/04_Systemspezifische_Technik.md](docs/04_Systemspezifische_Technik.md) | Was aus GEVER kommt und was in E-Gov bleiben muss (Spalte für Spalte); Schutzregel; Übersetzung der Gruppen für die federführende Organisationseinheit |

## Schnellstart

Voraussetzung: Python 3.8 oder neuer. Es werden keine Zusatzpakete benötigt.

1. Die beiden Exporte des Ordnungssystems **unverändert** in den Ordner `eingang` legen – am besten zusammen mit
   den Gruppen-Exporten beider Systeme, dann wird auch die federführende Organisationseinheit übernommen.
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
| `--belassen EIGENSCHAFT` | eine Eigenschaft ausnahmsweise nicht aus GEVER übernehmen, z. B. `PublicDisclosureIntention`, `MaxSubFileNestingLevelForFile`, `ValidTo` oder `LeadingGroup` (mehrfach möglich) |
| `--referenz-erlauben WERT` | technischen GEVER-Wert freigeben, der im E-Gov-Export nicht vorkommt |

## Unstimmigkeiten-Liste

```bash
python unstimmigkeiten.py
```

liest dieselben Exporte aus `eingang` (oder `--gever`, `--egov`, `--gruppen-gever`, `--gruppen-egov`) und schreibt
`ausgabe/Unstimmigkeiten_….xlsx`:

| Blatt | Inhalt |
|---|---|
| Lesehilfe | Grundlage, Kennzahlen, Erklärung |
| Prüfung der Vorgaben | die neun Vorgaben von BAKOM (Stand 22.12.2026), an den Daten geprüft: Befund, Voraussetzung, betroffene Kategorien und Stand im Werkzeug (2 bis 9 umgesetzt, 1 offen) |
| Kategorien | alle geprüften Kategorien mit Anzahl und Anteil der unstimmigen Positionen – auch jene ohne Unstimmigkeit |
| Unstimmigkeiten | jede betroffene Position, eine Zeile je Kategorie und Position, mit Rohwert und wirksamem Wert beider Systeme |
| Ordnungssystem-Ebene | die Vorgabewerte der obersten Ebene beider Systeme – massgebend, sobald Vererbung («*») 1:1 übernommen wird |
| Gruppen | Gruppen, die in E-Gov fehlen (mit den Angaben zum Nachbilden), inaktive und nur in E-Gov vorhandene Gruppen |

Ist in einer Kategorie mehr als die Hälfte der Positionen unstimmig, zeigt das Blatt «Unstimmigkeiten» die
Unstimmigkeit an Beispielen und führt die Positionen auf, die **nicht** unstimmig sind. Das Skript ändert nichts; es
ersetzt den Prüfbericht nicht, sondern zeigt den Ist-Zustand der beiden Systeme.

## Aufbau

```
os-abgleich/
├── os_abgleich.py              das Werkzeug (eine Datei, nur Python-Standardbibliothek)
├── unstimmigkeiten.py          Bestandesaufnahme: Excel-Liste aller Unstimmigkeiten (braucht os_abgleich.py)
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
