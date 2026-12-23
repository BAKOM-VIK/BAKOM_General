# Schritt-für-Schritt-Anleitung «OS-Abgleich GEVER → E-Gov»

Status: **Entwurf** für die Betriebsvariante A (Python-Skript am Arbeitsplatz). Die Anleitung wird finalisiert, sobald
die Entscheide aus dem [Lösungsvorschlag](02_Loesungsvorschlag.md) getroffen sind und ein Testimport stattgefunden
hat. Stellen mit **[noch zu ergänzen]** betreffen die Bedienung von Acta Nova und müssen von BAKOM / ISCeco / BIT
ergänzt werden.

---

## Worum geht es?

Das Ordnungssystem (OS) wird in **Acta Nova GEVER** gepflegt. **Acta Nova E-Gov** muss dasselbe OS haben – aber
«umgekehrt»: Was GEVER an E-Gov abgetreten hat, ist in E-Gov aktiv; alles andere ist in E-Gov ausgeschaltet.
Alle übrigen Angaben zu den Positionen kommen aus GEVER, soweit E-Gov sie aufnehmen kann.

Das Werkzeug rechnet das aus. **Es ändert selbst nichts in Acta Nova.** Es erzeugt nur zwei Excel-Dateien:

- einen **Prüfbericht** – den lesen und kontrollieren Sie,
- eine **Importdatei** – die wird erst nach Ihrer Kontrolle in E-Gov importiert.

## Der Ablauf auf einen Blick

| Schritt | Was | Wer |
|---|---|---|
| 1 | OS aus GEVER exportieren | ISCeco / BAKOM |
| 2 | OS aus E-Gov exportieren | BIT / BAKOM |
| 2a | empfohlen: Gruppen aus GEVER und E-Gov exportieren (für die federführende Organisationseinheit) | ISCeco / BIT / BAKOM |
| 3 | Die Dateien in den Ordner `eingang` legen | BAKOM |
| 4 | Werkzeug starten | BAKOM |
| 5 | Prüfbericht kontrollieren | BAKOM (Records Management) |
| 6 | Entscheide und Gruppen-Zuordnungen eintragen, Werkzeug nochmals starten | BAKOM |
| 7 | Freigabe (Vier-Augen-Prinzip) und Ablage | BAKOM |
| 8 | Importdatei in E-Gov importieren (zuerst Testumgebung) | BIT |
| 9 | Kontrolllauf: Hat der Import gestimmt? | BAKOM |

Zeitbedarf: Das Werkzeug braucht wenige Sekunden. Die Kontrolle des Prüfberichts braucht beim ersten Mal ein bis zwei
Stunden, später – wenn nur wenige Positionen geändert wurden – einige Minuten.

---

## Einmalige Einrichtung

1. Prüfen, ob **Python 3** installiert ist: Eingabeaufforderung öffnen, `py --version` eingeben, Enter.
   Erscheint z. B. `Python 3.11.4`, ist alles bereit. Erscheint eine Fehlermeldung, Python 3 (Version 3.8 oder neuer)
   über den üblichen Weg installieren lassen. Zusatzpakete braucht es keine.
2. Den Ordner `os-abgleich` an einen Ort kopieren, an dem Sie schreiben dürfen (z. B. `C:\Daten\os-abgleich`).
   Der Ordner enthält:

   | Datei / Ordner | Zweck |
   |---|---|
   | `OS-Abgleich starten.cmd` | Doppelklick startet das Werkzeug |
   | `os_abgleich.py` | das Werkzeug selbst |
   | `eingang` | hier legen Sie die Exporte hinein |
   | `ausgabe` | hier legt das Werkzeug die Ergebnisse ab |

---

## Schritt 1 – OS aus GEVER exportieren

1. In Acta Nova **GEVER** das Ordnungssystem «BAKOM» über den Transportkanal exportieren. **[noch zu ergänzen:
   Menüpfad und Bildschirmfotos]**
2. Dieselben Einstellungen verwenden wie beim Export vom 30.11.2026:
   Unterpositionen **ja**, Basisdaten **ja**, Verfahrensbereich **nein**, Vorlagen / Fachdaten / Schlagworte /
   Verknüpfungen **nein**.
3. Die Datei speichern. Sie heisst etwa `AN_GEVER_TTMMJJJJ_HHMMSS.xlsx`.

> **Wichtig:** Die Datei **nicht** in Excel öffnen und speichern. Nur ansehen ist erlaubt – dann aber ohne Speichern
> schliessen.

## Schritt 2 – OS aus E-Gov exportieren

1. In Acta Nova **E-Gov** das Ordnungssystem «BAKOM» mit denselben Einstellungen exportieren. **[noch zu ergänzen]**
2. Die Datei speichern (`AN_EGOV_TTMMJJJJ_HHMMSS.xlsx`). Auch diese Datei nicht verändern.
3. **Eine Kopie dieser Datei sicher aufbewahren.** Sie ist die Sicherung des heutigen Zustands von E-Gov.

Beide Exporte sollten vom **selben Tag** stammen.

## Schritt 2a – Gruppen exportieren (empfohlen)

Mit diesem Schritt wird auch die **federführende Organisationseinheit** der Positionen aus GEVER nach E-Gov
übernommen. Ohne ihn kann das Werkzeug nicht prüfen, ob es eine Gruppe in E-Gov gibt; dann bleibt die federführende
Organisationseinheit in E-Gov, wie sie ist.

1. In Acta Nova **GEVER** die Gruppen des BAKOM über den Transportkanal «Gruppen» exportieren. **[noch zu ergänzen]**
2. Dasselbe in Acta Nova **E-Gov**.
3. Wenn möglich **ohne Rollen** exportieren: Die Zuordnung von Personen zu Gruppen braucht es für den Abgleich nicht.

Es braucht immer **beide** Gruppen-Exporte. Die Dateien heissen etwa `AN_GEVER_Gruppen_….xlsx` und
`AN_EGOV_Gruppen_….xlsx`.

## Schritt 3 – Dateien in den Ordner `eingang` legen

1. Den Ordner `eingang` öffnen.
2. **Alte Exporte entfernen.** Es darf je System und Art nur eine Datei im Ordner liegen.
3. Die neuen Exporte hineinkopieren.

So sieht der Ordner danach aus (die beiden Gruppen-Dateien nur, wenn Schritt 2a gemacht wurde):

```
eingang
├── AN_GEVER_30112026_132054.xlsx
├── AN_EGOV_30112026_132231.xlsx
├── AN_GEVER_Gruppen_02122026_161530.xlsx
├── AN_EGOV_Gruppen_02122026_161655.xlsx
└── LIESMICH.txt
```

Sie müssen nicht angeben, welche Datei welche ist. Das Werkzeug erkennt es selbst.

## Schritt 4 – Werkzeug starten

1. Doppelklick auf **`OS-Abgleich starten.cmd`**.
2. Ein schwarzes Fenster öffnet sich. Nach einigen Sekunden steht dort eine Zusammenfassung, zum Beispiel:

   ```
   Positionen GEVER / E-Gov:        1345 / 1333
   Neue Positionen für E-Gov:       27
   Geänderte Zellen:                981
   Offene Entscheide (Konflikte):   16
   Federführende OE:                aus GEVER; 106 von 117 GEVER-Gruppen in E-Gov zugeordnet
   Hinweise:                        37 (davon «Bitte prüfen»: 31)

     [OK] Importdatei lässt sich wieder einlesen
     [OK] ...
   Prüfbericht: ...\ausgabe\Pruefbericht_20261223_143732.xlsx
   Importdatei: ...\ausgabe\AN_EGOV_IMPORT_20261223_143732.xlsx
   ```

   Die Zahlen hängen von Ihren Exporten ab. Ohne die beiden Gruppen-Exporte (Schritt 2a) steht in der Zeile
   «Federführende OE» stattdessen `bleibt wie in E-Gov (keine Gruppen-Exporte angegeben)`, und es sind weniger
   geänderte Zellen (mit den Exporten vom 30.11.2026: 740 statt 981).

3. Kontrollieren: Steht vor **jeder** Zeile `[OK]`? Dann Enter drücken; das Fenster schliesst sich.

Steht irgendwo `[FEHLER]` oder `ABBRUCH`, lesen Sie weiter unten bei «Was tun, wenn …».

Wer lieber die Kommandozeile benutzt:

```bash
python os_abgleich.py --gever eingang/AN_GEVER_30112026_132054.xlsx --egov eingang/AN_EGOV_30112026_132231.xlsx
```

## Schritt 5 – Prüfbericht kontrollieren

Im Ordner `ausgabe` die Datei **`Pruefbericht_….xlsx`** öffnen (die neueste). Gehen Sie die Blätter in dieser
Reihenfolge durch:

1. **Übersicht**
   - Steht oben «Importdatei erzeugt …»? Sind alle Selbsttests **grün** («bestanden»)?
   - Stimmen die Kennzahlen ungefähr mit Ihrer Erwartung überein? Nach einer kleinen OS-Änderung sollten nur
     wenige Zellen geändert sein. Sind es plötzlich Hunderte, stimmt etwas nicht – nicht importieren, nachfragen.
2. **Statusänderungen** – das wichtigste Blatt. Hier steht jede Position, die in E-Gov
   - **aktiviert** wird (grün): Soll E-Gov diese Position wirklich neu führen?
   - **deaktiviert** wird (gelb): Liegen in E-Gov noch offene Dossiers auf dieser Position? Wenn ja, zuerst klären.
   - **neu angelegt** wird (blau): Gibt es diese Position im OS tatsächlich neu?
3. **Änderungsmuster** – zeigt verdichtet, welche Werte sich wie oft ändern (z. B. «Aufbewahrungsfrist 10 → 5:
   17 Zellen, davon 16 an aktiven Positionen»). Achten Sie besonders auf die Spalte «davon an in E-Gov aktiven
   Positionen»: Diese Änderungen wirken sich auf neu eröffnete Dossiers in E-Gov aus.
4. **Hinweise** – zuoberst stehen die Zeilen mit **«Bitte prüfen»** (Spalte «Prüfung»). Jede davon lesen und
   beurteilen; die Zeilen «zur Kenntnis» darunter genügt es zu überfliegen. Typische Hinweise:
   - «Prüfvermerk: E-Gov-eigene Untergruppe bleibt»: E-Gov verwendet eine feinere Organisationseinheit, als GEVER
     nennt. Sie bleibt stehen. Ist sie richtig? Wenn nicht: die federführende Organisationseinheit dieser Position in
     E-Gov von Hand umstellen.
   - «Prüfvermerk: Gruppe ohne Entsprechung in E-Gov» und «Prüfvermerk: Gruppe in E-Gov inaktiv»: GEVER nennt für
     diese Position eine Organisationseinheit, die es in E-Gov nicht gibt oder die dort inaktiv ist. Die Position
     behält ihre bisherige Einheit. Abhilfe: die Gruppe in E-Gov nachbilden bzw. aktivieren (siehe Schritt 6,
     «Gruppen»).
   - «Nur in E-Gov: geerbte Werte ändern sich»: Positionen, die es im GEVER-OS nicht gibt, bleiben unangetastet.
     Sie erben aber Werte von der übergeordneten Position, und diese ändert sich. Der Hinweis nennt jeden Wert
     vorher und nachher. Ist das richtig? Wenn nicht: den bisherigen Wert an der Position in E-Gov ausdrücklich
     eintragen. Besonders genau hinsehen, wenn die Position **aktiv** ist.
   - «Struktur verschieden»: Eine Position hat in einem System Unterpositionen, im andern nicht. Zur Klärung an
     die OS-verantwortliche Stelle.
   - «Federführung ändert an aktiver E-Gov-Position»: Ist die neue Organisationseinheit richtig?
   - «Titeländerung an aktiver E-Gov-Position»: Ist der neue Titel richtig?
   - «Einstellung aus GEVER ändert E-Gov»: Eine technische Einstellung (z. B. Verschachtelungstiefe, Gültig bis)
     kommt neu aus GEVER. Ist das gewollt?
   - «Aktenzeichenbildung …»: Aktenzeichen würden anders gebildet als bisher bzw. als in GEVER – melden.
   - «Schutzregel: Einschränkung nicht übernommen»: GEVER würde eine in E-Gov aktive Position verstecken oder ihre
     Gültigkeit verkürzen. Das Werkzeug hat das **nicht** übernommen. Ist die Einschränkung gewollt, in E-Gov von
     Hand setzen.
   - «Referenz nicht nachgewiesen»: Ein GEVER-Wert wurde vorsichtshalber nicht übernommen.
   - «Positionsnummer nicht angeglichen»: Kurzbezeichnung und Trennzeichen einer Position liessen sich nicht an
     GEVER angleichen, ohne die Nummer einer anderen Position zu verändern – melden.
   - «GEVER-Stammdaten prüfen»: Die Angaben in GEVER sind widersprüchlich.
5. **Entscheide** und – falls vorhanden – **Gruppen**: siehe Schritt 6.

Die Blätter «Positionen» und «Zelländerungen» enthalten alle Einzelheiten zum Nachschlagen (mit Filter in der
Kopfzeile). Das Blatt «Nur in E-Gov» führt die Positionen auf, die es im GEVER-OS nicht gibt, samt den geerbten
Werten, die sich bei ihnen ändern. Das Blatt «Vergleich mit GEVER» zeigt für jede Spalte, an wie vielen Positionen
E-Gov nach dem Abgleich mit GEVER übereinstimmt – und weshalb an den übrigen nicht.

## Schritt 6 – Entscheide eintragen (nur wenn das Blatt «Entscheide» Zeilen enthält)

Auf dem Blatt **Entscheide** stehen Positionen, bei denen GEVER und E-Gov sich widersprechen. Das Werkzeug lässt
diese Positionen in E-Gov **unverändert**, bis Sie entschieden haben.

1. In der **gelben Spalte «Entscheid»** je Zeile einen Wert aus der Liste wählen:

   | Wert | Bedeutung |
   |---|---|
   | `E-Gov führt` | Die Position gehört zu E-Gov. Sie bleibt/wird dort aktiv. **Danach in GEVER nachführen** (Auswahl möglich = Nein, Vermerk E-Gov). |
   | `GEVER führt` | Die Position gehört zu GEVER. Sie wird in E-Gov ausgeschaltet. |
   | `belassen` | Bewusst so lassen, wie es ist. |

   Wenn Sie unsicher sind: Feld leer lassen. Dann passiert mit dieser Position nichts.
2. In der Spalte «Bemerkung» kurz begründen (wer hat wann entschieden).
3. Den Prüfbericht **speichern** und schliessen.
4. Den gespeicherten Prüfbericht in den Ordner **`eingang`** verschieben.
5. Das Werkzeug **nochmals starten** (Schritt 4). Es liest Ihre Entscheide und erzeugt einen neuen Prüfbericht und
   eine neue Importdatei.
6. Den **neuen** Prüfbericht kontrollieren (Schritt 5). Ihre Entscheide stehen wieder auf dem Blatt «Entscheide».

Beim nächsten Abgleich (Wochen oder Monate später) legen Sie den letzten Prüfbericht wieder in `eingang`. So bleiben
frühere Entscheide erhalten.

### Gruppen: fehlende Gruppen nachbilden oder von Hand zuordnen (nur wenn das Blatt «Gruppen» vorhanden ist)

Das Blatt **Gruppen** zeigt, welche Organisationseinheit von GEVER welcher in E-Gov entspricht. Fast alle werden
automatisch gefunden. Zuoberst stehen – in der Spalte «Zuordnung» farbig hinterlegt – die Gruppen, die im OS
verwendet werden, in E-Gov aber fehlen; in der Spalte «Bemerkung» stehen die betroffenen Positionen.

**Weg A – die Gruppe in E-Gov nachbilden (so von BAKOM vorgesehen):**

1. Die Gruppe in E-Gov anlegen lassen: **Kurzbezeichnung und Bezeichnung genau wie in GEVER** (Spalten
   «Kurzbezeichnung GEVER» und «Bezeichnung GEVER» im Blatt «Gruppen»), unter der Gruppe aus der Spalte
   «Vorschlag (übergeordnete Gruppe)», aktiv.
2. Die Gruppen **neu aus E-Gov exportieren** (Schritt 2a) und im Ordner `eingang` den alten Gruppen-Export von
   E-Gov ersetzen.
3. Das Werkzeug nochmals starten. Die Gruppe ist jetzt zugeordnet, der Prüfvermerk verschwunden.

**Weg B – eine bestehende E-Gov-Gruppe an ihre Stelle setzen:**

1. Für die Zeile entscheiden, welche E-Gov-Gruppe an die Stelle der fehlenden treten soll. Die Spalte «Vorschlag»
   nennt die übergeordnete Gruppe; weiter unten im Blatt stehen die Gruppen, die es nur in E-Gov gibt.
2. In der **gelben Spalte «E-Gov-Gruppe von Hand»** die Kurzbezeichnung dieser E-Gov-Gruppe eintragen
   (z. B. `BAKOM-DIR-STAB`).
3. Speichern, den Prüfbericht in `eingang` legen und das Werkzeug nochmals starten – wie bei den Entscheiden.

Geschieht keines von beiden, behält die betroffene Position in E-Gov ihre bisherige federführende
Organisationseinheit, und der Prüfvermerk bleibt stehen.

Weiter unten im Blatt, bei den Gruppen, die es nur in E-Gov gibt, kann **«nur in E-Gov – Prüfvermerk»** stehen. Das
heisst: Diese Untergruppe bleibt an den genannten Positionen federführend, obwohl GEVER die übergeordnete Gruppe
nennt. Hier ist nichts einzutragen – nur zu bestätigen, dass das stimmt (siehe Schritt 5, Hinweise).

## Schritt 7 – Freigabe und Ablage

1. Eine zweite Person kontrolliert den Prüfbericht (Vier-Augen-Prinzip).
2. Im GEVER-Dossier zum OS ablegen: beide Exporte, Prüfbericht, Importdatei.
3. Erst jetzt die Importdatei `AN_EGOV_IMPORT_….xlsx` an die Stelle weitergeben, die in E-Gov importiert.

> Die Importdatei gehört **zu genau diesem** E-Gov-Export. Wurde in E-Gov seit dem Export etwas am OS geändert, den
> Export neu ziehen und von Schritt 2 an wiederholen.

## Schritt 8 – Import in E-Gov

1. **Zuerst in der Testumgebung** importieren, falls eine vorhanden ist. **[noch zu ergänzen: Menüpfad, Optionen]**
2. Läuft der Import ohne Fehlermeldung, in der Testumgebung drei Stichproben machen:
   - eine Position aus dem Blatt «Statusänderungen» (ist sie jetzt aktiv bzw. vorhanden?),
   - eine Position, die in GEVER geführt wird, z. B. 122.2 (ist sie weiterhin **nicht** aktiv?),
   - eine Position mit geänderter Archivwürdigkeit aus dem Blatt «Zelländerungen».
3. Danach in der Produktion importieren.

Die Importdatei vor dem Import **nicht** in Excel öffnen und speichern.

## Schritt 9 – Kontrolllauf

So prüfen Sie, ob der Import genau das bewirkt hat, was im Prüfbericht stand:

1. Das OS **nochmals aus E-Gov exportieren**.
2. Im Ordner `eingang` den alten E-Gov-Export durch den neuen ersetzen (GEVER-Export und Prüfbericht bleiben).
3. Werkzeug starten.
4. Erwartetes Ergebnis:

   ```
   Neue Positionen für E-Gov:       0
   Geänderte Zellen:                0
   ```

Stehen dort andere Zahlen, hat der Import nicht alles übernommen. Den neuen Prüfbericht öffnen – er zeigt genau,
welche Zellen noch abweichen – und die importierende Stelle informieren.

---

## Was tun, wenn …

| Meldung / Beobachtung | Ursache | Lösung |
|---|---|---|
| `Im Ordner «eingang» müssen genau ein GEVER-Export und genau ein E-Gov-Export liegen` | Es liegen zu viele oder zu wenige Exporte im Ordner. | Alte Dateien aus `eingang` entfernen, erneut starten. |
| `… stammt laut Blatt «Inhalt» aus E-Gov. Wurden die Dateien vertauscht?` | Die Dateien wurden mit `--gever` / `--egov` vertauscht angegeben. | Zuordnung korrigieren (oder ohne Angaben über den Ordner `eingang` starten). |
| `Der E-Gov-Export … enthält Formeln` oder `… hat einen unerwarteten inneren Aufbau` | Der Export wurde in einer Office-Anwendung geöffnet und gespeichert. | Export neu aus Acta Nova herunterladen und unverändert verwenden. |
| `… ist keine lesbare Excel-Datei` | Datei beschädigt oder keine `.xlsx`-Datei. | Export wiederholen. |
| `Die Positionsnummer … kommt mehrfach vor` | Im Export gibt es zwei Positionen mit derselben Nummer. | Im betreffenden System bereinigen (Records Management). |
| `Im Blatt «Entscheide» … sind Einträge fehlerhaft` | In der Spalte «Entscheid» steht ein Wert, der nicht in der Liste ist. | Wert aus der Auswahlliste wählen, speichern, erneut starten. |
| `Im Blatt «Gruppen» sind von Hand eingetragene Zuordnungen fehlerhaft` | Die eingetragene Kurzbezeichnung gibt es in E-Gov nicht (Tippfehler?). | Kurzbezeichnung aus dem Blatt «Gruppen», Spalte «Kurzbezeichnung E-Gov», übernehmen. |
| `… liegt nur ein Gruppen-Export` | Es wurde nur der Gruppen-Export eines Systems abgelegt. | Den zweiten Gruppen-Export dazulegen – oder beide weglassen. |
| `[FEHLER]` bei einem Selbsttest, keine Importdatei im Ordner `ausgabe` | Das Werkzeug hat einen Widerspruch in seinem eigenen Ergebnis entdeckt. | **Nichts importieren.** Prüfbericht und beide Exporte an die für das Werkzeug zuständige Person geben. |
| `Python wurde auf diesem Computer nicht gefunden` | Python ist nicht installiert. | Siehe «Einmalige Einrichtung». |
| Viel mehr Änderungen als erwartet | Falscher oder alter Export; oder im OS wurde viel umgestellt. | Exportdatum prüfen (Blatt «Übersicht»). Im Zweifel nicht importieren. |
| Hinweis `Spalte ohne Regel` | Der E-Gov-Export enthält eine Spalte, die das Werkzeug noch nicht kennt (z. B. nach einem Update von Acta Nova). | Die Spalte bleibt unverändert. Der für das Werkzeug zuständigen Person melden, damit die Regel ergänzt wird. |
| Eine technische Einstellung soll in E-Gov bleiben, wie sie ist | Das Werkzeug übernimmt sie sonst aus GEVER. | Über die Kommandozeile mit `--belassen EIGENSCHAFT` starten (Namen: Blatt «Spaltenregeln», letzter Teil des technischen Namens). |
| Nach dem Import stimmt etwas nicht | – | Den aufbewahrten ursprünglichen E-Gov-Export (Schritt 2) zurück importieren lassen. Er sollte die alten Werte wiederherstellen (wird beim Testimport bestätigt, Annahme A6 im Lösungsvorschlag). Neu angelegte Positionen bleiben bestehen, sind aber inaktiv. |

---

## Begriffe

| Begriff | Bedeutung |
|---|---|
| Position | Eintrag im Ordnungssystem, z. B. 122.2 |
| Endposition (Rubrik) | Position ohne Unterpositionen; nur hier werden Dossiers eröffnet |
| Strukturknoten | Position mit Unterpositionen; dient nur der Gliederung |
| Aktiv | Position ist im System sichtbar und nutzbar |
| Auswahl möglich | Auf dieser Position dürfen neue Dossiers eröffnet werden |
| Markierung «E-Gov» | Vermerk in GEVER, dass die Geschäfte dieser Position in E-Gov geführt werden |
| Wirksamer Wert | der Wert, der tatsächlich gilt – entweder an der Position selbst eingetragen oder von oben geerbt (`*`) |
| TransportID | technische Kennung einer Position; bleibt in E-Gov unverändert |
| Prüfbericht | Excel-Datei mit allen geplanten Änderungen, zur Kontrolle |
| Importdatei | Excel-Datei, die in E-Gov importiert wird |
