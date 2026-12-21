# Analyse «Systemspezifische Technik»: Was bleibt in E-Gov – und was kann aus GEVER kommen?

Stand: 21. Dezember 2026 · Grundlage: die OS-Exporte vom 30.11.2026 und die Gruppen-Exporte vom 02.12.2026
(`AN_GEVER_Gruppen_02122026_161530.xlsx`, `AN_EGOV_Gruppen_02122026_161655.xlsx`).

Im [Lösungsvorschlag](02_Loesungsvorschlag.md) bleiben 24 Spalten des E-Gov-Exports unangetastet: 5 für Identität
und Struktur, 19 als «systemspezifische Technik». Dieses Dokument prüft diese Einstufung Spalte für Spalte an den
Daten – und zeigt, dass sich die **federführende Organisationseinheit** mit einer Übersetzung der Gruppen doch aus
GEVER übernehmen lässt.

---

## 1. Das Wichtigste in Kürze

1. **«Muss in E-Gov bleiben» stimmt nur für wenige Spalten zwingend.** Technisch zwingend sind 4 Spalten
   (TransportID, Hierarchie, übergeordnete Position, Vorlage «Kopieempfänger»): Sie verweisen auf Objekte, die es nur
   im jeweiligen System gibt.
2. **14 der 19 Technik-Spalten sind heute in beiden Systemen wirksam gleich.** Woher der Wert kommt, ändert am
   Ergebnis nichts. Sie bleiben in E-Gov, weil sie das Verhalten von E-Gov steuern und eine Änderung in GEVER nicht
   unbemerkt auf E-Gov durchschlagen soll.
3. **Nur 5 Spalten weichen tatsächlich ab:** maximale Dossier-Verschachtelungstiefe, Vorlage «Kopieempfänger»,
   federführende Organisationseinheit, Gültig von, Gültig bis.
4. **Die federführende Organisationseinheit kann aus GEVER kommen.** Eine «Übersetzungsbibliothek» ist machbar und
   fast ganz automatisch: 105 von 117 GEVER-Gruppen tragen in E-Gov **dieselbe TransportID**. Von den 30 Gruppen,
   die das GEVER-OS als federführend verwendet, fehlen in E-Gov nur 2. Das Werkzeug kann das jetzt (Kapitel 5).
5. **Die drei Spalten der Aktenzeichenbildung dürfen nie als Rohwert übernommen werden.** GEVER erbt die
   Trennzeichen aus seiner Standardeinstellung; in der Standardeinstellung von E-Gov sind sie leer. Ein Direktimport
   der GEVER-Werte hätte die Trennzeichen aus allen E-Gov-Aktenzeichen entfernt.
6. **Nebenbefund in GEVER:** Bei Position 584 «Nutzungskontrollen» ist das Trennzeichen nach der Ordnungsposition
   leer; die vier Unterpositionen erben das (Kapitel 4.2).

---

## 2. Vorgehen

- Verglichen werden **wirksame** Werte (Vererbung `*` aufgelöst), je Position über die Positionsnummer.
- «Abweichend» zählt Positionen, die es in beiden Systemen gibt (1318).
- Die Angaben zur **Wirkung** einer Spalte in Acta Nova sind aus Spaltenname und Inhalt abgeleitet, nicht aus einer
  Produktdokumentation. Sie sind als Deutung gekennzeichnet und sollten von Rubicon / ISCeco / BIT bestätigt werden.

---

## 3. Übersicht aller Spalten, die in E-Gov bleiben

| Spalte (E-Gov) | GEVER wirksam | E-Gov wirksam | abweichend | Einstufung |
|---|---|---|---|---|
| **Identität und Struktur** | | | | |
| TransportID | `ActaNova-<Nr>-BAKOM` | `<Nr>` | alle | **zwingend E-Gov** |
| Ordnungspositionshierarchie | `E60B7998-…` | `6C2F5DAC-…` | alle | **zwingend E-Gov** |
| Übergeordnete Ordnungsposition | GEVER-TransportID | E-Gov-TransportID | alle | **zwingend E-Gov** |
| Kurzbezeichnung | 0–9 | 0–9, bei 101.x `.0` usw. | 4 | E-Gov (ergibt dieselbe Nummer) |
| Vorangestelltes Trennzeichen | leer / `.` / `-` | leer / `.` / `-` | 4 | E-Gov (ergibt dieselbe Nummer) |
| **Aktenzeichenbildung** | | | | |
| Trennzeichen nach Ordnungsposition | `-` (7× leer) | `-` (2× leer) | 0 | E-Gov, überwacht |
| Trennzeichen zwischen Subdossiers | `/` | `/` | 0 | E-Gov, überwacht |
| Geschäftszeichenbildung Dossier (GEVER: Zusatzkomponentenart) | Numerator | Numerator | 0 | E-Gov, überwacht |
| **Verhalten** | | | | |
| Maximale Dossier-Verschachtelungstiefe | 5 | leer | 1318 | fachlicher Entscheid |
| Standard-Verschlussvermerk | Nein | Nein | 0 | E-Gov |
| Ordnungsposition/Verfahrensbereich beim Registrieren behalten | Nein | Nein | 0 | E-Gov |
| Bearbeitung von Ordnern erlauben | Ja | Ja | 0 | E-Gov |
| Dokumentvorschau initial anzeigen | leer | leer | 0 | E-Gov |
| Zusatzkomponentenkategorie | leer | leer | 0 | E-Gov |
| Versteckt | Nein | Nein | 0 | E-Gov |
| Schutz | None | None | 0 | E-Gov |
| Code | leer | leer | 0 | E-Gov |
| **Vorlagen** | | | | |
| Vorlage für Anlage «Kopieempfänger» | Vorlage `B79B3ED9-…` | keine | 1318 | **zwingend E-Gov** |
| Vorlage für Deckblatt | keine | keine | 0 | E-Gov |
| Vorlage für Anlage «Auflistung der Anlagen» | keine | keine | 0 | E-Gov |
| **Lebenszyklus** | | | | |
| Gültig von | meist 11.05.2012 | 57 Positionen mit Datum 2023 | 56 | E-Gov (eigene Geschichte) |
| Gültig bis | überall leer | 4 Positionen mit Datum | 4 | E-Gov (eigene Geschichte) |
| **Zuständigkeit** | | | | |
| Federführende Organisationseinheit | 30 Gruppen, nie leer | 34 Gruppen, 237× leer | 249 | **aus GEVER, mit Übersetzung** (neu) |

---

## 4. Die Spalten im Einzelnen

### 4.1 Identität und Struktur

| Spalte | Befund | Folgerung |
|---|---|---|
| TransportID | Kennung der Position in E-Gov. Die GEVER-Kennung kennt E-Gov nicht (Ausnahme: 3 gemeinsame GUIDs). | Muss bleiben, sonst entstehen Doppel. |
| Ordnungspositionshierarchie | Verweis auf das OS-Objekt des jeweiligen Systems. | Muss bleiben; das GEVER-Objekt gibt es in E-Gov nicht. |
| Übergeordnete Ordnungsposition | Verweis auf die TransportID der übergeordneten Position **im selben System**. | Muss bleiben. Die Hierarchie selbst ist bei allen 1318 gemeinsamen Positionen identisch. |
| Kurzbezeichnung, vorangestelltes Trennzeichen | Bilden zusammen die Positionsnummer. Nur 101.0–101.9 sind in E-Gov anders zusammengesetzt (`.0` ohne Trennzeichen statt `0` mit Trennzeichen `.`); die Nummer ist dieselbe. | Bleiben bei bestehenden Positionen; bei neuen Positionen kommen sie aus GEVER. Eine Angleichung der vier Positionen brächte keinen Nutzen. |

### 4.2 Aktenzeichenbildung

Drei Spalten bestimmen, wie das Aktenzeichen eines Dossiers aussieht (Deutung): `<Positionsnummer>` +
**Trennzeichen nach Ordnungsposition** + `<Laufnummer>`, bei Subdossiers zusätzlich **Trennzeichen zwischen
Subdossiers**; die **Geschäftszeichenbildung** legt fest, dass die Zusatzkomponente eine Laufnummer («Numerator») ist.
Der Nummernkreis selbst (E-Gov ab 1'000'000) steht nicht im OS-Export.

**Befund 1 – wirksam identisch.** In beiden Systemen gilt `-`, `/` und Numerator. Das Format der Aktenzeichen ist
also gleich; die Eindeutigkeit entsteht allein über den Nummernkreis.

**Befund 2 – unterschiedlich gespeichert.**

| | GEVER | E-Gov |
|---|---|---|
| Standardeinstellung | `-` und `/` | **leer** |
| an den Positionen | 1316 bzw. 1319 von 1345 erben (`*`) | 1318 bzw. 1317 von 1333 tragen den Wert ausdrücklich |

Das ist der eigentliche Grund, warum diese Spalten nicht «einfach aus GEVER» kommen dürfen: Der GEVER-Rohwert `*`
bedeutet in E-Gov etwas anderes, weil dort nichts Passendes zu erben ist. Wird statt des Rohwerts der wirksame Wert
verglichen, gibt es nichts zu übernehmen.

**Befund 3 – Auffälligkeit in GEVER.** Bei 7 GEVER-Positionen ist das Trennzeichen nach der Ordnungsposition wirksam
leer:

| Position | Titel | GEVER | E-Gov |
|---|---|---|---|
| 584 | Nutzungskontrollen | ausdrücklich leer | Position fehlt noch |
| 584.0, 584.1, 584.2, 584.9 | Allgemeines, Nutzungskontrolle (VwVG), Nutzungskontrolle (VStrR), Verschiedenes | erben «leer» von 584; in GEVER wählbar | Positionen fehlen noch |
| 382.25, 453.44 | Rückerstattung MwSt …, Kampagne dotswiss | ausdrücklich leer | ebenfalls leer |

Bei 584.x dürfte das ein Versehen beim Anlegen sein: Dossiers erhalten dort vermutlich ein Aktenzeichen ohne
Bindestrich. **Bitte in GEVER prüfen.** In E-Gov würden die fünf neuen Positionen das `-` der übergeordneten Position 58 erben;
das Werkzeug meldet den Unterschied im Prüfbericht.

**Empfehlung:** in E-Gov belassen, aber **überwachen**. Das ist umgesetzt: Weicht GEVER bei einer dieser drei Spalten
wirksam von E-Gov ab, erscheint der Hinweis «Aktenzeichenbildung weicht ab».

### 4.3 Maximale Dossier-Verschachtelungstiefe

| | GEVER | E-Gov |
|---|---|---|
| Wert | 5, gesetzt auf Stufe Ordnungssystem (Blatt «Ordnungspositionshierarchie») | kein Wert, weder am OS noch in der Standardeinstellung |

Das ist die einzige Technik-Spalte, hinter der ein **OS-Attribut aus StrucTool** steht: «Max. Anzahl Stufen
Subdossier» wird je Struktur festgelegt; laut Benutzeranleitung StrucTool kann ein einmal gesetzter Wert später nicht
mehr verkleinert werden. Der Wert sitzt am Ordnungssystem, nicht an den Positionen – der Abgleich der Positionen
berührt ihn nicht.

**Empfehlung:** fachlich entscheiden, ob E-Gov dieselbe Grenze haben soll. Wenn ja: einmalig von Hand am
Ordnungssystem in E-Gov setzen (vorher prüfen, ob E-Gov bereits tiefer verschachtelte Dossiers hat).

### 4.4 Vorlagen

GEVER verweist in seiner Standardeinstellung auf eine Vorlage für die Anlage «Kopieempfänger»
(`B79B3ED9-…:AuxiliaryTemplate`). E-Gov hat keine; der Objekttyp «AuxiliaryTemplate» kommt im E-Gov-Export gar nicht
vor. Die beiden anderen Vorlagen sind in beiden Systemen leer.

**Empfehlung:** zwingend E-Gov. Ein Verweis auf eine Vorlage, die es im Zielsystem nicht gibt, liesse den Import
scheitern oder ins Leere zeigen.

### 4.5 Verhaltens-Spalten

Standard-Verschlussvermerk, «beim Registrieren behalten», Bearbeitung von Ordnern, Dokumentvorschau,
Zusatzkomponentenkategorie, Versteckt, Schutz, Code: in beiden Systemen an **allen** Positionen geerbt bzw. gleich und
wirksam identisch. Sie steuern (Deutung) Bedienung und Voreinstellungen des jeweiligen Systems, nicht das
Ordnungssystem als Fachinhalt.

**Empfehlung:** in E-Gov belassen. Es gibt heute nichts zu übernehmen; der Vergleich im Prüfbericht zeigt, falls
sich das ändert.

### 4.6 Gültig von / Gültig bis

| Befund | Anzahl | Beispiele |
|---|---|---|
| E-Gov «Gültig von» 19.11.2023 statt 11.05.2012 | 47 (32 aktiv) | 521.13, 521.31, 521.41 … |
| E-Gov «Gültig von» 25.02.2023 | 10 (6 aktiv) | 313.2, 314, 314.1, 314.2, 583.21 |
| E-Gov «Gültig von» leer (GEVER: 11.05.2012) | 2 (inaktiv) | 313.5, 313.6 |
| E-Gov «Gültig bis» 25.02.2023 | 3 (inaktiv) | 583.0, 583.1, 583.9 |
| E-Gov «Gültig bis» 03.11.2025 | 1 (aktiv, nicht wählbar) | 451.2 «Block von 1'000 Nummern» |

Gegenüber GEVER weichen 56 Positionen bei «Gültig von» und 4 bei «Gültig bis» ab. Die E-Gov-Daten halten fest,
**ab wann eine Position in E-Gov in Betrieb ist** bzw. wann sie dort geschlossen wurde. GEVER kennt diese Daten
nicht (fast überall das Einführungsdatum 2012, «Gültig bis» überall leer).

**Empfehlung:** in E-Gov belassen. Eine Übernahme aus GEVER würde die Betriebsgeschichte von E-Gov überschreiben.

---

## 5. Federführende Organisationseinheit – die «Übersetzungsbibliothek»

### 5.1 Was die Gruppen-Exporte zeigen

| | GEVER | E-Gov |
|---|---|---|
| Gruppen | 117 (68 aktiv) | 127 (79 aktiv) |
| im OS als federführend verwendet | 30 | 34 |

| Zuordnung GEVER → E-Gov | Anzahl | Bemerkung |
|---|---|---|
| **gleiche TransportID** in beiden Systemen | 105 | z. B. `BAKOM-KF-FK`; keine Übersetzung nötig |
| gleiche Kurzbezeichnung **und** Bezeichnung, andere TransportID | 1 | `BAKOM-TP-SND` «Sektion Sicherheit Netze und Dienste» |
| keine Entsprechung in E-Gov | 11 | davon im OS verwendet: 2 (siehe unten) |
| nur in E-Gov vorhanden | 21 | E-Gov-eigene Arbeitsgruppen, z. B. «MM-GM-Meldepflicht», «TP-NA Numbering», Superuser-Gruppen |

Die TransportIDs der Gruppen stimmen also weitgehend überein. Im OS-Export heisst der Verweis `<TransportID>:TenantGroup`,
im Gruppen-Export steht dieselbe TransportID. Die frühere Aussage in der Analyse, die Organisationseinheiten hätten
«teils verschiedene TransportIDs», war zu pauschal: Das dortige Beispiel (070–079) betrifft zwei **verschiedene**
Einheiten – GEVER nennt «Digital Office», E-Gov die in GEVER inzwischen inaktive «BAKOM-DIR-GDS».

Von den 30 Gruppen, die das GEVER-OS verwendet, haben **28 dieselbe TransportID in E-Gov**. Es fehlen:

| GEVER-Gruppe | verwendet an | Lage in E-Gov | Vorschlag |
|---|---|---|---|
| `BAKOM-DIR-STAB-DO` «Digital Office» | 070, 071, 072, 079 | Gruppe fehlt. E-Gov führt dort `BAKOM-DIR-GDS` (in GEVER inaktiv). | Entscheiden: Gruppe in E-Gov anlegen lassen **oder** von Hand zuordnen (auf `BAKOM-DIR-GDS` oder die übergeordnete `BAKOM-DIR-STAB`). |
| `BAKOM-BO-F-CCBW` «Beschaffungen SEDEX-BAKOM» | 165 (neue Position) | Gruppe fehlt. | Wie oben; bis dahin wird 165 ohne federführende OE angelegt. |

### 5.2 Wie die Bibliothek entsteht

Sie wird **bei jedem Lauf frisch** aus den beiden Gruppen-Exporten gebildet – so ist sichergestellt, dass jede
Zielgruppe in E-Gov wirklich existiert und aktiv ist:

1. Gleiche TransportID → übernommen.
2. Sonst: genau eine nur in E-Gov vorhandene Gruppe mit gleicher Kurzbezeichnung **und** gleicher Bezeichnung →
   übernommen. (Die Kurzbezeichnung allein genügt bewusst nicht.)
3. Sonst: offen. Als Vorschlag wird die nächste übergeordnete Gruppe genannt, die E-Gov kennt.
4. **Von Hand:** Im Prüfbericht, Blatt «Gruppen», trägt ein Mensch in der gelben Spalte «E-Gov-Gruppe von Hand» die
   Kurzbezeichnung (oder TransportID) der passenden E-Gov-Gruppe ein. Beim nächsten Lauf wird der Prüfbericht
   mitgegeben; die Eingabe gilt dann und steht im neuen Bericht wieder. Tippfehler werden abgelehnt.

Das Blatt «Gruppen» zeigt die ganze Bibliothek: alle GEVER-Gruppen mit ihrer Entsprechung und der Art der Zuordnung,
zuoberst die im OS verwendeten Gruppen ohne Entsprechung, darunter als Auswahlhilfe die nur in E-Gov vorhandenen.

Die Überschneidung der Mitglieder taugt nicht als Zuordnungshilfe (selbst bei Gruppen mit gleicher TransportID im
Mittel nur 15 %); sie wird nicht verwendet.

### 5.3 Regeln für die Übernahme

Liegen beide Gruppen-Exporte vor, wird die federführende OE aus GEVER übernommen (wirksamer Wert, übersetzt).
Der E-Gov-Wert bleibt stehen, wenn

- GEVER keinen Wert hat,
- die GEVER-Gruppe in E-Gov **keine Entsprechung** hat oder die Entsprechung dort **inaktiv** ist,
- E-Gov eine **eigene, nur dort vorhandene Untergruppe** der GEVER-Gruppe verwendet. Beispiel: GEVER nennt für 314.1
  `BAKOM-MM-GM`, E-Gov die Untergruppe «MM-GM-Meldepflicht». GEVER kann diese Gruppe gar nicht nennen, weil es sie
  dort nicht gibt; die Verfeinerung widerspricht dem OS nicht.

Fehlen die Gruppen-Exporte, bleibt alles wie bisher (E-Gov-Wert bleibt); der Prüfbericht weist darauf hin.
Mit `--belassen LeadingGroup` lässt sich die Übernahme auch bei vorhandenen Gruppen-Exporten ausschalten.

### 5.4 Wirkung mit den vorliegenden Exporten

| Fall | Positionen | Einzelheiten |
|---|---|---|
| bereits gleich | 1070 | – |
| übernommen, in E-Gov bisher **leer** | 235 | 234 Strukturknoten (45 davon in E-Gov aktiv) und 453.44; keine aktive Endposition |
| übernommen, in E-Gov bisher **andere Gruppe** | 6 | 583.20, 583.21, 583.29: RA-RM → RA-AR · 688: RA → RA-AR · 163.3: RA-RM → RA · 523.2: KF-FK → KF |
| übernommen, **neue Position** | 26 | – |
| nicht übernommen: Gruppe ohne Entsprechung | 5 | 070, 071, 072, 079 (bleiben `BAKOM-DIR-GDS`), 165 (leer) |
| nicht übernommen: E-Gov-eigene Untergruppe bleibt | 3 | 314.1, 314.2 («MM-GM-Meldepflicht»), 409 (`BAKOM-TP-EST-NGA`) |

Von den 6 Wechseln betrifft nur **583.21 «Störungsmeldungen»** eine in E-Gov aktive Endposition (RA-RM → RA-AR).
Dieser Fall steht im Prüfbericht als eigener Hinweis – bitte klären, welche Einheit richtig ist.

Dazu kommt eine Zelle, deren Wirkung gleich bleibt: **163.5** gibt es nur in E-Gov und erbt die federführende OE
von 163. Weil 163 neu `BAKOM-BO` erhält, trägt das Werkzeug bei 163.5 den bisherigen wirksamen Wert («leer») fest
ein – sonst hätte die Position die Gruppe unbemerkt mitgeerbt. Das ergibt 235 + 6 + 1 = 242 geänderte Zellen in
dieser Spalte.

Gesamtbild des Laufs mit Gruppen-Exporten: 971 geänderte Zellen (ohne: 729) in 526 Positionen, weiterhin
1 Aktivierung, 0 Deaktivierungen, 27 neue Positionen.

Nachkontrolle am 21.12.2026: Die 971 Zellen wurden mit einem zweiten, unabhängigen Leseprogramm nachgezählt. Alle
Gruppen, die das Werkzeug einträgt (241 in bestehenden, 26 in neuen Positionen), gibt es in E-Gov und sie sind dort
aktiv. Wird die Importdatei als «neuer E-Gov-Stand» nochmals abgeglichen, bleiben 0 Änderungen. Von den
846 Benutzerkennungen, die in den Blättern «Rolle» der beiden Gruppen-Exporte stehen, kommt keine in Importdatei
oder Prüfbericht vor. Nicht geprüft ist weiterhin der eigentliche Import in Acta Nova.

---

## 6. Was am Werkzeug dazugekommen ist

| Neu | Beschreibung |
|---|---|
| Gruppen-Exporte als Eingabe | `--gruppen-gever`, `--gruppen-egov` oder Ablage im Ordner `eingang` (wird selbst erkannt). Freiwillig; es braucht beide oder keinen. |
| Blatt «Gruppen» im Prüfbericht | die Übersetzungsbibliothek mit gelber Eingabespalte |
| Blatt «Systemspezifisch» im Prüfbericht | für jede Spalte, die in E-Gov bleibt: an wie vielen Positionen weicht GEVER wirksam ab, mit Beispielen |
| Hinweis «Aktenzeichenbildung weicht ab» | sobald GEVER bei Trennzeichen oder Geschäftszeichenbildung wirksam anders ist als E-Gov |
| zusätzlicher Selbsttest | es werden nur Gruppen geschrieben, die es in E-Gov gibt und die dort aktiv sind |

Vom Gruppen-Export wird **nur das Blatt der Gruppen** gelesen (Kennung, Bezeichnungen, übergeordnete Gruppe,
Aktiv-Zustand). Das Blatt «Rolle» mit den Benutzerkennungen wird nicht ausgewertet und gelangt in keine Ausgabe.

---

## 7. Offene Punkte

| Nr. | Frage | Vorschlag |
|---|---|---|
| S1 | `BAKOM-DIR-STAB-DO` und `BAKOM-BO-F-CCBW` gibt es in E-Gov nicht. | Gruppen in E-Gov anlegen lassen (dann greift Regel 1 von selbst) oder im Blatt «Gruppen» von Hand zuordnen. |
| S2 | 583.20 / 583.21 / 583.29: RA-AR (GEVER) oder RA-RM (E-Gov)? | Fachlich klären; falls E-Gov stimmt, in GEVER/StrucTool korrigieren. |
| S3 | 163.3, 523.2, 688: GEVER weicht an inaktiven E-Gov-Positionen ab. | Übernehmen (keine betriebliche Wirkung). |
| S4 | 234 Strukturknoten erhalten in E-Gov neu eine federführende OE (45 davon aktiv). | Übernehmen; beim Testimport prüfen, dass das in E-Gov keine Nebenwirkung auf Zugriffe hat (Annahme A7). |
| S5 | Maximale Verschachtelungstiefe 5 auch in E-Gov? | Fachlich entscheiden; wenn ja, einmalig von Hand am Ordnungssystem setzen. |
| S6 | Trennzeichen bei 584 / 584.x in GEVER leer. | In GEVER prüfen und korrigieren. |
| S7 | Die Gruppen-Exporte enthalten 3592 bzw. 1629 Rollenzeilen mit Benutzerkennungen. | Für den Abgleich nicht nötig: künftig ohne Rollen exportieren (in den vorliegenden Exporten ist die Option `IncludeRoles` gesetzt). |
| S8 | In E-Gov ist an einer Position die dort inaktive Gruppe `BAKOM-MP-FS` federführend. | In E-Gov bzw. im OS bereinigen. |

## 8. Grenzen dieser Analyse

- Die Wirkung der Spalten in Acta Nova ist gedeutet, nicht nachgeschlagen (Kapitel 2).
- Ob die federführende OE an Strukturknoten in E-Gov Zugriffe oder Abläufe beeinflusst, lässt sich aus den Exporten
  nicht ablesen (S4).
- Der Import ist weiterhin nicht getestet.
