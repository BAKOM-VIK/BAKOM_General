# Analyse der Exporte «AN GEVER» und «AN E-Gov»

Stand: 2. Dezember 2026 · Grundlage: `AN_GEVER_30112026_132054.xlsx` und `AN_EGOV_30112026_132231.xlsx`
(beide exportiert am 30.11.2026, Transportkanal `SubjectAreaTransportChannel`).

Dieses Dokument hält fest, **was in den beiden Exporten steckt** und was daraus für den OS-Abgleich folgt.
Der daraus abgeleitete Vorschlag steht in [02_Loesungsvorschlag.md](02_Loesungsvorschlag.md).

---

## 1. Das Wichtigste in Kürze

1. **Die TransportIDs der beiden Systeme sind nicht gleich.** GEVER verwendet `ActaNova-<Nummer>-BAKOM`, E-Gov die
   blanke `<Nummer>`; später angelegte Positionen tragen in beiden Systemen GUIDs, die teils gleich, teils verschieden
   sind. Ein GEVER-Export kann deshalb **nicht direkt** in E-Gov importiert werden – E-Gov würde die Positionen nicht
   wiedererkennen, sondern doppelt anlegen. Der Abgleich muss über die **Positionsnummer** laufen, die TransportID von
   E-Gov muss erhalten bleiben.
2. **Die Spalten sind technisch nicht deckungsgleich.** Die Bewertungs-Spalten liegen in E-Gov in einem anderen
   Namensraum, vier GEVER-Spalten gibt es in E-Gov gar nicht. Auch deshalb scheitert ein Direktimport.
3. **GEVER vererbt, E-Gov schreibt aus.** GEVER führt die meisten Werte als `*` (= von der übergeordneten Position
   geerbt), E-Gov führt sie ausdrücklich. Verglichen werden müssen deshalb die **wirksamen** Werte.
4. **Die Invertierung ist im Ist-Zustand bereits weitgehend von Hand umgesetzt:** 68 GEVER-Positionen tragen den
   Vermerk «… in der Fachapplikation E-Gov geführt», in E-Gov sind 128 Positionen aktiv. Es gibt aber
   **16 Unstimmigkeiten**, die ein Mensch entscheiden muss (Kapitel 5).
5. **Die Aktenführungs-Metadaten sind auseinandergelaufen:** Die Archivwürdigkeit weicht bei 102 gemeinsamen
   Positionen ab (Endpositionen in GEVER: 263 archivwürdig, 36 Sampling/Selektion; in E-Gov: 204 bzw. 22), die
   Aufbewahrungsfrist bei 280, der Öffentlichkeitsstatus bei 276.
6. **27 Positionen fehlen in E-Gov, 15 gibt es nur in E-Gov** (eine davon aktiv: 92).
7. Das Attribut **«Geschäfte in Fachanwendung»** ist in keinem der Exporte enthalten. Erkennbar ist die Abtretung an
   E-Gov heute nur am Text in «Beschreibung Position» zusammen mit «Auswahl möglich = Nein».

---

## 2. Aufbau der Exportdateien

Beide Dateien sind gleich aufgebaut (vier Arbeitsblätter):

| Blatt | Inhalt | GEVER | E-Gov |
|---|---|---|---|
| `Inhalt` | Transportkanal, Export-Eigenschaften (JSON), Zuordnung Alias → Arbeitsblatt | – | – |
| `Ordnungsposition` | eine Zeile je OS-Position | 1345 Zeilen, 43 Spalten | 1333 Zeilen, 39 Spalten |
| `Ordnungspositionshierarchie` | das Ordnungssystem als Ganzes («BAKOM») | 1 Zeile, 48 Spalten | 1 Zeile, 38 Spalten |
| `Ordnungssystem (Standardeinstel` | systemweite Standardposition | 1 Zeile | 1 Zeile |

Beobachtungen zum Format:

- **Spaltenkopf:** erste Zeile = Anzeigename (z. B. «Auswahl möglich»), zweite Zeile (Schriftgrösse 1) = technischer
  Name (z. B. `ActaNova.Domain.Classifications.SubjectArea.CanBeSelected`). Massgebend ist der technische Name.
- **TransportID** (Spalte A) identifiziert ein Objekt über Systemgrenzen hinweg.
- **Verweise** haben die Form `<TransportID>:<Alias>`, z. B. `0:SubjectArea` (übergeordnete Position),
  `BAKOM-DIR:TenantGroup` (Organisationseinheit) oder
  `#DeletionModeClassificationType#Archivwuerdig#GEV:DeletionModeClassificationType`. Objekte ohne eigenes Blatt
  (z. B. Organisationseinheiten) müssen im Zielsystem bereits vorhanden sein.
- **`*`** bedeutet «Wert wird von der übergeordneten Position geerbt» (im Export unterstrichen dargestellt).
  Eine **leere** Zelle bedeutet «ausdrücklich kein Wert». Die Vererbungskette läuft über die übergeordneten
  Positionen bis zur Hierarchie-Zeile und von dort zur Standardposition.
- **Zelltypen:** Ja/Nein als Wahrheitswert, Fristen als Zahl, «Gültig von/bis» als Datum, alles andere als Text.
- **Positionsnummer:** steht nirgends als Ganzes. Sie ergibt sich aus der Kette
  übergeordnete Nummer + «Vorangestelltes Trennzeichen» + «Kurzbezeichnung» (z. B. `122` + `.` + `2` = `122.2`).
- **Reihenfolge:** nach Ebene sortiert (erst alle Hauptgruppen, dann Ebene 2 usw.); übergeordnete Positionen
  stehen immer vor ihren Unterpositionen.

Aus dem Blatt `Inhalt` ablesbare Export-Einstellungen (in beiden Dateien gleich):

| Einstellung | Wert |
|---|---|
| Transportkanal | `SubjectAreaTransportChannel` (ID `a4181fde-d3a1-4ce0-b879-f169f87cf6aa`) |
| `SubSubjectAreasTransportMode` (Unterpositionen) | 1 |
| `BaseDataTransportMode` (Basisdaten) | true |
| `ApplicationContextTransportMode` (Verfahrensbereich) | false |
| Inhaltsvorlagen, Prozessvorlagen, Fachdaten, Schlagworte, Verknüpfungen | 0 (nicht exportiert) |

---

## 3. Unterschiede zwischen den beiden Systemen

| Merkmal | Acta Nova GEVER | Acta Nova E-Gov |
|---|---|---|
| Anwendung laut Export | Acta Nova UVEK PRD 4.8.10323 | EGov 4.8.10374 |
| TransportID der Hierarchie | `E60B7998-…` | `6C2F5DAC-…` |
| Verfahrensbereich | `D218C573-…` | `AB323AED-…` |
| TransportID der Positionen | `ActaNova-<Nummer>-BAKOM` | `<Nummer>` |
| Namensraum der Bewertungs-Spalten | `Rubicon.Gever.Bund.Domain.Mixins.SubjectAreaDeletionMixin.*` | `Rubicon.Gever.Bund.Deletion.Domain.Mixins.SubjectAreaDeletionMixin.*` |
| Spalten nur in GEVER | «Methode Sampling / Selektion», «Status», «Standort», «Beschreibung Dossierbildung»; auf Stufe OS zusätzlich die StrucTool-Angaben (Version/Generation, Teilbestand, Departement, aktenbildende/abliefernde Stelle, Versionierungsstatus) | – |
| Abweichende Anzeigenamen (gleiche Technik) | «Beschreibung Position», «Zusatzkomponentenart», «Beschreibung Methode» | «Bemerkung», «Geschäftszeichenbildung Dossier», «Archivwürdigkeit Begründung» |
| Umgang mit Vererbung | Werte überwiegend geerbt (`*`); z. B. Datenschutz an 1247 von 1345 Positionen | Werte überwiegend ausdrücklich; z. B. Datenschutz nur an 16 von 1333 Positionen geerbt |
| Aktiv | alle 1345 Positionen aktiv | 128 aktiv, 1205 inaktiv |
| Auswahl möglich | 1034 Ja / 311 Nein | 1094 Ja / 239 Nein |

---

## 4. TransportID – was erhalten bleiben muss

| Muster | GEVER | E-Gov |
|---|---|---|
| aus der Positionsnummer gebildet | 1309 (`ActaNova-011.0-BAKOM`) | 1322 (`011.0`) |
| GUID (später angelegte Positionen) | 36 | 11 |

Abgleich über die berechnete Positionsnummer:

| Ergebnis | Anzahl | Bemerkung |
|---|---|---|
| Position in beiden Systemen | 1318 | Hierarchie (übergeordnete Position) ist bei allen identisch |
| … davon mit **gleicher** GUID in beiden Systemen | 3 | 282.4, 382.25, 601.6 – wurden offenbar früher einmal transportiert |
| … davon mit **verschiedener** GUID | 4 | 101.0, 101.1, 101.2, 101.9 – in beiden Systemen unabhängig angelegt |
| nur in GEVER | 27 | 165, 521.18, 525.32, 534, 584 (+4), 681.20–29, 681.40–49, 681.5 (+4), 681.6 (+4) |
| nur in E-Gov | 15 | 032.0–032.9 (8), 080.1, 163.4, 163.5, 281.17, 321.6, 92, 98 |

Besonderheit: Die vier Positionen 101.x sind in E-Gov anders modelliert (Kurzbezeichnung `.0` ohne Trennzeichen statt
Kurzbezeichnung `0` mit Trennzeichen `.`). Die Nummer ist dieselbe; über die TransportID oder die Kurzbezeichnung
allein wären sie nicht zuzuordnen. Seit Version 0.4.0 gleicht der Abgleich die Schreibweise an GEVER an.

**Folgerung:** Die Importdatei muss für jede bestehende Position die **E-Gov-TransportID** tragen. Am sichersten ist
es, den E-Gov-Export als Gerüst zu nehmen und nur Inhalte zu ändern.

---

## 5. Aktenführendes System – Ist-Zustand und Unstimmigkeiten

Erkennungsmerkmal in GEVER heute: «Auswahl möglich = Nein» **und** in «Beschreibung Position» der dreisprachige Vermerk
«Dossiers werden in der Fachapplikation E-Gov geführt. / Les dossiers sont gérés dans l'application E-Gov. /
I dossier vengono gestiti nell'applicazione E-Gov.»

| GEVER | Anzahl | E-Gov heute |
|---|---|---|
| Endposition, wählbar, kein Vermerk (GEVER führt) | 1021 | 997 inaktiv ✔, 24 fehlen in E-Gov noch |
| Endposition mit Vermerk E-Gov, nicht wählbar (E-Gov führt) | 66 | 65 aktiv und wählbar ✔, **1 inaktiv (451.09)** |
| Strukturknoten (hat Unterpositionen), nie wählbar | 243 | 47 aktiv (jeweils mit aktiver Unterposition ✔), 193 inaktiv, 3 fehlen in E-Gov noch. Die Knoten 314 und 451.0 tragen ebenfalls den Vermerk E-Gov. |
| Endposition, wählbar, kein Vermerk – **aber in E-Gov aktiv** | 13 | 137, 409, 410, 420, 429, 450, 452.9, 453.0, 521.9, 530, 532.20, 91, 99 |
| Endposition, nicht wählbar, **ohne** Vermerk, in E-Gov aktiv | 2 | 451.2 (in E-Gov «gültig bis 03.11.2025»), 532.9 |
| nur in E-Gov vorhanden und dort aktiv | 1 | 92 «Support und Servicemanagement» |

Die letzten drei Zeilen (16 Positionen) sind **Konflikte**: Die Angaben in GEVER und der Zustand in E-Gov passen nicht
zusammen. 13 davon sind heute in **beiden** Systemen zum Eröffnen von Dossiers nutzbar – das widerspricht dem Ziel
«eindeutiger Systembezug».

Weiteres Indiz: Bei 7 Positionen (401.9, 410, 419, 420, 429, 450, 453.0) steht in «Beschreibung Dossierbildung» der
Text «Position in eGov-BAKOM migriert und in GEVER deaktiviert», sie sind in GEVER aber weiterhin wählbar und tragen
keinen Vermerk. Fünf davon gehören zu den 13 Konflikten oben.

In E-Gov tragen 11 inaktive Positionen den umgekehrten Vermerk «Dossiers werden in GEVER geführt. …».

---

## 6. Aktenführungs-Metadaten – Einordnung der Spalten

Massgebend für die Einordnung sind die Attribute, die das BAR in StrucTool je Rubrik führt und bewertet
(Data Dictionary StrucTool, Benutzeranleitung StrucTool V6.0 vom 22.08.2026): Titel, Beschreibung Position,
federführende OE, Zusatzkomponentenart, Beschreibung Dossierbildung, Geschäfte in Fachanwendung / Bezeichnung der
Fachanwendung, Datenschutz, Klassifizierungskategorie, Öffentlichkeitsstatus (+ Begründung), Schutzfristkategorie,
Aufbewahrungsfrist, Aussonderungsfrist, Archivwürdigkeit (+ Begründung, Methode Sampling/Selektion, Text zur Methode).
Änderungen daran werden beim Abschluss der OS-Aktualisierung von StrucTool nach Acta Nova GEVER synchronisiert.

| Gruppe | Spalten (Anzeigename E-Gov) | Behandlung im Abgleich |
|---|---|---|
| **Identität / Struktur** (3) | TransportID, Ordnungspositionshierarchie, Übergeordnete Ordnungsposition | bleibt wie in E-Gov (TransportID erhalten) |
| **Positionsnummer** (2) | Kurzbezeichnung, Vorangestelltes Trennzeichen | aus GEVER übernehmen; die Positionsnummer bleibt dabei gleich (seit Version 0.4.0, Vorgabe BAKOM; zuerst: bleibt wie in E-Gov) |
| **Aktenführendes System** | Aktiv, Auswahl möglich, Bemerkung | wird berechnet (Invertierung) |
| **Aktenführungs-Metadaten** | Bezeichnung de/en/fr/it, Archivwürdigkeit, Archivwürdigkeit Begründung, Aufbewahrungsfrist, Aussonderungsfrist, Schutzfristkategorie, Öffentlichkeitsstatus Zugangsgesuch, Öffentlichkeitsstatus Begründung, Datenschutz, Klassifizierungskategorie | aus GEVER übernehmen |
| **Technische Einstellungen** (13) | Trennzeichen zwischen Subdossiers / nach Ordnungsposition, Geschäftszeichenbildung Dossier, Maximale Dossier-Verschachtelungstiefe, Standard-Verschlussvermerk, «beim Registrieren behalten», Ordner-Bearbeitung, Dokumentvorschau, Zusatzkomponentenkategorie, Gültig bis, Versteckt, Schutz, Code | aus GEVER übernehmen, wo E-Gov den Wert aufnehmen kann (seit Version 0.3.0; zuerst: bleibt wie in E-Gov). «Gültig bis» folgt GEVER auch, wo GEVER leer ist (Vorgabe BAKOM) |
| **Gültig von** (1) | Gültig von | bestehende Positionen behalten den E-Gov-Wert; neue Positionen erhalten das Datum aus GEVER (Vorgabe BAKOM) |
| **Vorlagen** (3) | Vorlage für Anlage «Kopieempfänger», für Deckblatt, für Anlage «Auflistung der Anlagen» | werden nicht transportiert (Vorgabe BAKOM) |
| **Federführende Organisationseinheit** (1) | Federführende Organisationseinheit | aus GEVER übernehmen, übersetzt über die Gruppen-Exporte; ohne diese bleibt sie wie in E-Gov |
| **Nur in GEVER vorhanden** | Methode Sampling / Selektion, Status, Standort, Beschreibung Dossierbildung | kann E-Gov nicht aufnehmen |

Die **federführende Organisationseinheit** ist ein OS-Attribut, verweist aber auf Gruppen des jeweiligen Systems.
Ohne Kenntnis der Gruppen bleibt sie deshalb, wie sie in E-Gov ist. Mit den Gruppen-Exporten beider Systeme lässt
sie sich aus GEVER übernehmen – die Gruppen tragen überwiegend dieselbe TransportID.

Die 18 Spalten der Gruppen «Technische Einstellungen», «Gültig von», «Vorlagen» und «Federführende
Organisationseinheit» galten in der ersten Fassung als «systemspezifische Technik» und blieben in E-Gov unverändert.
Sie sind in [04_Systemspezifische_Technik.md](04_Systemspezifische_Technik.md) einzeln untersucht; seither gilt der
Grundsatz «alles, wo möglich, aus GEVER», eingeschränkt durch die Vorgaben von BAKOM vom 22.12.2026
([Lösungsvorschlag](02_Loesungsvorschlag.md), Kapitel 5.1).

### Abweichungen der wirksamen Werte (1318 gemeinsame Positionen)

| Spalte | abweichend | typische Abweichung (GEVER → E-Gov heute) |
|---|---|---|
| Archivwürdigkeit | 102 | 61× archivwürdig (GEVER) ↔ nicht archivwürdig (E-Gov), 10× umgekehrt; 9× Sampling/Selektion ↔ nicht archivwürdig; 14× in E-Gov «noch nicht bewertet» |
| Aufbewahrungsfrist | 280 | 254× 10 Jahre ↔ leer; 17× 5 ↔ 10 Jahre |
| Aussonderungsfrist | 45 | 36× 5 ↔ 10 Jahre |
| Öffentlichkeitsstatus Zugangsgesuch | 276 | 237× «Zu prüfen» ↔ «Zugänglich»; 38× «Zu prüfen» ↔ «Nicht zugänglich» |
| Archivwürdigkeit Begründung / Beschreibung Methode | 235 | 208× leer ↔ Begründungstext; 27× Sampling-Regel ↔ Begründungstext/leer |
| Öffentlichkeitsstatus Begründung | 23 | leer ↔ Buchstabencode |
| Datenschutz | 11 | 10× «vertraulich» ↔ «nicht klassifiziert» (Positionen 11x) |
| Bezeichnung de / en / fr / it | 33 / 35 / 30 / 31 | Tippfehler und Präzisierungen, z. B. «Ueberzetzungen» ↔ «Übersetzungen» |
| Bemerkung / Beschreibung Position | 191 | 68× E-Gov-Vermerk, 11× GEVER-Vermerk, 112× fachliche Beschreibung nur in GEVER |
| Schutzfristkategorie, Klassifizierungskategorie | 0 | – |

---

## 7. Auffälligkeiten in den Daten

Diese Punkte sind keine Fehler des Abgleichs, sollten aber bekannt sein:

1. **Gleiches Feld, andere Bedeutung.** Die technische Spalte `ArchivalValueReasonOptional` heisst in GEVER
   «Beschreibung Methode» und enthält die Sampling-Regel (z. B. «jedes 100. Dossier», 36 Positionen). In E-Gov heisst
   sie «Archivwürdigkeit Begründung» und enthält die Begründung im Klartext (z. B. «Nachweis der Geschäftspraxis»,
   243 Positionen).
2. **Begründungscodes im falschen Feld.** In «Öffentlichkeitsstatus Begründung» stehen in beiden Systemen
   Einzelbuchstaben (N, R, E, B, Z, G, D). Sie entsprechen exakt den Begründungen der Archivwürdigkeit
   (N = Nachweis der Geschäftspraxis, R = Rechtliche Relevanz, E = Entwicklungen/Verlauf, B = Brisanz,
   Z = Zeitgenössisches Interesse, G = Gewährleistung der Rechtssicherheit) und nicht einer BGÖ-Begründung.
3. **Öffentlichkeitsstatus:** E-Gov ist differenzierter als GEVER (251× «Zugänglich», 38× «Nicht zugänglich»);
   GEVER steht fast überall auf dem StrucTool-Standardwert «Zu prüfen».
4. **Italienische Bezeichnungen** sind in beiden Systemen überwiegend französisch («Divers», «Général»).
5. **Methode Sampling/Selektion** (31× Sampling, 5× Selektion) hat in E-Gov kein Feld.
6. **Datenschutz «ConfidentialMinimum»** (10 Positionen unter 11 «Personal») kommt im E-Gov-Export nicht vor; ob
   der Wert in E-Gov existiert, ist aus dem Export nicht ersichtlich.
7. **Position 9** hat in GEVER eine Aufbewahrungsfrist von 0 Jahren.
8. **032 «Bereichsführung»** ist in GEVER eine Endposition, in E-Gov hat sie acht (inaktive) Unterpositionen.

---

## 8. Quellen

- Die beiden gelieferten Exporte (nicht im Repository abgelegt).
- Ausgangslage und Zielbild gemäss Auftrag sowie Confluence-Seite «GEVER Ordnungssystempositionen in Fachapplikation»
  (BAKOMCCG, Seite 182460709).
- Schweizerisches Bundesarchiv: [StrucTool – Strukturen erstellen und verwalten](https://www.bar.admin.ch/de/structool-strukturen-erstellen-und-verwalten),
  dort verlinkt: Benutzeranleitung StrucTool (V6.0, 22.08.2026), Data Dictionary StrucTool, Merkblätter
  Strukturerarbeitung und Bewertung, Information zum Projekt «Clearspace» (Schnittstelle StrucTool ↔ Acta Nova).
