# Lösungsvorschlag «OS-Abgleich GEVER → E-Gov»

Stand: 21. Dezember 2026 · Status: **Vorschlag zur Prüfung** (Human in the loop) – noch keine freigegebene Lösung.

Grundlage ist die [Analyse der Exporte](01_Analyse.md). Dieses Dokument beschreibt

1. die vorgeschlagenen (teil)automatisierten Manipulationen,
2. was sie mit den vorliegenden Exporten bewirken,
3. welche Entscheide ein Mensch treffen muss,
4. welche Annahmen nur ein Testimport bestätigen kann,
5. die Varianten für den späteren Betrieb.

Der Vorschlag ist als lauffähiger Prototyp umgesetzt (`os_abgleich.py`). Er verändert **nichts in Acta Nova**; er
erzeugt eine Importdatei und einen Prüfbericht. Importiert wird von Hand, nach Kontrolle.

---

## 1. Grundidee

```
 GEVER-Export ─┐
               ├─►  os_abgleich.py  ─►  Prüfbericht.xlsx      (Kontrolle + Entscheide durch Mensch)
 E-Gov-Export ─┘                    ─►  AN_EGOV_IMPORT.xlsx   (Importdatei für E-Gov)
                        ▲
        ausgefüllte Entscheide (Prüfbericht des Vorlaufs)
```

- **GEVER ist die Quelle** (Master, synchronisiert mit StrucTool) – für **alles, was E-Gov aufnehmen kann**:
  Aktenführungs-Metadaten, technische Einstellungen und, mit den Gruppen-Exporten, die federführende
  Organisationseinheit. In E-Gov bleibt nur, was GEVER nicht liefern kann (R5).
- **Der E-Gov-Export ist das Gerüst** der Importdatei: Blätter, Spalten, TransportIDs und Formatierung bleiben, wie
  E-Gov sie exportiert hat. Geändert werden nur einzelne Zellen im Blatt «Ordnungsposition»; neue Positionen werden
  unten angehängt. Alles Unveränderte bleibt **bytegenau** erhalten.
- **Im Zweifel wird nichts abgeschaltet.** Wo GEVER und E-Gov sich widersprechen, bleibt E-Gov vorerst unverändert,
  und der Fall erscheint auf einer Entscheidliste.
- **Jede Änderung ist nachvollziehbar:** Der Prüfbericht listet jede geänderte Zelle mit vorher/nachher und Regel.

---

## 2. Die vorgeschlagenen Manipulationen (Regeln)

### R1 – Zuordnung über die Positionsnummer, TransportID von E-Gov bleibt

Für jede Position wird aus der Hierarchie die Positionsnummer berechnet (z. B. `122.2`). GEVER- und E-Gov-Zeile mit
derselben Nummer gehören zusammen – unabhängig von der TransportID. Bestehende E-Gov-Positionen behalten TransportID,
übergeordnete Position, Kurzbezeichnung und Trennzeichen unverändert und bleiben in derselben Zeile.

### R2 – Invertierung des aktenführenden Systems

Eine GEVER-Position gilt als **an E-Gov abgetreten**, wenn sie selbst markiert ist, d. h. wenn

- «Beschreibung Position» den Vermerk «… Fachapplikation E-Gov …» enthält (heutiger Stand), **oder**
- eine Spalte «… Fachanwendung …» bzw. «Standort» den Wert «E-Gov» enthält (vorbereitet für den Fall, dass GEVER die
  StrucTool-Attribute «Geschäfte in Fachanwendung» / «Bezeichnung der Fachanwendung» künftig exportiert).

| Zustand in GEVER (Endposition) | Führung | Ergebnis in E-Gov |
|---|---|---|
| Auswahl möglich = Nein **und** Markierung E-Gov | E-Gov führt | **Aktiv = Ja, Auswahl möglich = Ja** |
| Auswahl möglich = Ja, keine Markierung | GEVER führt | **Aktiv = Nein** (Auswahl möglich bleibt, wie es ist) |
| Auswahl möglich = Nein, keine Markierung | in GEVER gesperrt | Aktiv = Nein |
| Markierung E-Gov, aber Auswahl möglich = Ja | unklar | Konflikt → bleibt unverändert |
| Position in GEVER inaktiv | – | Aktiv = Nein |
| **Strukturknoten** (hat Unterpositionen) | – | Aktiv = Ja, sobald mindestens eine Unterposition aktiv ist; Auswahl möglich = Nein |

Wäre nach diesen Regeln eine heute **aktive** E-Gov-Position zu deaktivieren, wird sie **nicht** automatisch
deaktiviert, sondern als Konflikt gemeldet (Kapitel 4). Eine Position wie **122.2** (GEVER führt) bleibt in E-Gov
inaktiv – obwohl sie in GEVER aktiv ist. Genau das unterscheidet den Abgleich von einem Direktimport.

### R3 – Bemerkung

- «Beschreibung Position» aus GEVER wird nach E-Gov «Bemerkung» übernommen, **ohne** die Zeilen mit dem Vermerk
  «… in der Fachapplikation E-Gov geführt» (der Vermerk wäre in E-Gov selbst sinnlos).
- Führt neu E-Gov eine Position, wird ein dort allenfalls vorhandener Vermerk «… in GEVER geführt» entfernt.
- Bestehende Vermerke «… in GEVER geführt» an inaktiven E-Gov-Positionen bleiben stehen; neue werden nicht gesetzt.

### R4 – Aktenführungs-Metadaten aus GEVER

Betroffene Spalten: Bezeichnung (de/en/fr/it), Archivwürdigkeit, Archivwürdigkeit Begründung (in GEVER: Beschreibung
Methode), Aufbewahrungsfrist, Aussonderungsfrist, Schutzfristkategorie, Öffentlichkeitsstatus Zugangsgesuch,
Öffentlichkeitsstatus Begründung, Datenschutz, Klassifizierungskategorie.

1. Massgebend ist der **wirksame** GEVER-Wert (Vererbung `*` aufgelöst).
2. Geschrieben wird nur, wenn der in E-Gov wirksame Wert sonst abweichen würde (möglichst wenige Änderungen).
3. **Ein leerer GEVER-Wert löscht nichts.** Hat GEVER keinen Wert, bleibt der E-Gov-Wert stehen.
4. **Verweise werden nur geschrieben, wenn E-Gov sie kennt.** Kommt ein GEVER-Wert (z. B. eine Datenschutzstufe) im
   E-Gov-Export nirgends vor, wird er nicht übernommen und gemeldet; er kann ausdrücklich freigegeben werden
   (`--referenz-erlauben`).
5. **Keine Nebenwirkungen durch Vererbung.** Ändert sich eine übergeordnete Position, werden erbende Unterpositionen
   (`*`) so gesetzt, dass ihr wirksamer Wert stimmt bzw. – wo GEVER nichts vorgibt oder die Position nur in E-Gov
   existiert – gleich bleibt.
6. Einzelne Spalten lassen sich bei Bedarf ausnehmen (`--belassen EIGENSCHAFT`).

### R5 – Technische Einstellungen: ebenfalls aus GEVER, wo E-Gov den Wert aufnehmen kann

Seit Version 0.3.0 gilt der Grundsatz **«alles, wo möglich, aus GEVER»** auch für die 17 technischen Spalten:
Trennzeichen und Geschäftszeichenbildung, maximale Verschachtelungstiefe, Verhaltens-Einstellungen, Vorlagen,
Gültig von/bis. Es gelten dieselben Regeln wie in R4 (wirksamer Wert, leerer GEVER-Wert löscht nichts, Verweise nur,
wenn E-Gov sie kennt, keine Nebenwirkungen durch Vererbung). Dazu kommt eine **Schutzregel**:

> Aus GEVER wird nichts übernommen, was eine in E-Gov **aktive** Position einschränkt: Die Position wird nicht
> versteckt, ihre Gültigkeit beginnt nicht später und endet nicht früher. Solche Fälle werden gemeldet statt
> geschrieben – derselbe Grundsatz wie bei «Aktiv»: im Zweifel nichts abschalten.

In E-Gov bleibt damit nur noch, was GEVER nicht liefern kann:

| Bleibt in E-Gov | Warum |
|---|---|
| TransportID, Ordnungspositionshierarchie, übergeordnete Position | Verweise auf Objekte des jeweiligen Systems |
| Kurzbezeichnung, vorangestelltes Trennzeichen | bilden die Positionsnummer, über die zugeordnet wird; sie ist in beiden Systemen gleich |
| Vorlage «Kopieempfänger» | die GEVER-Vorlage gibt es in E-Gov nicht (wird gemeldet; mit `--referenz-erlauben` freigebbar) |
| Werte, die GEVER leer lässt | ein leerer GEVER-Wert löscht nichts (heute z. B. 4× «Gültig bis») |
| Blätter «Inhalt», «Ordnungspositionshierarchie», «Ordnungssystem (Standardeinstellung)» | beschreiben das System selbst; wirksame Werte werden an den Positionen gesetzt |

«Aktiv», «Auswahl möglich» und die Bemerkung kommen weiterhin nicht 1:1 aus GEVER, sondern werden invertiert bzw.
bereinigt (R2, R3) – das ist der Zweck des Abgleichs. Der Prüfbericht zeigt im Blatt «Vergleich mit GEVER» für jede
Spalte, an wie vielen Positionen E-Gov nach dem Abgleich mit GEVER übereinstimmt und weshalb an den übrigen nicht.
Einzelheiten je Spalte: [04_Systemspezifische_Technik.md](04_Systemspezifische_Technik.md).

### R5a – Federführende Organisationseinheit (mit Gruppen-Exporten)

Werden die **Gruppen-Exporte beider Systeme** mitgegeben, wird die federführende OE aus GEVER übernommen und dabei
über eine Übersetzungstabelle der Gruppen (Blatt «Gruppen») in die Gruppen von E-Gov übersetzt. Der E-Gov-Wert
bleibt, wenn die Gruppe in E-Gov fehlt oder inaktiv ist oder wenn E-Gov eine eigene Untergruppe der GEVER-Gruppe
verwendet. Der letzte Fall erhält einen **Prüfvermerk**: Ein Mensch soll bestätigen, dass die Untergruppe richtig
ist. Ohne Gruppen-Exporte lässt sich nicht prüfen, ob es eine Gruppe in E-Gov gibt und ob sie aktiv ist; dann bleibt
die federführende OE, wie sie in E-Gov ist.

### R6 – Neue Positionen

Positionen, die es in GEVER gibt, in E-Gov aber noch nicht, werden als neue Zeilen angehängt (übergeordnete vor
untergeordneten): Struktur, Metadaten und technische Einstellungen aus GEVER, Status gemäss R2 (in der Regel
inaktiv). Technische Einstellungen bleiben «geerbt» (`*`), wo das Geerbte dem GEVER-Wert entspricht; nur
Abweichungen werden ausdrücklich gesetzt. Als TransportID wird die GEVER-GUID übernommen
(bzw. die Nummer, falls die GEVER-TransportID dem Muster `ActaNova-<Nummer>-BAKOM` folgt). Ist die TransportID in
E-Gov schon an anderer Stelle vergeben (Position in GEVER verschoben/umnummeriert?), wird **nichts** angelegt und der
Fall gemeldet.

### R7 – Nur in E-Gov vorhandene Positionen

Bleiben unverändert und werden aufgelistet. Ist eine davon aktiv, erscheint sie auf der Entscheidliste.

### Was der Abgleich bewusst nicht tut

- nichts löschen, nichts verschieben oder umnummerieren,
- die Einstellungen am Ordnungssystem selbst (Blätter «Ordnungspositionshierarchie» und «Standardeinstellung»)
  verändern – abweichende wirksame Werte werden an den obersten Positionen gesetzt, alles darunter erbt,
- die Schreibweise der Positionsnummer von 101.0–101.9 angleichen (E-Gov: `.0` ohne Trennzeichen; GEVER: `0` mit
  Trennzeichen `.` – die Nummer ist dieselbe),
- die vier GEVER-Spalten ohne Gegenstück in E-Gov («Methode Sampling / Selektion», «Status», «Standort»,
  «Beschreibung Dossierbildung») übertragen,
- GEVER oder StrucTool verändern.

---

## 3. Ergebnis mit den Exporten vom 30.11.2026

| Kennzahl | Wert |
|---|---|
| Positionen GEVER / E-Gov | 1345 / 1333 |
| in beiden Systemen (über Nummer zugeordnet) | 1318 |
| neue Positionen für E-Gov (alle inaktiv) | 27 |
| nur in E-Gov (bleiben unverändert) | 15 |
| von E-Gov geführte Endpositionen laut GEVER | 66 |
| aktive Positionen in E-Gov vorher → nachher | 128 → 129 |
| bestehende Positionen, die aktiviert werden | 1 (451.09) |
| bestehende Positionen, die deaktiviert werden | **0** |
| geänderte Zellen in bestehenden Positionen, ohne Gruppen-Exporte | 808 (in 559 Positionen; 184 Zellen an 107 in E-Gov aktiven Positionen) |
| geänderte Zellen in bestehenden Positionen, mit Gruppen-Exporten | **1050** (in 564 Positionen; 230 Zellen an 108 in E-Gov aktiven Positionen) |
| offene Entscheide | 16 |

Geänderte Zellen nach Spalte (in Klammern: davon an Positionen, die in E-Gov aktiv sind):

| Spalte | Zellen | Was sich ändert |
|---|---|---|
| Öffentlichkeitsstatus Zugangsgesuch | 282 (47) | 236× «Zugänglich» → «Zu prüfen», 38× «Nicht zugänglich» → «Zu prüfen», 1× umgekehrt, 7× nur fixiert |
| Bemerkung | 112 (10) | fachliche Beschreibungen aus GEVER |
| Archivwürdigkeit | 102 (13) | u. a. 61× nicht archivwürdig → archivwürdig, 10× umgekehrt, 9× → Sampling/Selektion, 9× «noch nicht bewertet» → nicht archivwürdig |
| Bezeichnung de / en / fr / it | 33 / 35 / 30 / 31 (2 / 3 / 2 / 3) | Titel gemäss GEVER |
| Aufbewahrungsfrist | 36 (23) | 17× 10 → 5 Jahre, 4× 5 → 10 Jahre, 10× bisher leer, 5× nur fixiert |
| Aussonderungsfrist | 36 (32) | 10 → 5 Jahre |
| Archivwürdigkeit Begründung | 27 (5) | Sampling-Regel aus GEVER («jedes 100. Dossier» …) ersetzt Begründungstext bzw. füllt leere Zelle |
| Auswahl möglich | 3 (0) | Strukturknoten 50, 681.2, 681.4 → Nein |
| Datenschutz | 1 (0) | 113.1 → Personendaten |
| Aktiv | 1 (1) | 451.09 → Ja |
| **Gültig von** (neu, R5) | 56 (37) | 47× 19.11.2023 → 11.05.2012, 6× 25.02.2023 → 11.05.2012, 1× 25.02.2023 → 24.02.2023 (583.21), 2× bisher leer; die Gültigkeit beginnt überall früher, nie später |
| **Maximale Dossier-Verschachtelungstiefe** (neu, R5) | 23 (6) | 8 oberste Positionen (0–6, 9) erhalten «5», alles darunter erbt; 15 nur in E-Gov vorhandene Positionen werden fest auf «leer» gesetzt |
| **Federführende Organisationseinheit** (nur mit Gruppen-Exporten, R5a) | 242 (46) | 235 bisher leere Zellen – fast nur Strukturknoten – erhalten die Gruppe aus GEVER, an 6 Positionen wechselt die Gruppe, 163.5 wird fest auf «leer» gesetzt |

Die vollständige Liste (jede Zelle, vorher/nachher, Regel) steht im Prüfbericht.

**Technische Einstellungen (R5):** Von den 17 Spalten ändern nur zwei etwas, zusammen 79 Zellen. Die übrigen 15
sind in beiden Systemen bereits wirksam gleich bzw. können nicht übernommen werden (Vorlage «Kopieempfänger»:
Verweis in E-Gov unbekannt; «Gültig bis»: in GEVER leer). Die Schutzregel greift mit den vorliegenden Exporten in
keinem Fall. Die 27 neuen Positionen erben die technischen Einstellungen; einzig 584 erhält – wie in GEVER – ein
leeres «Trennzeichen nach Ordnungsposition» (wird gemeldet).

**Federführende Organisationseinheit (R5a), mit den Gruppen-Exporten vom 02.12.2026:** 26 der 27 neuen Positionen
werden mit federführender OE angelegt. Nicht übernommen wird sie an 5 Positionen (Gruppe fehlt in E-Gov) und an
3 Positionen mit E-Gov-eigener Untergruppe (314.1, 314.2, 409 – mit Prüfvermerk). Einzelheiten:
[04_Systemspezifische_Technik.md](04_Systemspezifische_Technik.md), Kapitel 5.

**Was nach dem Abgleich noch von GEVER abweicht** (Blatt «Vergleich mit GEVER», mit Gruppen-Exporten):

| Spalte | Positionen | Grund |
|---|---|---|
| Vorlage «Kopieempfänger» | 1345 | Vorlage gibt es in E-Gov nicht |
| Archivwürdigkeit Begründung | 208 | GEVER leer – E-Gov-Wert bleibt |
| Öffentlichkeitsstatus Begründung | 23 | GEVER leer – E-Gov-Wert bleibt |
| Datenschutz | 10 | Stufe «ConfidentialMinimum» in E-Gov nicht nachgewiesen (E6) |
| Aussonderungsfrist | 9 | GEVER leer – E-Gov-Wert bleibt |
| Federführende Organisationseinheit | 8 | 5× Gruppe fehlt in E-Gov, 3× E-Gov-eigene Untergruppe |
| Gültig bis | 4 | GEVER leer – E-Gov-Wert bleibt |
| Kurzbezeichnung / vorangestelltes Trennzeichen | 4 | 101.0–101.9: andere Schreibweise, gleiche Nummer |

Alle übrigen Spalten stimmen an allen 1345 GEVER-Positionen wirksam mit GEVER überein.

---

## 4. Human in the loop

### 4.1 Der Prüfbericht

| Blatt | Inhalt |
|---|---|
| Übersicht | Eingaben, Kennzahlen, Ergebnis der Selbsttests |
| **Entscheide** | Konfliktfälle mit gelber Spalte «Entscheid» (Auswahlliste) |
| **Gruppen** | nur mit Gruppen-Exporten: Übersetzung der Organisationseinheiten GEVER → E-Gov, gelbe Spalte für Zuordnungen von Hand |
| Statusänderungen | alle Änderungen an «Aktiv» / «Auswahl möglich» und alle neuen Positionen |
| Positionen | alle Positionen mit Zustand GEVER, E-Gov vorher/nachher, Begründung |
| Änderungsmuster | verdichtet: welche Wertänderung kommt wie oft vor |
| Zelländerungen | jede geänderte Zelle |
| Neue Positionen / Nur in E-Gov | die betreffenden Positionen |
| Hinweise | Auffälligkeiten, nicht Übertragbares, Nacharbeiten. Zuoberst und als **«Bitte prüfen»** gekennzeichnet: alles, was ein Mensch ausdrücklich beurteilen soll (z. B. Prüfvermerke zu E-Gov-eigenen Untergruppen); der Rest ist «zur Kenntnis» |
| Vergleich mit GEVER | je Spalte: Wo stimmt E-Gov nach dem Abgleich mit GEVER überein, wo nicht – und weshalb? |
| Spaltenregeln | welche Spalte wie behandelt wird |

### 4.2 Entscheide

Konflikte entscheidet der Mensch je Position in der Spalte «Entscheid»:

| Entscheid | Wirkung in E-Gov |
|---|---|
| **E-Gov führt** | Position wird/bleibt aktiv und wählbar. Der Bericht erinnert daran, GEVER/StrucTool nachzuführen (Auswahl möglich = Nein, Markierung E-Gov). |
| **GEVER führt** | Position wird deaktiviert; Strukturknoten ohne aktive Unterposition werden mit deaktiviert. |
| **belassen** | Position bleibt, wie sie ist; der Konflikt gilt als zur Kenntnis genommen. |
| *(leer)* | Position bleibt, wie sie ist; der Konflikt bleibt offen. |

Der ausgefüllte Prüfbericht wird beim nächsten Lauf mitgegeben; die Entscheide erscheinen im neuen Bericht wieder
(Gedächtnis über mehrere Läufe). Entscheide für Positionen ohne Konflikt werden ignoriert und gemeldet – massgebend
bleibt GEVER. **Die saubere Lösung ist immer, die Angabe in GEVER/StrucTool zu korrigieren;** dann verschwindet der
Konflikt von selbst.

Konfliktarten: K1 in GEVER wählbar, in E-Gov aktiv · K2 in GEVER gesperrt ohne Markierung, in E-Gov aktiv ·
K3 Markierung E-Gov, aber in GEVER wählbar · K4 nur in E-Gov und dort aktiv · K5 in GEVER inaktiv, in E-Gov aktiv ·
K6 in GEVER Strukturknoten, in E-Gov aktive Endposition.

---

## 5. Offene Entscheide an BAKOM

| Nr. | Frage | Vorschlag |
|---|---|---|
| E1 | **16 Konfliktpositionen:** 137, 409, 410, 420, 429, 450, 452.9, 453.0, 521.9, 530, 532.20, 91, 99 (K1), 451.2, 532.9 (K2), 92 (K4) – welches System führt? | Je Position entscheiden; für «E-Gov führt» GEVER/StrucTool nachführen. Hinweis: bei 410, 420, 429, 450, 453.0 steht in «Beschreibung Dossierbildung» bereits «nach eGov migriert». |
| E2 | **Öffentlichkeitsstatus:** GEVER (fast überall «Zu prüfen») würde 274 differenziertere E-Gov-Werte überschreiben, 45 davon an aktiven Positionen. | Fachlich klären, welcher Stand gilt. Bis dahin Spalte ausnehmen (`--belassen PublicDisclosureIntention`). |
| E3 | **«Archivwürdigkeit Begründung»** bedeutet in GEVER «Beschreibung Methode». An 27 Positionen würde die Sampling-Regel den Begründungstext ersetzen (208 Begründungen bleiben). | Übernehmen – die Sampling-Regel wird bei der Aussonderung gebraucht. |
| E4 | **Nicht übertragbare GEVER-Angaben** («Methode Sampling / Selektion» an 36 Positionen, «Beschreibung Dossierbildung»). | Vorerst weglassen. Alternative: Methode dem Text voranstellen («Sampling: jedes 100. Dossier»). |
| E5 | **Federführende Organisationseinheit:** ohne Gruppen-Exporte bleibt sie wie in E-Gov; mit Gruppen-Exporten wird sie aus GEVER übernommen. Offen sind zwei Gruppen ohne Entsprechung in E-Gov, die Frage RA-AR oder RA-RM bei 583.2x und die Bestätigung der drei E-Gov-eigenen Untergruppen (Prüfvermerk). | Mit Gruppen-Exporten arbeiten; offene Punkte S1–S4 und S9 in [04_Systemspezifische_Technik.md](04_Systemspezifische_Technik.md). |
| E13 | **Technische Einstellungen aus GEVER:** Die maximale Verschachtelungstiefe 5 und «Gültig von» gemäss GEVER gelten neu auch in E-Gov. | So belassen (Grundsatz «alles aus GEVER»). Wer eine Spalte ausnehmen will: `--belassen`; offene Punkte S5 und S10 in [04_Systemspezifische_Technik.md](04_Systemspezifische_Technik.md). |
| E6 | **Datenschutzstufe «ConfidentialMinimum»** (10 Positionen unter 11 «Personal») ist im E-Gov-Export nicht nachweisbar. | Bei BIT klären, ob der Wert in E-Gov existiert; dann freigeben. Die Positionen sind in E-Gov inaktiv. |
| E7 | **Titel an aktiven E-Gov-Positionen** ändern sich: 531.1 «Amateurfunk RTG/RTF» → «Ausweis Amateurfunk», 452.11 (Schreibweise). | Prüfen, welcher Titel richtig ist; falls E-Gov, zuerst in GEVER/StrucTool korrigieren. |
| E8 | **15 Positionen nur in E-Gov** (032.0–032.9, 080.1, 163.4, 163.5, 281.17, 321.6, 92, 98). | Ins OS aufnehmen oder in E-Gov bereinigen; der Abgleich fasst sie nicht an. |
| E9 | **Markierung der Abtretung:** Heute nur über den Text in «Beschreibung Position» erkennbar. Wird «Geschäfte in Fachanwendung» / «Bezeichnung der Fachanwendung» künftig nach GEVER synchronisiert und exportiert? | Mit BAR/ISCeco klären (Projekt Clearspace). Der Wortlaut des Vermerks sollte bis dahin verbindlich festgelegt werden. |
| E10 | **TransportID neuer Positionen:** GEVER-GUID übernehmen? | Ja – so stimmen die IDs künftig in beiden Systemen überein. |
| E11 | **Betriebsvariante** und Zuständigkeit (Kapitel 7). | Kurzfristig Variante A. |
| E12 | **Dürfen die Exporte im Git-Repository abgelegt werden?** Sie enthalten interne Angaben (u. a. den Namen der exportierenden Person). | Bis zum Entscheid nicht ablegen (aktueller Stand). |

### 5.1 Vorgaben von BAKOM vom 22.12.2026 – geprüft, noch nicht umgesetzt

Am 22.12.2026 hat BAKOM neun Vorgaben zu den Regeln gemacht. Sie sind an den Exporten geprüft; Befund und alle
betroffenen Positionen stehen in der Unstimmigkeiten-Liste (`unstimmigkeiten.py`, Blätter «Prüfung der Vorgaben»
und «Unstimmigkeiten»). **Das Werkzeug rechnet weiterhin nach den Regeln aus Kapitel 2.** Umgesetzt wird erst nach
Freigabe; wo eine Vorgabe den Regeln aus Kapitel 2 widerspricht, gilt dann die Vorgabe.

| Nr. | Vorgabe | Prüfergebnis | Heute im Werkzeug |
|---|---|---|---|
| 1 | Vererbung nicht auflösen, sondern direkt aus GEVER übernehmen | machbar mit Voraussetzung – **offen, wird später geklärt** (siehe unten) | löst die Vererbung auf (R4) |
| 2 | «Gültig bis» wie in GEVER überall leer | machbar: 4 Enddaten in E-Gov würden gelöscht (583.0, 583.1, 583.9 inaktiv; 451.2 aktiv, nicht wählbar) | Enddaten bleiben |
| 3 | «Gültig von»: bestehende Positionen nicht überschreiben, neue aus GEVER | machbar; 25 der 27 neuen Positionen haben in GEVER kein Datum und würden ohne angelegt | überschreibt 56 bestehende |
| 4 | Maximale Verschachtelungstiefe aus GEVER | machbar; wo der Wert in E-Gov steht, hängt von Vorgabe 1 ab | setzt 5 an den 8 obersten Positionen |
| 5 | Kurzbezeichnung und vorangestelltes Trennzeichen aus GEVER | machbar: betrifft 101.0–101.9, die Nummern bleiben gleich | bleibt wie in E-Gov |
| 6 | Vorlage aus GEVER ignorieren (nicht transportieren) | machbar | wird geprüft und gemeldet |
| 7 | Die zwei fehlenden Gruppen werden von Hand nachgebildet; die federführende OE kommt aus GEVER | machbar: Kurzbezeichnung und Bezeichnung genau wie in GEVER, Gruppe aktiv, danach neuer Gruppen-Export aus E-Gov | unverändert |
| 8 | Gruppe ohne Entsprechung oder Entsprechung inaktiv: Punkt für die Human Review | machbar: heute 5 Positionen (070, 071, 072, 079, 165) | Hinweis je Gruppe, noch nicht je Position |
| 9 | Positionen, die es in GEVER so nicht gibt: im Prüfbericht anzeigen, nicht a priori ändern | machbar: 15 Positionen nur in E-Gov, dazu 032, 681.2, 681.4 mit anderer Struktur | setzt dort 28 geerbte Zellen fest |

**Vorgabe 1 – was später zu klären ist**

Hintergrund: GEVER erbt fünf Werte von ganz oben (Ordnungssystem bzw. Standardeinstellung), E-Gov liefert dort
andere. Werden die `*` 1:1 übernommen, ohne das auszugleichen, erhalten in E-Gov 1312 Positionen kein Trennzeichen
nach der Ordnungsposition mehr (127 davon aktiv), 1319 kein Trennzeichen zwischen Subdossiers, 1345 keine
Verschachtelungstiefe, 1077 den Öffentlichkeitsstatus «NoFreedomOfInformationAct» statt «Zu prüfen» und 635 keine
Aufbewahrungsfrist. Allein wegen der verschieden gespeicherten Vererbung ändern sich rund 12'700 Zellen
bestehender Positionen (heute: 1050).

1. **Wo stehen die fünf Vorgabewerte in E-Gov?**
   - *an den 8 obersten Positionen (0–6, 9), alles darunter erbt wie in GEVER* – 39 Zellen weichen dann vom
     GEVER-Rohwert ab; das Werkzeug ändert weiterhin nur Positionen. Nachgerechnet: alle wirksamen Werte gleich wie in
     GEVER. **Empfehlung.**
   - *am Ordnungssystem, über die Importdatei gesetzt* – alle Positionen roh gleich wie in GEVER. Nimmt der Import
     diese eine Zeile nicht an, fehlen die Trennzeichen; das zeigt erst der Testimport.
   - *am Ordnungssystem, vorher von Hand gesetzt* – das Werkzeug prüft dann nur, ob oben dasselbe steht wie in GEVER.
2. **Was gilt, wo GEVER leer ist und E-Gov einen Wert hat?** Betroffen: 208 Begründungen der Archivwürdigkeit,
   23 Begründungen zum Öffentlichkeitsstatus, 9 Aussonderungsfristen. Empfehlung: Der E-Gov-Wert bleibt und wird als
   bewusste Abweichung ausgewiesen («Gültig bis» wird gemäss Vorgabe 2 in jedem Fall geleert).
3. **Was gilt für die 15 Positionen, die es nur in E-Gov gibt?** Bleiben ihre Zeilen unangetastet (Vorgabe 9), erben
   sie neu von der übergeordneten Position: 25 wirksame Werte ändern sich. Bei 92 «Support und Servicemanagement»,
   der einzigen aktiven, würde die Aufbewahrungsfrist von leer auf 0 und die Archivwürdigkeit von «noch nicht
   bewertet» auf «nicht archivwürdig» wechseln. Empfehlung: bei 92 die bisher geerbten Werte fest eintragen, die
   14 inaktiven unangetastet lassen, alle 15 unter «Bitte prüfen» ausweisen. Diese Frage stellt sich mit Vorgabe 9
   auch dann, wenn Vorgabe 1 nicht umgesetzt wird.

---

## 6. Annahmen, die nur ein Testimport bestätigen kann

Der Import selbst konnte nicht getestet werden. Der Vorschlag beruht auf folgenden Annahmen:

| Nr. | Annahme | Woran man es beim Test erkennt |
|---|---|---|
| A1 | Der Import ordnet über die TransportID zu: bestehende Positionen werden aktualisiert, unbekannte neu angelegt, nicht enthaltene bleiben unberührt. | Anzahl Positionen nach dem Import = 1360; keine Doppel. |
| A2 | `*` heisst «von der übergeordneten Position geerbt», eine leere Zelle heisst «kein Wert». | Stichprobe an 92 (Aufbewahrungsfrist bleibt leer) und 583.21 (Öffentlichkeitsstatus bleibt «Zugänglich»). |
| A3 | Eine geänderte Exportdatei wird als Import akzeptiert (Blatt «Inhalt» unverändert). | Import läuft ohne Fehlermeldung. |
| A4 | Neue Positionen lassen sich per Import mit vorgegebener TransportID anlegen. | 27 neue, inaktive Positionen vorhanden. |
| A5 | Bestehende Dossiers behalten ihre Metadaten; die Positionswerte gelten für neu eröffnete Dossiers. | Stichprobe an einem bestehenden Dossier. |
| A6 | Ein Re-Import des ursprünglichen E-Gov-Exports stellt die alten Werte wieder her (Rückweg). | In der Testumgebung ausprobieren. |
| A7 | Eine federführende OE an Strukturknoten hat in E-Gov keine Nebenwirkung auf Zugriffe oder Abläufe (nur mit Gruppen-Exporten relevant). | Stichprobe an einem aktiven Knoten, z. B. 45: Sehen und nutzen die bisherigen Benutzer die Unterpositionen wie zuvor? |
| A8 | Die Verschachtelungstiefe lässt sich je Position setzen und vererbt sich wie die übrigen Spalten (in GEVER sitzt der Wert am Ordnungssystem). | An einer Position unter 5 zeigt E-Gov «5»; ein sechstes Subdossier-Niveau wird abgelehnt. Vorher prüfen, ob E-Gov bereits tiefer verschachtelte Dossiers hat. |
| A9 | Ein früheres «Gültig von» hat keine Wirkung auf bestehende Dossiers. | Stichprobe an 521.13 (19.11.2023 → 11.05.2012): Dossiers und Auswahl der Position unverändert. |

**Vorschlag für den Test:** Import zuerst in einer E-Gov-Test-/Abnahmeumgebung. Danach neuen E-Gov-Export ziehen
und den Abgleich nochmals laufen lassen: Er muss **0 geänderte Zellen und 0 neue Positionen** melden. Dieser
Kontrolllauf prüft A1–A4 auf einen Schlag.

---

## 7. Varianten für den Betrieb

Die Regeln sind in allen Varianten dieselben; es geht nur darum, **wo** sie ausgeführt werden.

| Variante | Braucht am Arbeitsplatz | Stand | Eignung für wenig geübte Anwender | Bemerkung |
|---|---|---|---|---|
| **A – Python-Skript lokal** | Python 3.8+ (keine Zusatzpakete) | vorhanden (Prototyp) | gut: zwei Dateien in einen Ordner legen, Doppelklick | Python muss installiert werden dürfen. |
| **B – Ausführung in Claude Code (Cloud)** | nur Browser | so ist der Prototyp entstanden | mittel | Exporte verlassen das Bundesnetz – Datenschutz/ISG beurteilen. |
| **C – Browser-Werkzeug (eine HTML-Datei, läuft lokal)** | nur Browser, keine Installation | Portierung nötig | sehr gut | Gleiche Logik in JavaScript; Daten bleiben auf dem Gerät. |
| **D – PowerShell-Skript** | Windows-Bordmittel | Portierung nötig | gut | Ausführungsrichtlinien der Arbeitsplätze prüfen. |
| **E – Excel von Hand (SVERWEIS / Power Query)** | Excel | nicht empfohlen | schlecht | Vererbung, Baumlogik und formatgetreues Schreiben sind von Hand fehleranfällig. |
| **F – im Produkt (Rubicon / ISCeco / BIT)** | – | ausserhalb BAKOM | – | Langfristig die sauberste Lösung; als Anforderung einbringen. |

**Empfehlung:** kurzfristig **A** (ist fertig und getestet). Falls Python an den Arbeitsplätzen nicht möglich ist,
**C**; die vorhandenen Testfälle dienen dann als Abnahmekriterium für die Portierung.

---

## 8. Qualitätssicherung des Prototyps

- **14 Selbsttests bei jedem Lauf** (15 mit Gruppen-Exporten): Die erzeugte Importdatei wird wieder eingelesen und
  geprüft (u. a. TransportIDs und Struktur erhalten, alle GEVER-Positionen vorhanden, wirksame Metadaten und
  technische Einstellungen = GEVER, belassene Spalten unverändert, Schutzregel eingehalten, genau die gemeldeten
  Zellen geändert, Invertierungsregeln, Datentypen, übrige Dateiteile bytegenau, nur in E-Gov vorhandene und aktive
  Gruppen). Schlägt ein Test fehl, wird **keine** Importdatei abgelegt.
- **48 automatische Tests** mit künstlichen Mini-Exporten (`tests/`), u. a. Entscheid-Kreislauf, Vererbung,
  unbekannte Verweise, verschobene Positionen, vertauschte Dateien, Gruppen-Übersetzung samt Zuordnung von Hand und
  Prüfvermerk, technische Einstellungen samt Schutzregel, Wiederholbarkeit (zweiter Lauf ändert nichts).
- **Gegenkontrolle** der echten Importdatei mit einem unabhängigen Excel-Leser (openpyxl), Prüfung gegen das
  Office-Open-XML-Schema und Öffnen in LibreOffice.
- **Rückwärtsvergleich** beim Umbau auf Version 0.3.0: Werden alle 17 technischen Spalten mit `--belassen`
  ausgenommen, entsteht bytegenau dieselbe Importdatei wie mit Version 0.2.0. Der Umbau hat also sonst nichts
  verändert.

## 9. Grenzen

- Der **Import in Acta Nova** und das Öffnen der Dateien in **Microsoft Excel** konnten nicht getestet werden
  (geprüft: Schema, LibreOffice, openpyxl). Ebenso ungetestet: das Startskript für Windows.
- Der E-Gov-Export muss **unverändert** sein. Wurde er in einer Office-Anwendung gespeichert, warnt das Werkzeug
  oder bricht mit verständlicher Meldung ab.
- **Verschieben, Umnummerieren und Löschen** von Positionen werden erkannt und gemeldet, aber nicht umgesetzt.
- Die Markierung «E-Gov» ist auf den heutigen Wortlaut des Vermerks angewiesen (E9).
- Es wird genau **eine** Fachapplikation (E-Gov) unterstützt.

## 10. Nächste Schritte

1. Prüfbericht durchsehen, Entscheide E1–E13 und S1–S10 treffen.
2. Konflikte möglichst in GEVER/StrucTool bereinigen, neu exportieren, Abgleich wiederholen.
3. Testimport in einer E-Gov-Testumgebung, Annahmen A1–A9 bestätigen, Kontrolllauf.
4. Betriebsvariante festlegen; danach die [Schritt-für-Schritt-Anleitung](03_Anleitung_Schritt_fuer_Schritt.md)
   finalisieren (Export-/Import-Schritte in Acta Nova mit Bildschirmfotos ergänzen).
