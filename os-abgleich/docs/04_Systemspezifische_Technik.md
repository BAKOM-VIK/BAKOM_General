# Analyse «Systemspezifische Technik»: Was muss in E-Gov bleiben – und was kommt aus GEVER?

Stand: 21. Dezember 2026 · Grundlage: die OS-Exporte vom 30.11.2026 und die Gruppen-Exporte vom 02.12.2026
(`AN_GEVER_Gruppen_02122026_161530.xlsx`, `AN_EGOV_Gruppen_02122026_161655.xlsx`).

In der ersten Fassung des [Lösungsvorschlags](02_Loesungsvorschlag.md) blieben 23 Spalten des E-Gov-Exports
unangetastet: 5 für Identität und Struktur, 18 als «systemspezifische Technik». Dieses Dokument prüft diese
Einstufung Spalte für Spalte an den Daten. **Ergebnis und Stand der Umsetzung:** Seit Version 0.3.0 des Werkzeugs
kommt alles aus GEVER, was E-Gov aufnehmen kann – auch die technischen Einstellungen und, mit den Gruppen-Exporten,
die federführende Organisationseinheit. Seit **Version 0.4.0** (23.12.2026) sind die Vorgaben 2 bis 9 von BAKOM vom
22.12.2026 eingearbeitet; sie sind in diesem Dokument als «Vorgabe n» gekennzeichnet. Vorgabe 1 (Vererbung direkt
aus GEVER) ist offen, siehe [Lösungsvorschlag](02_Loesungsvorschlag.md), Kapitel 5.1.

> **Korrektur:** In der ersten Fassung dieses Dokuments stand «24 Spalten, davon 19 Technik-Spalten, 14 davon wirksam
> gleich». Richtig ist **23 / 18 / 13** – die Spalte «Bemerkung» war mitgezählt, obwohl sie nicht belassen, sondern
> aus GEVER abgeleitet wird. Die Befunde zu den einzelnen Spalten waren davon nicht betroffen.

---

## 1. Das Wichtigste in Kürze

1. **Grundsatz: alles, wo möglich, aus GEVER.** Von den 18 Technik-Spalten kommen 13 wie die
   Aktenführungs-Metadaten aus GEVER (wirksamer Wert); eine davon, «Gültig bis», folgt GEVER auch dort, wo GEVER
   leer ist (Vorgabe 2). Die federführende Organisationseinheit kommt mit den Gruppen-Exporten ebenfalls aus GEVER.
   Die übrigen vier («Gültig von», drei Vorlagen) bleiben gemäss Vorgabe in E-Gov.
2. **In E-Gov bleibt:** TransportID, Hierarchie und übergeordnete Position (Verweise auf Objekte des jeweiligen
   Systems), «Gültig von» bestehender Positionen (Vorgabe 3), die drei Vorlagen (Vorgabe 6), Werte, die GEVER leer
   lässt, und die Zeilen der Positionen, die es nur in E-Gov gibt (Vorgabe 9). Kurzbezeichnung und vorangestelltes
   Trennzeichen kommen neu aus GEVER; die Positionsnummer bleibt dabei gleich (Vorgabe 5).
3. **13 der 18 Technik-Spalten sind heute in beiden Systemen wirksam gleich.** Dort ändert die Regel heute
   nichts; sie sorgt aber dafür, dass künftige Änderungen in GEVER in E-Gov ankommen.
4. **Nur 5 Spalten weichen tatsächlich ab:** maximale Dossier-Verschachtelungstiefe, Vorlage «Kopieempfänger»,
   federführende Organisationseinheit, Gültig von, Gültig bis. Geändert werden daraus die Verschachtelungstiefe
   (8 Zellen, Vorgabe 4), «Gültig bis» (4 Zellen) und, mit Gruppen-Exporten, die federführende OE (241 Zellen).
5. **Schutzregel:** Aus GEVER wird nichts übernommen, was eine in E-Gov aktive Position einschränkt (verstecken,
   Gültigkeit früher enden lassen). Solche Fälle werden gemeldet. Mit den vorliegenden Exporten kommt keiner vor.
6. **Die Aktenzeichenbildung wird als wirksamer Wert übernommen, nie als Rohwert.** GEVER erbt die Trennzeichen aus
   seiner Standardeinstellung; in der Standardeinstellung von E-Gov sind sie leer. Ein Direktimport der GEVER-Rohwerte
   (`*`) hätte die Trennzeichen aus allen E-Gov-Aktenzeichen entfernt. Wirksam sind beide Systeme gleich; es ändert
   sich nichts.
7. **Eine «Übersetzungsbibliothek» für die Gruppen ist machbar und fast ganz automatisch:** 105 von 117
   GEVER-Gruppen tragen in E-Gov dieselbe TransportID. Von den 30 Gruppen, die das GEVER-OS als federführend
   verwendet, fehlen in E-Gov nur 2 (Kapitel 5).
8. **Nebenbefund in GEVER:** Bei Position 584 «Nutzungskontrollen» ist das Trennzeichen nach der Ordnungsposition
   leer; die vier Unterpositionen erben das (Kapitel 4.2).

---

## 2. Vorgehen

- Verglichen werden **wirksame** Werte (Vererbung `*` aufgelöst), je Position über die Positionsnummer.
- «Abweichend» zählt Positionen, die es in beiden Systemen gibt (1318).
- Die Angaben zur **Wirkung** einer Spalte in Acta Nova sind aus Spaltenname und Inhalt abgeleitet, nicht aus einer
  Produktdokumentation. Sie sind als Deutung gekennzeichnet und sollten von Rubicon / ISCeco / BIT bestätigt werden.

---

## 3. Übersicht der 23 Spalten

«Abweichend» = Anzahl der 1318 gemeinsamen Positionen, an denen sich die wirksamen Werte **vor** dem Abgleich
unterscheiden. Letzte Spalte: was das Werkzeug seit Version 0.4.0 tut und was das mit den vorliegenden Exporten
bewirkt.

| Spalte (E-Gov) | GEVER wirksam | E-Gov wirksam | abweichend | Regel und Wirkung |
|---|---|---|---|---|
| **Identität und Struktur** | | | | |
| TransportID | `ActaNova-<Nr>-BAKOM` | `<Nr>` | alle | **bleibt** (zwingend) |
| Ordnungspositionshierarchie | `E60B7998-…` | `6C2F5DAC-…` | alle | **bleibt** (zwingend) |
| Übergeordnete Ordnungsposition | GEVER-TransportID | E-Gov-TransportID | alle | **bleibt** (zwingend) |
| Kurzbezeichnung | 0–9 | 0–9, bei 101.x `.0` usw. | 4 | aus GEVER (Vorgabe 5) · **4 Zellen**, die Nummer bleibt gleich |
| Vorangestelltes Trennzeichen | leer / `.` / `-` | leer / `.` / `-` | 4 | aus GEVER (Vorgabe 5) · **4 Zellen**, die Nummer bleibt gleich |
| **Aktenzeichenbildung** | | | | |
| Trennzeichen nach Ordnungsposition | `-` (7× leer) | `-` (2× leer) | 0 | aus GEVER · keine Änderung; 584 neu mit leerem Trennzeichen (Hinweis) |
| Trennzeichen zwischen Subdossiers | `/` | `/` | 0 | aus GEVER · keine Änderung |
| Geschäftszeichenbildung Dossier (GEVER: Zusatzkomponentenart) | Numerator | Numerator | 0 | aus GEVER · keine Änderung |
| **Verhalten** | | | | |
| Maximale Dossier-Verschachtelungstiefe | 5 | leer | 1318 | aus GEVER (Vorgabe 4) · **8 Zellen** (Kapitel 4.3) |
| Standard-Verschlussvermerk | Nein | Nein | 0 | aus GEVER · keine Änderung |
| Ordnungsposition/Verfahrensbereich beim Registrieren behalten | Nein | Nein | 0 | aus GEVER · keine Änderung |
| Bearbeitung von Ordnern erlauben | Ja | Ja | 0 | aus GEVER · keine Änderung |
| Dokumentvorschau initial anzeigen | leer | leer | 0 | aus GEVER · keine Änderung |
| Zusatzkomponentenkategorie | leer | leer | 0 | aus GEVER · keine Änderung |
| Versteckt | Nein | Nein | 0 | aus GEVER, mit Schutzregel · keine Änderung |
| Schutz | None | None | 0 | aus GEVER · keine Änderung |
| Code | leer | leer | 0 | aus GEVER · keine Änderung |
| **Vorlagen** | | | | |
| Vorlage für Anlage «Kopieempfänger» | Vorlage `B79B3ED9-…` | keine | 1318 | **wird nicht transportiert** (Vorgabe 6) |
| Vorlage für Deckblatt | keine | keine | 0 | wird nicht transportiert (Vorgabe 6) |
| Vorlage für Anlage «Auflistung der Anlagen» | keine | keine | 0 | wird nicht transportiert (Vorgabe 6) |
| **Lebenszyklus** | | | | |
| Gültig von | meist 11.05.2012 | 57 Positionen mit Datum 2023 | 56 | **bleibt** bei bestehenden Positionen; neue Positionen aus GEVER (Vorgabe 3) |
| Gültig bis | überall leer | 4 Positionen mit Datum | 4 | wie in GEVER, auch wenn leer (Vorgabe 2), mit Schutzregel · **4 Zellen** |
| **Zuständigkeit** | | | | |
| Federführende Organisationseinheit | 30 Gruppen, nie leer | 34 Gruppen, 237× leer | 249 | aus GEVER, mit Übersetzung · **241 Zellen** (Kapitel 5); ohne Gruppen-Exporte bleibt sie |

---

## 4. Die Spalten im Einzelnen

### 4.1 Identität und Struktur

| Spalte | Befund | Folgerung |
|---|---|---|
| TransportID | Kennung der Position in E-Gov. Die GEVER-Kennung kennt E-Gov nicht (Ausnahme: 3 gemeinsame GUIDs). | Muss bleiben, sonst entstehen Doppel. |
| Ordnungspositionshierarchie | Verweis auf das OS-Objekt des jeweiligen Systems. | Muss bleiben; das GEVER-Objekt gibt es in E-Gov nicht. |
| Übergeordnete Ordnungsposition | Verweis auf die TransportID der übergeordneten Position **im selben System**. | Muss bleiben. Die Hierarchie selbst ist bei allen 1318 gemeinsamen Positionen identisch. |
| Kurzbezeichnung, vorangestelltes Trennzeichen | Bilden zusammen die Positionsnummer. Nur 101.0–101.9 sind in E-Gov anders zusammengesetzt (`.0` ohne Trennzeichen statt `0` mit Trennzeichen `.`); die Nummer ist dieselbe. | **Vorgabe 5:** kommen aus GEVER. Das Werkzeug gleicht die vier Positionen an (8 Zellen) und prüft an der fertigen Importdatei, dass jede Position ihre Nummer behält. Nicht angeglichen würde eine Position, wenn sich dadurch die Nummer einer nur in E-Gov vorhandenen Unterposition änderte. |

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

Das ist der Grund, warum diese Spalten nicht als **Rohwert** aus GEVER kommen dürfen: `*` bedeutet in E-Gov etwas
anderes, weil dort nichts Passendes zu erben ist. Das Werkzeug überträgt deshalb den **wirksamen** Wert – und der
ist an allen gemeinsamen Positionen bereits gleich.

**Befund 3 – Auffälligkeit in GEVER.** Bei 7 GEVER-Positionen ist das Trennzeichen nach der Ordnungsposition wirksam
leer:

| Position | Titel | GEVER | E-Gov |
|---|---|---|---|
| 584 | Nutzungskontrollen | ausdrücklich leer | Position fehlt noch |
| 584.0, 584.1, 584.2, 584.9 | Allgemeines, Nutzungskontrolle (VwVG), Nutzungskontrolle (VStrR), Verschiedenes | erben «leer» von 584; in GEVER wählbar | Positionen fehlen noch |
| 382.25, 453.44 | Rückerstattung MwSt …, Kampagne dotswiss | ausdrücklich leer | ebenfalls leer |

Bei 584.x dürfte das ein Versehen beim Anlegen sein: Dossiers erhalten dort vermutlich ein Aktenzeichen ohne
Bindestrich. **Bitte in GEVER prüfen.**

**Umsetzung:** Die drei Spalten kommen aus GEVER (wirksamer Wert). Jede Besonderheit wird gemeldet:

| Hinweis im Prüfbericht | Wann |
|---|---|
| «Aktenzeichenbildung ändert sich in E-Gov» | der wirksame Wert einer bestehenden Position ändert sich (heute: nie) |
| «Aktenzeichenbildung: neue Position mit abweichendem Wert» | eine neue Position erhält einen anderen Wert als in E-Gov üblich. Heute: 584 und ihre vier Unterpositionen werden – wie in GEVER – mit leerem Trennzeichen angelegt. Sie sind in E-Gov inaktiv; wird GEVER korrigiert, übernimmt der nächste Abgleich die Korrektur. |
| «Aktenzeichenbildung weicht ab» | GEVER und E-Gov bleiben verschieden, z. B. weil GEVER leer ist (heute: nie) |

### 4.3 Maximale Dossier-Verschachtelungstiefe

| | GEVER | E-Gov |
|---|---|---|
| Wert | 5, gesetzt auf Stufe Ordnungssystem (Blatt «Ordnungspositionshierarchie») | kein Wert, weder am OS noch in der Standardeinstellung |

Das ist die einzige Technik-Spalte, hinter der ein **OS-Attribut aus StrucTool** steht: «Max. Anzahl Stufen
Subdossier» wird je Struktur festgelegt; laut Benutzeranleitung StrucTool kann ein einmal gesetzter Wert später nicht
mehr verkleinert werden. In GEVER sitzt der Wert am Ordnungssystem, alle Positionen erben ihn.

**Umsetzung (Vorgabe 4):** Der wirksame Wert 5 wird übernommen. Weil das Werkzeug die Blätter
«Ordnungspositionshierarchie» und «Standardeinstellung» nie verändert, setzt es die 5 an den **8 obersten
Positionen** (0–6 und 9); alles darunter erbt wie bisher – auch die 15 Positionen, die es nur in E-Gov gibt (ihre
Zeilen bleiben unangetastet, Vorgabe 9). Das ergibt 8 geschriebene Zellen; wirksam ändert sich der Wert an allen
1333 bestehenden E-Gov-Positionen (129 davon nach dem Abgleich aktiv). Ob der Wert stattdessen ans Ordnungssystem
gehört, wird mit Vorgabe 1 geklärt.

**Zu beachten:** Das ist eine Einschränkung, die E-Gov heute nicht kennt. Vor dem Import prüfen, ob E-Gov bereits
tiefer verschachtelte Dossiers hat (S5). Soll E-Gov ohne Grenze bleiben:
`--belassen MaxSubFileNestingLevelForFile`.

### 4.4 Vorlagen

GEVER verweist in seiner Standardeinstellung auf eine Vorlage für die Anlage «Kopieempfänger»
(`B79B3ED9-…:AuxiliaryTemplate`). E-Gov hat keine; der Objekttyp «AuxiliaryTemplate» kommt im E-Gov-Export gar nicht
vor. Die beiden anderen Vorlagen sind in beiden Systemen leer.

**Umsetzung (Vorgabe 6):** Die drei Vorlagen-Spalten werden **nicht transportiert**: Sie bleiben in E-Gov, wie sie
sind, und werden auch nicht mehr gemeldet. Ein Verweis auf eine Vorlage, die es im Zielsystem nicht gibt, liesse den
Import scheitern oder ins Leere zeigen. Im Blatt «Vergleich mit GEVER» steht die Spalte als bewusste Abweichung.

### 4.5 Verhaltens-Spalten

Standard-Verschlussvermerk, «beim Registrieren behalten», Bearbeitung von Ordnern, Dokumentvorschau,
Zusatzkomponentenkategorie, Versteckt, Schutz, Code: in beiden Systemen an **allen** Positionen geerbt bzw. gleich und
wirksam identisch. Sie steuern (Deutung) Bedienung und Voreinstellungen des jeweiligen Systems, nicht das
Ordnungssystem als Fachinhalt.

**Umsetzung:** kommen aus GEVER. Es gibt heute nichts zu übernehmen. Für «Versteckt» gilt die Schutzregel
(Kapitel 4.7): Eine in E-Gov aktive Position wird nie versteckt, auch wenn GEVER sie versteckt.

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

**Umsetzung:**

- **Gültig von (Vorgabe 3):** Bestehende Positionen behalten den E-Gov-Wert; die 56 Abweichungen bleiben also
  bestehen und stehen im Blatt «Vergleich mit GEVER» als bewusste Abweichung. Neue Positionen erhalten das Datum aus
  GEVER. Von den 27 neuen Positionen haben in GEVER nur 2 eines (521.18, 525.32); die übrigen 25 werden ohne
  «Gültig von» angelegt.
- **Gültig bis (Vorgabe 2):** folgt GEVER, auch wo GEVER leer ist. Die vier Enddaten in E-Gov werden gelöscht
  (583.0, 583.1, 583.9 und 451.2). Das verlängert die Gültigkeit; 451.2 bleibt «nicht wählbar». Für alle anderen
  Spalten gilt weiterhin: Ein leerer GEVER-Wert löscht nichts.
- Setzt GEVER einmal ein «Gültig bis», gilt die Schutzregel (Kapitel 4.7).

### 4.7 Schutzregel für in E-Gov aktive Positionen

Zwei Spalten könnten eine Position unbrauchbar machen, wenn ihr GEVER-Wert blind übernommen würde. Für sie gilt
derselbe Grundsatz wie für «Aktiv» – im Zweifel nichts abschalten:

| Spalte | Nicht übernommen wird an einer in E-Gov aktiven Position |
|---|---|
| Versteckt | «Ja» aus GEVER (die Position würde in E-Gov versteckt) |
| Gültig bis | ein Enddatum, wo bisher keines stand, oder ein früheres als bisher |

An inaktiven Positionen gilt der GEVER-Wert ohne Einschränkung. Jeder zurückgehaltene Wert steht im Prüfbericht als
«Schutzregel: Einschränkung nicht übernommen» (Bitte prüfen); ist die Einschränkung gewollt, setzt man sie in E-Gov
von Hand. Hintergrund: GEVER könnte eine Position, die E-Gov führt, bei sich verstecken oder befristen – in E-Gov
muss sie dann gerade nicht verschwinden. Ein Selbsttest prüft die Regel bei jedem Lauf an der fertigen Importdatei.
Mit den vorliegenden Exporten greift sie in keinem Fall. («Gültig von» wird bei bestehenden Positionen seit
Vorgabe 3 gar nicht mehr überschrieben.)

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
- die GEVER-Gruppe in E-Gov **keine Entsprechung** hat oder die Entsprechung dort **inaktiv** ist. Auch das ist ein
  **Punkt für die Human Review** (Vorgabe 8): Jede betroffene Position erhält einen Prüfvermerk («Prüfvermerk: Gruppe
  ohne Entsprechung in E-Gov» bzw. «… Gruppe in E-Gov inaktiv») mit der Abhilfe; im Blatt «Gruppen» stehen die
  betroffenen Positionen bei der Gruppe,
- E-Gov eine **eigene, nur dort vorhandene Untergruppe** der GEVER-Gruppe verwendet. Beispiel: GEVER nennt für 314.1
  `BAKOM-MM-GM`, E-Gov die Untergruppe «MM-GM-Meldepflicht». GEVER kann diese Gruppe gar nicht nennen, weil es sie
  dort nicht gibt; die Verfeinerung widerspricht dem OS nicht.

  **Prüfvermerk für die Human Review:** Diese Regel ist eine Annahme, die ein Mensch bestätigen soll. Jede
  betroffene Position steht deshalb im Prüfbericht:
  - Blatt **«Hinweise»**, zuoberst, gekennzeichnet mit **«Bitte prüfen»**, Art «Prüfvermerk: E-Gov-eigene Untergruppe
    bleibt» – eine Zeile je Position mit GEVER-Gruppe, E-Gov-Untergruppe und dem Zustand der Position (aktiv/inaktiv);
  - Blatt **«Gruppen»**, bei der betreffenden E-Gov-Gruppe: «nur in E-Gov – Prüfvermerk» mit der Liste der Positionen;
  - Blatt **«Übersicht»**: Anzahl der Fälle.

  Ist die Untergruppe richtig, ist nichts zu tun. Soll stattdessen die GEVER-Gruppe gelten, wird die federführende
  OE dieser Position in E-Gov von Hand umgestellt (vor dem Export oder nach dem Import); beim nächsten Abgleich
  stimmen die Systeme dann überein, und der Vermerk entfällt.

**Gruppen von Hand nachbilden (Vorgabe 7):** Eine in E-Gov von Hand angelegte Gruppe erhält dort eine eigene
TransportID. Das Werkzeug ordnet sie trotzdem zu (Regel 2 in Kapitel 5.2), wenn Kurzbezeichnung **und** Bezeichnung
genau gleich lauten wie in GEVER und die Gruppe aktiv ist. Für die beiden fehlenden Gruppen heisst das:
`BAKOM-DIR-STAB-DO` «Digital Office» (unter `BAKOM-DIR-STAB`) und `BAKOM-BO-F-CCBW` «Beschaffungen SEDEX-BAKOM»
(unter `BAKOM-BAKOM`). Danach die Gruppen neu aus E-Gov exportieren und den Abgleich wiederholen.

Fehlen die Gruppen-Exporte, bleibt der E-Gov-Wert; der Prüfbericht weist darauf hin. Mit `--belassen LeadingGroup`
lässt sich die Übernahme auch bei vorhandenen Gruppen-Exporten ausschalten.

### 5.4 Wirkung mit den vorliegenden Exporten

Jede der 1345 GEVER-Positionen steht in genau einer Zeile. «Bestehende Position» heisst: Die Position gibt es in
E-Gov schon. «Neue Position» heisst: Es gibt sie in E-Gov noch nicht, sie wird als neue Zeile angelegt.

| Fall | Positionen | Einzelheiten |
|---|---|---|
| bestehende Position, bereits gleich wie in GEVER | 1069 | – |
| bestehende Position, aus GEVER übernommen – das Feld war in E-Gov bisher **leer** | 236 | 235 Strukturknoten (46 davon in E-Gov aktiv) und 453.44; keine aktive Endposition. Geschrieben werden dafür 235 Zellen: 583.2 erbt den neuen Wert von 583. |
| bestehende Position, aus GEVER übernommen – in E-Gov stand bisher eine **andere Gruppe** | 6 | 583.20, 583.21, 583.29: RA-RM → RA-AR · 688: RA → RA-AR · 163.3: RA-RM → RA · 523.2: KF-FK → KF |
| **neue Position** (gibt es in E-Gov noch nicht), mit der Gruppe aus GEVER angelegt | 26 | 26 der 27 neuen Positionen: 534, 584 (+4), 521.18, 525.32, 681.5 (+4), 681.6 (+4), 681.20–29, 681.40–49; die 27., 165, steht in der nächsten Zeile |
| nicht übernommen: Gruppe ohne Entsprechung (**Prüfvermerk**) | 5 | 070, 071, 072, 079 (bleiben `BAKOM-DIR-GDS`), 165 (neue Position, wird ohne federführende OE angelegt) |
| nicht übernommen: E-Gov-eigene Untergruppe bleibt (**Prüfvermerk**) | 3 | 314.1, 314.2 («MM-GM-Meldepflicht» statt `BAKOM-MM-GM`), 409 (`BAKOM-TP-EST-NGA` statt `BAKOM-TP`); alle drei in E-Gov aktiv |

Von den 6 Wechseln betrifft nur **583.21 «Störungsmeldungen»** eine in E-Gov aktive Endposition (RA-RM → RA-AR).
Dieser Fall steht im Prüfbericht als eigener Hinweis – bitte klären, welche Einheit richtig ist.

Das ergibt 235 + 6 = 241 geänderte Zellen in dieser Spalte. **163.5** gibt es nur in E-Gov; die Position erbt die
federführende OE von 163. Weil 163 neu `BAKOM-BO` erhält und die Zeile von 163.5 unangetastet bleibt (Vorgabe 9),
gilt `BAKOM-BO` dort neu ebenfalls. Der Prüfbericht weist das unter «Bitte prüfen» aus.

### 5.5 Gesamtbild des Laufs (Version 0.4.0, mit Gruppen-Exporten)

| | Zellen |
|---|---|
| Aktenführungs-Metadaten, Bemerkung, Aktiv / Auswahl möglich | 720 |
| Federführende Organisationseinheit | 241 |
| Maximale Dossier-Verschachtelungstiefe (Vorgabe 4) | 8 |
| Kurzbezeichnung und vorangestelltes Trennzeichen (Vorgabe 5) | 8 |
| Gültig bis (Vorgabe 2) | 4 |
| **Total** | **981** in 525 Positionen (192 Zellen an 99 in E-Gov aktiven Positionen) |

Weiterhin 1 Aktivierung, 0 Deaktivierungen, 27 neue Positionen, 16 offene Entscheide. Ohne Gruppen-Exporte sind es
740 Zellen. Gegenüber Version 0.3.0 (1050 Zellen) fallen 56 Zellen «Gültig von» und 25 fest gesetzte Zellen an
Positionen nur in E-Gov weg; dazu kommen die 4 gelöschten Enddaten und die 8 Zellen der Positionen 101.x.

Nachkontrolle am 23.12.2026: Die 981 Zellen wurden mit einem zweiten, unabhängigen Leseprogramm nachgezählt; dieses
bestätigt auch, dass jede bestehende Position ihre Nummer behält und die 15 Zeilen der Positionen nur in E-Gov
unverändert sind. Alle Gruppen, die das Werkzeug einträgt (241 in bestehenden, 26 in neuen Positionen), gibt es in
E-Gov und sie sind dort aktiv. Wird die Importdatei als «neuer E-Gov-Stand» nochmals abgeglichen, bleiben
0 Änderungen. Gegenüber der Importdatei von Version 0.3.0 unterscheiden sich genau die 93 erwarteten Zellen. Von den
846 Benutzerkennungen, die in den Blättern «Rolle» der beiden Gruppen-Exporte stehen, kommt keine in Importdatei
oder Prüfbericht vor. Nicht geprüft ist weiterhin der eigentliche Import in Acta Nova.

---

## 6. Was am Werkzeug dazugekommen ist

**Version 0.2.0 – Gruppen-Übersetzung**

| Neu | Beschreibung |
|---|---|
| Gruppen-Exporte als Eingabe | `--gruppen-gever`, `--gruppen-egov` oder Ablage im Ordner `eingang` (wird selbst erkannt). Freiwillig; es braucht beide oder keinen. |
| Blatt «Gruppen» im Prüfbericht | die Übersetzungsbibliothek mit gelber Eingabespalte |
| zusätzlicher Selbsttest | es werden nur Gruppen geschrieben, die es in E-Gov gibt und die dort aktiv sind |

**Version 0.3.0 – alles, wo möglich, aus GEVER**

| Neu | Beschreibung |
|---|---|
| 17 technische Spalten aus GEVER | gleiche Regeln wie bei den Aktenführungs-Metadaten; im Prüfbericht als Regel «Übernehmen (Technik)» |
| Schutzregel | nichts aus GEVER schränkt eine in E-Gov aktive Position ein (Kapitel 4.7); eigener Selbsttest |
| Prüfvermerk | bei E-Gov-eigenen Untergruppen, die erhalten bleiben (Kapitel 5.3) |
| Blatt «Hinweise» mit Spalte «Prüfung» | «Bitte prüfen» (zuoberst) oder «zur Kenntnis»; die Übersicht nennt die Anzahl |
| Blatt «Vergleich mit GEVER» (bisher «Systemspezifisch») | für **jede** Spalte: an wie vielen Positionen stimmt E-Gov nach dem Abgleich mit GEVER überein, und weshalb an den übrigen nicht |
| Hinweise zu den Einstellungen | «Einstellung aus GEVER ändert E-Gov», drei Hinweise zur Aktenzeichenbildung, «Spalte ohne Regel» für Spalten, die ein künftiger Export neu enthält |
| `--belassen` für jede dieser Spalten | z. B. `--belassen MaxSubFileNestingLevelForFile` |

**Version 0.4.0 – Vorgaben 2 bis 9 von BAKOM vom 22.12.2026**

| Vorgabe | Umsetzung |
|---|---|
| 2 «Gültig bis» wie in GEVER leer | folgt GEVER auch dort, wo GEVER leer ist; Regel «Wie in GEVER leer» im Blatt «Zelländerungen» |
| 3 «Gültig von» | bestehende Positionen behalten den E-Gov-Wert, neue erhalten das Datum aus GEVER (Regel «Nur neue Positionen») |
| 4 Verschachtelungstiefe | wie seit 0.3.0 an den 8 obersten Positionen; neu erben sie auch die Positionen nur in E-Gov |
| 5 Kurzbezeichnung und Trennzeichen | aus GEVER (Regel «Positionsnummer»); Selbsttest: jede Position behält ihre Nummer |
| 6 Vorlagen | werden nicht transportiert (Regel «Nicht transportieren») und nicht mehr gemeldet |
| 7 Gruppen von Hand nachbilden | wird über gleiche Kurzbezeichnung und Bezeichnung erkannt (Kapitel 5.3) |
| 8 Human Review bei fehlender oder inaktiver Gruppe | Prüfvermerk je Position statt eines Hinweises je Gruppe |
| 9 Positionen nur in E-Gov | Zeilen bleiben unangetastet (eigener Selbsttest); geerbte Änderungen und «Struktur verschieden» stehen unter «Bitte prüfen» und im Blatt «Nur in E-Gov» |

Vom Gruppen-Export wird **nur das Blatt der Gruppen** gelesen (Kennung, Bezeichnungen, übergeordnete Gruppe,
Aktiv-Zustand). Das Blatt «Rolle» mit den Benutzerkennungen wird nicht ausgewertet und gelangt in keine Ausgabe.

---

## 7. Offene Punkte

| Nr. | Frage | Vorschlag |
|---|---|---|
| S1 | `BAKOM-DIR-STAB-DO` und `BAKOM-BO-F-CCBW` gibt es in E-Gov nicht. | **Entschieden (Vorgabe 7):** BAKOM bildet beide Gruppen in E-Gov von Hand nach (genaue Schreibweise siehe Kapitel 5.3), danach neuer Gruppen-Export. |
| S2 | 583.20 / 583.21 / 583.29: RA-AR (GEVER) oder RA-RM (E-Gov)? | Fachlich klären; falls E-Gov stimmt, in GEVER/StrucTool korrigieren. |
| S3 | 163.3, 523.2, 688: GEVER weicht an inaktiven E-Gov-Positionen ab. | Übernehmen (keine betriebliche Wirkung). |
| S4 | 235 Strukturknoten erhalten in E-Gov neu eine federführende OE (46 davon aktiv). | Übernehmen; beim Testimport prüfen, dass das in E-Gov keine Nebenwirkung auf Zugriffe hat (Annahme A7). |
| S5 | Die maximale Verschachtelungstiefe 5 gilt neu auch in E-Gov (Vorgabe 4). | Vor dem Import prüfen, ob E-Gov tiefer verschachtelte Dossiers hat. |
| S6 | Trennzeichen bei 584 / 584.x in GEVER leer. | In GEVER prüfen und korrigieren. |
| S7 | Die Gruppen-Exporte enthalten 3592 bzw. 1629 Rollenzeilen mit Benutzerkennungen. | Für den Abgleich nicht nötig: künftig ohne Rollen exportieren (in den vorliegenden Exporten ist die Option `IncludeRoles` gesetzt). |
| S8 | In E-Gov ist an Position **321.6 «Finanzhilfe COVID-19»** die Gruppe `BAKOM-MP-FS` «Sektion Finanzen und Statistik» federführend, die in E-Gov (und in GEVER) inaktiv ist. Die Position gibt es nur in E-Gov, sie ist dort inaktiv; der Abgleich lässt sie unverändert. | Zusammen mit den übrigen nur in E-Gov vorhandenen Positionen bereinigen (E8 im Lösungsvorschlag). Keine Wirkung auf den Betrieb. |
| S9 | **Prüfvermerk:** 314.1, 314.2 und 409 behalten ihre E-Gov-eigene Untergruppe. Richtig so? | Bestätigen; sonst die federführende OE in E-Gov von Hand auf die GEVER-Gruppe stellen. |
| S10 | – | **Erledigt (Vorgabe 3):** «Gültig von» bestehender Positionen wird nicht mehr überschrieben. |
| S11 | – | **Erledigt (Vorgabe 6):** Die Vorlagen werden nicht transportiert. |
| S12 | 25 der 27 neuen Positionen haben in GEVER kein «Gültig von» und werden ohne Datum angelegt. | Falls E-Gov ein Datum braucht: zuerst in GEVER nachtragen. |
| S13 | Position 92 «Support und Servicemanagement» (nur in E-Gov, aktiv) erbt neu Aufbewahrungsfrist 0 und «nicht archivwürdig» von Position 9. | Prüfen; sonst die bisherigen Werte an 92 in E-Gov ausdrücklich eintragen (E14 im Lösungsvorschlag). |
| S14 | **Vorgabe 1** (Vererbung direkt aus GEVER) ist offen. | Später klären; die drei Fragen dazu stehen im Lösungsvorschlag, Kapitel 5.1. |

## 8. Grenzen dieser Analyse

- Die Wirkung der Spalten in Acta Nova ist gedeutet, nicht nachgeschlagen (Kapitel 2).
- Ob die federführende OE an Strukturknoten in E-Gov Zugriffe oder Abläufe beeinflusst, lässt sich aus den Exporten
  nicht ablesen (S4).
- Ob sich die Verschachtelungstiefe in E-Gov je Position setzen lässt und sich wie in GEVER auswirkt, zeigt erst
  der Testimport (Annahme A8 im Lösungsvorschlag).
- Der Import ist weiterhin nicht getestet.
