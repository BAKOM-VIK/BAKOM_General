# -*- coding: utf-8 -*-
"""Automatische Tests für os_abgleich.py (nur Standardbibliothek; openpyxl wird, falls vorhanden,
als unabhängiger zweiter Leser zur Gegenkontrolle verwendet).

Aufruf im Ordner «os-abgleich»:   python -m unittest discover -s tests -v
"""

import datetime as dt
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))
sys.path.insert(0, str(HIER.parent))

import hilfe  # noqa: E402
import os_abgleich as oa  # noqa: E402

try:
    import openpyxl  # noqa: E402
except ImportError:  # pragma: no cover
    openpyxl = None

STILL = lambda text: None  # noqa: E731


class Basis(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ordner = Path(self._tmp.name)
        self.addCleanup(self._tmp.cleanup)

    def lauf(self, gever_zeilen=None, egov_zeilen=None, entscheide=None, gruppen=False, beispiel=None, **optionen):
        gever, egov = hilfe.schreibe_beispiel(self.ordner, gever_zeilen, egov_zeilen, **(beispiel or {}))
        self.gever_pfad, self.egov_pfad = gever, egov
        if gruppen:
            paar = gruppen if isinstance(gruppen, tuple) else (None, None)
            optionen["gruppen_gever_pfad"], optionen["gruppen_egov_pfad"] = hilfe.schreibe_gruppen(self.ordner, *paar)
        ergebnis = oa.lauf(gever, egov, self.ordner / "aus", entscheide_pfad=entscheide, melde=STILL,
                           zeitpunkt=dt.datetime(2026, 12, 2, 8, 0, len(list((self.ordner).glob("aus/*"))) % 60),
                           **optionen)
        self.ergebnis = ergebnis
        self.abgleich = ergebnis["abgleich"]
        for name, ok, detail in ergebnis["tests"]:
            self.assertTrue(ok, "Selbsttest fehlgeschlagen: %s – %s" % (name, detail))
        self.assertTrue(ergebnis["ok"])
        self.aus = oa.Export(ergebnis["import"])
        return ergebnis

    def zeile(self, nummer):
        return self.aus.zeile_von_tid[self.aus.tid_von_nummer[nummer]]

    def wirksam(self, nummer, eigenschaft):
        return self.aus.wirksam(self.aus.tid_von_nummer[nummer], eigenschaft)

    def entscheide_datei(self, wahl):
        """Füllt das Blatt «Entscheide» eines Prüfberichts aus (wie ein Mensch in Excel) und liefert den Pfad."""
        if openpyxl is None:
            self.skipTest("openpyxl nicht installiert (wird nur für diesen Test benötigt)")
        mappe = openpyxl.load_workbook(self.ergebnis["bericht"])
        blatt = mappe["Entscheide"]
        kopf = [zelle.value for zelle in blatt[1]]
        sp_pos, sp_ent = kopf.index("Position") + 1, kopf.index("Entscheid") + 1
        gefunden = set()
        for nr in range(2, blatt.max_row + 1):
            position = blatt.cell(nr, sp_pos).value
            if position in wahl:
                blatt.cell(nr, sp_ent).value = wahl[position]
                gefunden.add(position)
        self.assertEqual(gefunden, set(wahl), "nicht alle Positionen im Blatt «Entscheide» gefunden")
        pfad = self.ordner / "Pruefbericht_mit_Entscheiden.xlsx"
        mappe.save(pfad)
        return pfad


class TestLesen(Basis):
    def test_positionsnummern_und_vererbung(self):
        gever, egov = hilfe.schreibe_beispiel(self.ordner)
        g, e = oa.Export(gever), oa.Export(egov)
        self.assertFalse(g.ist_egov)
        self.assertTrue(e.ist_egov)
        self.assertEqual(sorted(g.tid_von_nummer), ["0", "01", "011", "012", "02", "4", "45", "451", "451.0", "451.1",
                                                     "451.2", "451.9", "452", "9", "91"])
        # gleiche Nummer trotz anderer Modellierung (Kurzbezeichnung «.1» ohne Trennzeichen) und anderer TransportID
        self.assertEqual(e.tid_von_nummer["451.1"], "CCCCCCCC-0000-0000-0000-000000000002")
        self.assertEqual(g.tid_von_nummer["451.1"], "AAAAAAAA-0000-0000-0000-000000000001")
        # Vererbung: '*' wird über die Hierarchie bis zur Standardeinstellung aufgelöst
        self.assertEqual(g.wirksam(g.tid_von_nummer["011"], "DefaultDeletionModeCH"), hilfe.A)
        self.assertEqual(g.wirksam(g.tid_von_nummer["451.9"], "DefaultDeletionBackupYears"), 5)
        self.assertEqual(g.wirksam(g.tid_von_nummer["011"], "PublicDisclosureIntention"), hilfe.ZUPRUEFEN)
        self.assertEqual(g.wirksam(g.tid_von_nummer["011"], "LeadingGroup"), "BAKOM-DIR:TenantGroup")
        self.assertIsNone(e.wirksam(e.tid_von_nummer["92"], "DefaultDeletionBackupYears"))
        # Datentypen
        zeile = g.zeile_von_tid["ActaNova-011-BAKOM"]
        self.assertIs(zeile["IsActive"], True)
        self.assertEqual(zeile["ValidFrom"], dt.datetime(2012, 5, 11))
        self.assertEqual(zeile["Remark"], "Protokolle und Einladungen")
        self.assertIn("\n", g.zeile_von_tid["ActaNova-451.0-BAKOM"]["Remark"])

    def test_vertauschte_dateien_werden_abgelehnt(self):
        gever, egov = hilfe.schreibe_beispiel(self.ordner)
        with self.assertRaises(oa.Abbruch) as fehler:
            oa.lauf(egov, gever, self.ordner / "aus", melde=STILL)
        self.assertIn("vertauscht", str(fehler.exception))

    def test_keine_excel_datei(self):
        pfad = self.ordner / "kaputt.xlsx"
        pfad.write_text("das ist keine Excel-Datei", encoding="utf-8")
        with self.assertRaises(oa.Abbruch):
            oa.Export(pfad)


class TestAbgleich(Basis):
    def test_transportids_und_struktur_bleiben_erhalten(self):
        self.lauf()
        vorher = oa.Export(self.egov_pfad)
        for alt, neu in zip(vorher.positionen, self.aus.positionen):
            for eig in ("TransportID", "ParentSubjectArea", "TopLevelSubjectArea"):
                self.assertEqual(alt[eig], neu[eig])
            self.assertEqual(alt["_zeile"], neu["_zeile"])
            # die Positionsnummer jeder Position bleibt gleich
            self.assertEqual(vorher.nummer[alt["TransportID"]], self.aus.nummer[neu["TransportID"]])
        # Technische Einstellungen stimmen im Beispiel bereits mit GEVER überein: keine Zelle ändert sich.
        # Die federführende OE bleibt ohne Gruppen-Exporte, wie sie ist.
        for alt, neu in zip(vorher.positionen, self.aus.positionen):
            for eig in ("DelimiterPrefixForFile", "LeadingGroup", "ReferenceNumberCreationModeFile", "ValidFrom", "IsHidden",
                        "MaxSubFileNestingLevelForFile", "CopyRecipientsAttachmentTemplate", "ValidTo"):
                self.assertEqual(alt[eig], neu[eig], eig)

    def test_kurzbezeichnung_und_trennzeichen_kommen_aus_gever(self):
        """E-Gov schreibt 451.1 als «.1» ohne Trennzeichen, GEVER als «1» mit Trennzeichen «.». Angeglichen wird
        die Schreibweise – die Positionsnummer bleibt 451.1."""
        self.lauf()
        vorher = oa.Export(self.egov_pfad)
        tid = "CCCCCCCC-0000-0000-0000-000000000002"
        self.assertEqual((vorher.zeile_von_tid[tid]["ShortName"], vorher.zeile_von_tid[tid]["LeadingShortNameSeparator"]),
                         (".1", None))
        self.assertEqual((self.zeile("451.1")["ShortName"], self.zeile("451.1")["LeadingShortNameSeparator"]), ("1", "."))
        self.assertEqual(self.aus.nummer[tid], "451.1")
        self.assertEqual(self.zeile("451.1")["TransportID"], tid)
        # sonst ändert sich an Kurzbezeichnung und Trennzeichen nichts
        geaendert = sorted((x["pos"].nr, x["eig"]) for x in self.abgleich.aenderungen
                           if x["eig"] in ("ShortName", "LeadingShortNameSeparator"))
        self.assertEqual(geaendert, [("451.1", "LeadingShortNameSeparator"), ("451.1", "ShortName")])

    def test_positionsnummer_wird_nicht_angeglichen_wenn_eine_e_gov_position_das_trennzeichen_erbt(self):
        """Erbt eine nur in E-Gov vorhandene Unterposition das Trennzeichen, bliebe ihre Nummer nicht gleich."""
        egov = hilfe.beispiel_egov()
        egov.append(hilfe.e("451.1x", "CCCCCCCC-0000-0000-0000-000000000002", "x", "Nur in E-Gov", trenner=hilfe.STERN))
        self.lauf(egov_zeilen=egov)
        self.assertEqual((self.zeile("451.1")["ShortName"], self.zeile("451.1")["LeadingShortNameSeparator"]), (".1", None))
        self.assertIn("451.1x", self.aus.tid_von_nummer)       # die Nummer der E-Gov-Unterposition ist unverändert
        self.assertEqual([h[1] for h in self.abgleich.hinweise if h[0] == "Positionsnummer nicht angeglichen"], ["451.1"])
        self.assertEqual(self.abgleich.pos["451.1"].gesperrt["ShortName"], oa.G_NUMMER)

    def test_invertierung(self):
        self.lauf()
        # von E-Gov geführt: aktiv und wählbar
        for nummer in ("451.0", "451.1"):
            self.assertIs(self.zeile(nummer)["IsActive"], True, nummer)
            self.assertIs(self.zeile(nummer)["CanBeSelected"], True, nummer)
        # von GEVER geführt: inaktiv (in GEVER sind sie aktiv!)
        for nummer in ("011", "02", "91", "451.9", "452"):
            self.assertIs(self.zeile(nummer)["IsActive"], False, nummer)
        # Strukturknoten: aktiv, weil Unterposition aktiv; nie wählbar
        for nummer in ("4", "45", "451", "0", "01"):
            self.assertIs(self.zeile(nummer)["IsActive"], True, nummer)
            self.assertIs(self.zeile(nummer)["CanBeSelected"], False, nummer)
        # Konflikte bleiben ohne Entscheid unverändert
        self.assertEqual(sorted((p.nr, p.konflikt) for p in self.abgleich.konflikte),
                         [("012", "K1"), ("451.2", "K2"), ("92", "K4")])
        self.assertIs(self.zeile("012")["IsActive"], True)
        self.assertIs(self.zeile("451.2")["IsActive"], True)
        self.assertIs(self.zeile("451.2")["CanBeSelected"], False)
        self.assertIs(self.zeile("92")["IsActive"], True)
        self.assertEqual(len(self.abgleich.offene_konflikte), 3)

    def test_bemerkungen(self):
        self.lauf()
        # Der GEVER-Hinweis «… in der Fachapplikation E-Gov geführt» gelangt nie nach E-Gov
        for zeile in self.aus.positionen:
            self.assertNotIn("Fachapplikation", zeile["Remark"] or "")
        # Der E-Gov-Hinweis «… in GEVER geführt» wird entfernt, sobald E-Gov die Position führt
        self.assertIsNone(self.zeile("451.1")["Remark"])
        # Fachliche Beschreibungen werden übernommen
        self.assertEqual(self.zeile("011")["Remark"], "Protokolle und Einladungen")
        self.assertEqual(self.zeile("451.2")["Remark"], "wird nicht mehr angeboten")

    def test_metadaten_werden_wirksam_uebernommen(self):
        self.lauf()
        g = self.abgleich.gever
        for nummer, tid in g.tid_von_nummer.items():
            for eig in ("DefaultDeletionModeCH", "DefaultDeletionBackupYears", "PublicDisclosureIntention", "Name:de"):
                erwartet = g.wirksam(tid, eig)
                if nummer == "012" and eig == "DataProtection":
                    continue
                self.assertEqual(self.wirksam(nummer, eig), erwartet, "%s/%s" % (nummer, eig))
        self.assertEqual(self.zeile("011")["Name:de"], "Sitzungen")
        self.assertEqual(self.zeile("451.1")["ArchivalValueReasonOptional"], "jedes 100. Dossier")
        self.assertEqual(self.zeile("451.1")["DefaultDeletionModeCH"], hilfe.S)
        # Zelle, die erbt und nach Änderung der übergeordneten Position weiterhin stimmt, bleibt '*'
        self.assertEqual(self.zeile("011")["DefaultDeletionBackupYears"], "*")
        self.assertEqual(self.zeile("0")["DefaultDeletionBackupYears"], 10)

    def test_leerer_gever_wert_loescht_nichts(self):
        self.lauf()
        self.assertEqual(self.zeile("011")["ArchivalValueReasonOptional"], "Rechtliche Relevanz")

    def test_nur_in_egov_wird_angezeigt_und_nicht_veraendert(self):
        """Vorgabe 9: Die Zeile einer Position, die es nur in E-Gov gibt, bleibt unangetastet. Erbt sie einen Wert und
        ändert sich die übergeordnete Position, ändert sich ihr wirksamer Wert mit – das wird gemeldet."""
        self.lauf()
        vorher = oa.Export(self.egov_pfad)
        tid = vorher.tid_von_nummer["92"]
        alt, neu = vorher.zeile_von_tid[tid], self.aus.zeile_von_tid[tid]
        for spalte in vorher.spalten:
            self.assertEqual(alt[spalte.eigenschaft], neu[spalte.eigenschaft], spalte.eigenschaft)
        self.assertEqual([x for x in self.abgleich.aenderungen if x["pos"].nr == "92"], [])
        # «9» erhält aus GEVER die Aufbewahrungsfrist 0; «92» erbt («*») und folgt
        self.assertEqual(self.zeile("9")["DefaultDeletionBackupYears"], 0)
        self.assertEqual(self.zeile("92")["DefaultDeletionBackupYears"], "*")
        self.assertIsNone(vorher.wirksam(tid, "DefaultDeletionBackupYears"))
        self.assertEqual(self.aus.wirksam(tid, "DefaultDeletionBackupYears"), 0)
        p = self.abgleich.pos["92"]
        self.assertEqual(p.erbt_neu["DefaultDeletionBackupYears"], (None, 0))
        self.assertNotIn("DataProtection", p.erbt_neu)          # ausdrücklich gesetzt: erbt nicht
        hinweise = [h for h in self.abgleich.hinweise if h[0] == "Nur in E-Gov: geerbte Werte ändern sich"]
        self.assertEqual([h[1] for h in hinweise], ["92"])
        self.assertIn("aktiv", hinweise[0][4])
        self.assertIn("Nur in E-Gov: geerbte Werte ändern sich", oa.PRUEF_ARTEN)
        self.assertIs(self.zeile("92")["IsActive"], True)
        self.assertEqual(self.abgleich.aktion(p), "Konflikt – Status unverändert")     # 92 ist aktiv: Konflikt K4

    def test_mehrere_positionen_nur_in_egov_mit_gleicher_aenderung_stehen_in_einem_hinweis(self):
        egov = hilfe.beispiel_egov()
        for kurz in ("3", "4"):      # zwei inaktive Positionen 93 und 94, die es nur in E-Gov gibt und die erben
            egov.append(hilfe.e("9" + kurz, "9", kurz, "Nur in E-Gov " + kurz, DefaultDeletionBackupYears=hilfe.STERN))
        self.lauf(egov_zeilen=egov)
        hinweise = [h for h in self.abgleich.hinweise if h[0] == "Nur in E-Gov: geerbte Werte ändern sich"]
        self.assertEqual(sorted(h[1] for h in hinweise), ["", "92"])            # 92 (aktiv) einzeln, 93 und 94 zusammen
        gemeinsam = [h for h in hinweise if h[1] == ""][0]
        self.assertIn("93, 94", gemeinsam[4])
        self.assertIn("inaktiv", gemeinsam[4])
        for nummer in ("93", "94"):
            self.assertEqual(self.zeile(nummer)["DefaultDeletionBackupYears"], "*")
            self.assertEqual(self.abgleich.aktion(self.abgleich.pos[nummer]),
                             "nur in E-Gov – Zeile unverändert, 1 geerbter Wert ändert sich")

    def test_unbekannter_verweis_wird_nicht_geschrieben(self):
        self.lauf()
        self.assertEqual(self.zeile("012")["DataProtection"], hilfe.DS_OFFEN)
        arten = [h[0] for h in self.abgleich.hinweise]
        self.assertIn("Referenz nicht nachgewiesen", arten)

    def test_unbekannter_verweis_mit_freigabe(self):
        self.lauf(erlaubte_referenzen=[hilfe.DS_VERTRAULICH])
        self.assertEqual(self.zeile("012")["DataProtection"], hilfe.DS_VERTRAULICH)

    def test_neue_position(self):
        self.lauf()
        self.assertEqual([p.nr for p in self.abgleich.neue], ["452"])
        neu = self.zeile("452")
        self.assertEqual(neu["TransportID"], "11111111-2222-3333-4444-555555555555")
        self.assertEqual(neu["ParentSubjectArea"], "45:SubjectArea")
        self.assertEqual(neu["TopLevelSubjectArea"], hilfe.HIER_EGOV + ":TopLevelSubjectArea")
        self.assertEqual(neu["ShortName"], "2")
        self.assertIsNone(neu["LeadingShortNameSeparator"])
        self.assertIs(neu["IsActive"], False)
        self.assertEqual(neu["Name:de"], "Neue Rubrik")
        self.assertEqual(neu["DefaultDeletionModeCH"], hilfe.A)
        self.assertEqual(neu["DefaultDeletionBackupYears"], 5)
        self.assertEqual(neu["ValidFrom"], dt.datetime(2026, 3, 1))
        self.assertEqual(neu["ReferenceNumberCreationModeFile"], "Numerator")
        self.assertEqual(neu["DelimiterPrefixForFile"], "-")              # wirksamer GEVER-Wert, nie der Rohwert «*»
        self.assertEqual(neu["MaxSubFileNestingLevelForFile"], "*")       # erbt, wo das Geerbte stimmt
        self.assertIs(neu["IsHidden"], False)
        self.assertIsNone(neu["ValidTo"])
        self.assertIsNone(neu["LeadingGroup"])  # «BAKOM-TP» ist in E-Gov nicht nachgewiesen
        # steht als letzte Zeile, nach allen bestehenden
        self.assertEqual(self.aus.positionen[-1]["TransportID"], neu["TransportID"])
        self.assertEqual(neu["_zeile"], len(self.aus.positionen) + 1)

    def test_neue_position_mit_e_gov_schema_der_transportid(self):
        gever = hilfe.beispiel_gever()
        gever.append(hilfe.g("ActaNova-92-BAKOM", "ActaNova-9-BAKOM", "3", "Noch eine", trenner=None))
        gever[-1]["TransportID"] = "ActaNova-93-BAKOM"
        self.lauf(gever_zeilen=gever)
        self.assertEqual(self.zeile("93")["TransportID"], "93")

    def test_verschobene_position_wird_nicht_blind_angelegt(self):
        # GEVER: Position «91» wurde nach «46» verschoben/umnummeriert, behält aber ihre TransportID
        gever = [z for z in hilfe.beispiel_gever() if z["TransportID"] != "ActaNova-91-BAKOM"]
        gever.append(hilfe.g("ActaNova-91-BAKOM", "ActaNova-4-BAKOM", "6", "Test (verschoben)"))
        self.lauf(gever_zeilen=gever)
        self.assertNotIn("46", self.aus.tid_von_nummer)
        self.assertIn("TransportID-Kollision", [h[0] for h in self.abgleich.hinweise])
        self.assertIn("91", self.aus.tid_von_nummer)  # bestehende Position bleibt unangetastet

    def test_spalte_belassen(self):
        self.lauf(belassen=["PublicDisclosureIntention"])
        self.assertEqual(self.zeile("451.0")["PublicDisclosureIntention"], hilfe.ZUPRUEFEN)   # E-Gov-Wert bleibt
        self.assertEqual(self.zeile("451.9")["PublicDisclosureIntention"], hilfe.ZUGAENGLICH)
        with self.assertRaises(oa.Abbruch):
            self.lauf(belassen=["GibtEsNicht"])

    def test_wiederholung_ist_stabil(self):
        """Wird die erzeugte Importdatei wieder als E-Gov-Stand verwendet, ändert ein zweiter Lauf nichts mehr."""
        self.lauf()
        zweiter = oa.Abgleich(oa.Export(self.gever_pfad), oa.Export(self.ergebnis["import"]))
        self.assertEqual(zweiter.aenderungen, [])
        self.assertEqual(zweiter.neue, [])


class TestEntscheide(Basis):
    def test_entscheide_werden_angewendet(self):
        self.lauf()
        pfad = self.entscheide_datei({"012": "GEVER führt", "451.2": "E-Gov führt", "92": "belassen"})
        self.lauf(entscheide=pfad)
        # 012: GEVER führt -> in E-Gov deaktiviert; Knoten 01 und 0 verlieren ihre letzte aktive Unterposition
        self.assertIs(self.zeile("012")["IsActive"], False)
        self.assertIs(self.zeile("01")["IsActive"], False)
        self.assertIs(self.zeile("0")["IsActive"], False)
        # 451.2: E-Gov führt -> aktiv und wählbar
        self.assertIs(self.zeile("451.2")["IsActive"], True)
        self.assertIs(self.zeile("451.2")["CanBeSelected"], True)
        # 92: belassen -> unverändert, gilt aber als entschieden
        self.assertIs(self.zeile("92")["IsActive"], True)
        self.assertEqual(self.abgleich.offene_konflikte, [])
        self.assertIn("Nacharbeit in GEVER", [h[0] for h in self.abgleich.hinweise])
        # Entscheide stehen wieder im neuen Prüfbericht (Gedächtnis über mehrere Läufe)
        self.assertEqual(oa.lese_entscheide(self.ergebnis["bericht"]),
                         {"012": (oa.E_GEVER, ""), "451.2": (oa.E_EGOV, ""), "92": (oa.E_BELASSEN, "")})

    def test_nur_in_egov_per_entscheid_deaktivieren(self):
        self.lauf()
        pfad = self.entscheide_datei({"92": "GEVER führt"})
        self.lauf(entscheide=pfad)
        self.assertIs(self.zeile("92")["IsActive"], False)

    def test_ungueltiger_entscheid(self):
        self.lauf()
        pfad = self.entscheide_datei({"012": "vielleicht"})
        with self.assertRaises(oa.Abbruch) as fehler:
            oa.lese_entscheide(pfad)
        self.assertIn("ungültig", str(fehler.exception))

    def test_leeres_entscheidblatt(self):
        self.lauf()
        self.assertEqual(oa.lese_entscheide(self.ergebnis["bericht"]), {})


class TestGruppen(Basis):
    """Federführende Organisationseinheit über die Gruppen-Übersetzung GEVER -> E-Gov."""

    def gruppe(self, nummer):
        wert = self.wirksam(nummer, "LeadingGroup")
        return None if wert is None else wert.rpartition(":")[0]

    def test_gruppenexport_wird_gelesen(self):
        gever_pfad, egov_pfad = hilfe.schreibe_gruppen(self.ordner)
        gever, egov = oa.Gruppenexport(gever_pfad), oa.Gruppenexport(egov_pfad)
        self.assertFalse(gever.ist_egov)
        self.assertTrue(egov.ist_egov)
        self.assertEqual(len(gever.gruppen), 6)
        self.assertEqual(len(egov.gruppen), 7)
        self.assertEqual(egov.kurz(hilfe.E_NUM), "TP-NA-Numbering")
        self.assertEqual(egov.vorfahren(hilfe.E_NUM), ["BAKOM-TP-NA", "BAKOM-TP", "BAKOM-DIR"])
        self.assertTrue(gever.aktiv("BAKOM-ALT"))
        self.assertFalse(egov.aktiv("BAKOM-ALT"))
        # es werden nur Kennung, Bezeichnungen, übergeordnete Gruppe und Aktiv-Zustand behalten
        self.assertEqual(sorted(gever.gruppen["BAKOM-DIR"]), sorted(oa.Gruppenexport.PFLICHT))
        # ein OS-Export ist kein Gruppen-Export und umgekehrt
        os_gever, _os_egov = hilfe.schreibe_beispiel(self.ordner)
        with self.assertRaises(oa.Abbruch):
            oa.Gruppenexport(os_gever)
        with self.assertRaises(oa.Abbruch):
            oa.Export(gever_pfad)

    def test_uebersetzung_automatisch(self):
        gever_pfad, egov_pfad = hilfe.schreibe_gruppen(self.ordner)
        u = oa.Gruppenuebersetzung(oa.Gruppenexport(gever_pfad), oa.Gruppenexport(egov_pfad))
        self.assertEqual(u.ziel("BAKOM-TP"), "BAKOM-TP")
        self.assertEqual(u.eintraege["BAKOM-TP"]["art"], u.GLEICHE_ID)
        # andere TransportID, aber gleiche Kurzbezeichnung und Bezeichnung
        self.assertEqual(u.ziel(hilfe.G_SND), hilfe.E_SND)
        self.assertEqual(u.eintraege[hilfe.G_SND]["art"], u.GLEICHER_NAME)
        # keine Entsprechung: bleibt offen, Vorschlag ist die übergeordnete Gruppe
        self.assertIsNone(u.ziel(hilfe.G_DO))
        self.assertEqual(u.eintraege[hilfe.G_DO]["vorschlag"], "BAKOM-DIR")
        self.assertIsNone(u.ziel("gibt-es-nicht"))
        # E-Gov-eigene Untergruppe
        self.assertTrue(u.nur_in_egov(hilfe.E_NUM))
        self.assertFalse(u.nur_in_egov(hilfe.E_SND))      # ist Ziel einer GEVER-Gruppe
        self.assertTrue(u.ist_egov_verfeinerung(hilfe.E_NUM, "BAKOM-TP"))
        self.assertFalse(u.ist_egov_verfeinerung(hilfe.E_NUM, "BAKOM-DIR-XY"))
        self.assertFalse(u.ist_egov_verfeinerung("BAKOM-TP-NA", "BAKOM-TP"))   # gibt es auch in GEVER

    def test_gleiche_kurzbezeichnung_allein_genuegt_nicht(self):
        egov = hilfe.beispiel_gruppen_egov()
        for eintrag in egov:
            if eintrag["TransportID"] == hilfe.E_SND:
                eintrag["MultilingualName:de"] = "Ganz andere Einheit"
        gever_pfad, egov_pfad = hilfe.schreibe_gruppen(self.ordner, None, egov)
        u = oa.Gruppenuebersetzung(oa.Gruppenexport(gever_pfad), oa.Gruppenexport(egov_pfad))
        self.assertIsNone(u.ziel(hilfe.G_SND))

    def test_federfuehrung_wird_uebersetzt_uebernommen(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov, gruppen=True)
        a = self.abgleich
        self.assertEqual(a.regel_fuer("LeadingGroup"), oa.FEDERFUEHRUNG)
        self.assertEqual(self.gruppe("0"), "BAKOM-DIR")
        self.assertEqual(self.gruppe("02"), "BAKOM-DIR")                 # war in E-Gov leer
        self.assertEqual(self.gruppe("4"), "BAKOM-TP")                   # war DIR
        self.assertEqual(self.gruppe("45"), hilfe.E_SND)                 # GEVER-GUID -> E-Gov-GUID
        self.assertEqual(self.gruppe("452"), hilfe.E_SND)                # neue Position
        self.assertEqual(self.gruppe("451.1"), "BAKOM-TP")
        self.assertEqual(self.gruppe("451.0"), hilfe.E_NUM)              # E-Gov-eigene Untergruppe bleibt
        self.assertEqual(self.gruppe("011"), "BAKOM-DIR")                # Digital Office gibt es in E-Gov nicht
        self.assertEqual(self.gruppe("012"), "BAKOM-DIR")                # BAKOM-ALT ist in E-Gov inaktiv
        self.assertEqual(self.gruppe("91"), "BAKOM-DIR")                 # GEVER leer: nichts löschen
        self.assertEqual(self.gruppe("92"), "BAKOM-DIR")                 # nur in E-Gov: unverändert
        # der geschriebene Verweis trägt den Alias, den E-Gov verwendet
        self.assertEqual(self.zeile("4")["LeadingGroup"], "BAKOM-TP:TenantGroup")
        arten = [h[0] for h in a.hinweise]
        # Gruppe ohne Entsprechung bzw. inaktive Entsprechung: Prüfvermerk je betroffener Position (Human Review)
        ohne = [h for h in a.hinweise if h[0] == "Prüfvermerk: Gruppe ohne Entsprechung in E-Gov"]
        inaktiv = [h for h in a.hinweise if h[0] == "Prüfvermerk: Gruppe in E-Gov inaktiv"]
        self.assertEqual(([h[1] for h in ohne], [h[1] for h in inaktiv]), (["011"], ["012"]))
        self.assertIn("BAKOM-DIR-DO", ohne[0][4])
        self.assertIn("nachbilden", ohne[0][4])
        self.assertIn("BAKOM-ALT", inaktiv[0][4])
        for art in ("Prüfvermerk: Gruppe ohne Entsprechung in E-Gov", "Prüfvermerk: Gruppe in E-Gov inaktiv"):
            self.assertIn(art, oa.PRUEF_ARTEN)
        self.assertEqual(a.ohne_gruppe, {hilfe.G_DO: ["011"]})
        self.assertEqual(a.gruppe_inaktiv, {"BAKOM-ALT": ["012"]})
        self.assertIn("Federführung ändert an aktiver E-Gov-Position", arten)   # 451.1 wird aktiv und wechselt DIR -> TP
        # E-Gov-eigene Untergruppe: bleibt, aber mit Prüfvermerk für die Kontrolle durch einen Menschen
        vermerke = [h for h in a.hinweise if h[0] == "Prüfvermerk: E-Gov-eigene Untergruppe bleibt"]
        self.assertEqual([h[1] for h in vermerke], ["451.0"])
        self.assertIn("Prüfvermerk: E-Gov-eigene Untergruppe bleibt", oa.PRUEF_ARTEN)
        self.assertIn("BAKOM-TP", vermerke[0][4])
        self.assertIn("TP-NA-Numbering", vermerke[0][4])
        self.assertIn("bestätigen", vermerke[0][4])
        self.assertEqual(a.untergruppen, {hilfe.E_NUM: [("451.0", "BAKOM-TP")]})
        self.assertEqual(a.pos["451.0"].gesperrt["LeadingGroup"], oa.G_UNTERGRUPPE)
        self.assertNotIn("Federführung nicht übernommen", arten)
        self.assertEqual(a.ffoe["nicht übernommen: Gruppe ohne Entsprechung in E-Gov"], 1)
        self.assertEqual(a.ffoe["nicht übernommen: Gruppe in E-Gov inaktiv"], 1)
        self.assertEqual(a.ffoe["nicht übernommen: E-Gov-eigene Untergruppe bleibt (Prüfvermerk)"], 1)
        self.assertEqual(a.ffoe["übernommen: neue Position"], 1)         # 452 gibt es in E-Gov noch nicht
        self.assertEqual(a.ffoe["übernommen: in E-Gov bisher leer"], 1)  # 02 gibt es in E-Gov, das Feld war leer
        # jede GEVER-Position mit federführender OE steht in genau einer Kennzahl, und jede Kennzahl hat ihren Text
        mit_gruppe = [z for z in a.gever.positionen if not oa.leer(a.gever.wirksam(z["TransportID"], "LeadingGroup"))]
        self.assertEqual(sum(a.ffoe.values()), len(mit_gruppe))
        self.assertEqual(set(a.ffoe) - set(schluessel for schluessel, _text in oa.FFOE_ZEILEN), set())
        # zweiter Lauf auf dem Ergebnis ändert nichts mehr
        gruppen_gever, gruppen_egov = hilfe.schreibe_gruppen(self.ordner)
        zweiter = oa.Abgleich(oa.Export(self.gever_pfad), oa.Export(self.ergebnis["import"]),
                              gruppen_gever=oa.Gruppenexport(gruppen_gever), gruppen_egov=oa.Gruppenexport(gruppen_egov))
        self.assertEqual(zweiter.aenderungen, [])
        self.assertEqual(zweiter.neue, [])

    def test_ohne_gruppen_exporte_bleibt_die_federfuehrung(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov)
        self.assertEqual(self.abgleich.regel_fuer("LeadingGroup"), oa.BELASSEN)
        self.assertEqual(self.gruppe("4"), "BAKOM-DIR")
        self.assertIsNone(self.gruppe("02"))
        self.assertIn("Federführung nicht übernommen", [h[0] for h in self.abgleich.hinweise])

    def test_federfuehrung_ausnehmen(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov, gruppen=True, belassen=["LeadingGroup"])
        self.assertEqual(self.gruppe("4"), "BAKOM-DIR")
        self.assertIsNone(self.gruppe("02"))

    def test_zuordnung_von_hand(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov, gruppen=True)
        if openpyxl is None:
            self.skipTest("openpyxl nicht installiert (wird nur für diesen Test benötigt)")
        mappe = openpyxl.load_workbook(self.ergebnis["bericht"])
        blatt = mappe["Gruppen"]
        kopf = [zelle.value for zelle in blatt[1]]
        sp_tid, sp_hand = kopf.index("TransportID GEVER") + 1, kopf.index("E-Gov-Gruppe von Hand") + 1
        # unzugeordnete, im OS verwendete Gruppen stehen zuoberst
        self.assertEqual(blatt.cell(2, 1).value, "BAKOM-DIR-DO")
        for nr in range(2, blatt.max_row + 1):
            if blatt.cell(nr, sp_tid).value == hilfe.G_DO:
                blatt.cell(nr, sp_hand).value = "bakom-gds"       # Kurzbezeichnung, Gross-/Kleinschreibung egal
        pfad = self.ordner / "Pruefbericht_mit_Gruppen.xlsx"
        mappe.save(pfad)
        self.assertEqual(oa.lese_gruppenzuordnung(pfad), {hilfe.G_DO: "bakom-gds"})
        self.lauf(gever, egov, entscheide=pfad, gruppen=True)
        self.assertEqual(self.gruppe("011"), "BAKOM-GDS")
        u = self.abgleich.uebersetzung
        self.assertEqual(u.eintraege[hilfe.G_DO]["art"], u.VON_HAND)
        self.assertNotIn("Prüfvermerk: Gruppe ohne Entsprechung in E-Gov", [h[0] for h in self.abgleich.hinweise])
        # die Eingabe steht im neuen Prüfbericht wieder (Gedächtnis über mehrere Läufe)
        self.assertEqual(oa.lese_gruppenzuordnung(self.ergebnis["bericht"]), {hilfe.G_DO: "bakom-gds"})

    def test_von_hand_nachgebildete_gruppe_wird_erkannt(self):
        """Vorgabe 7: Wird eine fehlende Gruppe in E-Gov von Hand nachgebildet, hat sie dort eine eigene TransportID.
        Das Werkzeug erkennt sie an gleicher Kurzbezeichnung und Bezeichnung; der Prüfvermerk entfällt."""
        gever, egov = hilfe.beispiel_mit_gruppen()
        neu_in_egov = "88888888-0000-0000-0000-00000000cccc"
        gruppen_egov = hilfe.beispiel_gruppen_egov() + [hilfe.gruppe(neu_in_egov, "BAKOM-DIR-DO", "Digital Office", "BAKOM-DIR")]
        self.lauf(gever, egov, gruppen=(None, gruppen_egov))
        u = self.abgleich.uebersetzung
        self.assertEqual(u.ziel(hilfe.G_DO), neu_in_egov)
        self.assertEqual(u.eintraege[hilfe.G_DO]["art"], u.GLEICHER_NAME)
        self.assertEqual(self.gruppe("011"), neu_in_egov)
        self.assertEqual([h for h in self.abgleich.hinweise if h[0] == "Prüfvermerk: Gruppe ohne Entsprechung in E-Gov"], [])
        self.assertEqual(self.abgleich.ohne_gruppe, {})
        # nachgebildet, aber inaktiv: nicht übernehmen, Prüfvermerk «in E-Gov inaktiv»
        gruppen_egov[-1]["IsActive"] = False
        self.lauf(gever, egov, gruppen=(None, gruppen_egov))
        self.assertEqual(self.gruppe("011"), "BAKOM-DIR")
        self.assertEqual(sorted(h[1] for h in self.abgleich.hinweise if h[0] == "Prüfvermerk: Gruppe in E-Gov inaktiv"),
                         ["011", "012"])

    def test_fehlerhafte_zuordnung_von_hand(self):
        gever_pfad, egov_pfad = hilfe.schreibe_gruppen(self.ordner)
        with self.assertRaises(oa.Abbruch) as fehler:
            oa.Gruppenuebersetzung(oa.Gruppenexport(gever_pfad), oa.Gruppenexport(egov_pfad), {hilfe.G_DO: "Tippfehler"})
        self.assertIn("Tippfehler", str(fehler.exception))

    def test_unvollstaendige_oder_vertauschte_gruppen_exporte(self):
        gever, egov = hilfe.schreibe_beispiel(self.ordner)
        gruppen_gever, gruppen_egov = hilfe.schreibe_gruppen(self.ordner)
        with self.assertRaises(oa.Abbruch):
            oa.lauf(gever, egov, self.ordner / "aus", melde=STILL, gruppen_gever_pfad=gruppen_gever)
        with self.assertRaises(oa.Abbruch) as fehler:
            oa.lauf(gever, egov, self.ordner / "aus", melde=STILL, gruppen_gever_pfad=gruppen_egov,
                    gruppen_egov_pfad=gruppen_gever)
        self.assertIn("vertauscht", str(fehler.exception))

    def test_keine_benutzerkennungen_in_den_ausgaben(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov, gruppen=True)
        for pfad in (self.ergebnis["bericht"], self.ergebnis["import"]):
            with zipfile.ZipFile(pfad) as paket:
                for name in paket.namelist():
                    self.assertNotIn(hilfe.TESTBENUTZER.encode("utf-8"), paket.read(name), "%s in %s" % (name, pfad.name))

    @unittest.skipIf(openpyxl is None, "openpyxl nicht installiert")
    def test_blatt_gruppen_im_pruefbericht(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov, gruppen=True)
        mappe = openpyxl.load_workbook(self.ergebnis["bericht"])
        self.assertEqual(mappe.sheetnames[:3], ["Übersicht", "Entscheide", "Gruppen"])
        uebersicht = dict((zeile[0].value, zeile[1].value) for zeile in mappe["Übersicht"].iter_rows() if zeile[0].value)
        self.assertEqual(uebersicht["Federführende OE – neue Position (gibt es in E-Gov noch nicht): mit der Gruppe aus "
                                    "GEVER angelegt"], 1)
        self.assertEqual(uebersicht["Federführende OE – Summe der Zeilen oben (= GEVER-Positionen mit federführender OE)"],
                         sum(self.abgleich.ffoe.values()))
        blatt = mappe["Gruppen"]
        zeilen = [[zelle.value for zelle in zeile] for zeile in blatt.iter_rows(min_row=2)]
        zuordnung = dict((z[2], z[5]) for z in zeilen if z[2])
        self.assertEqual(zuordnung[hilfe.G_SND], "gleiche Kurzbezeichnung und Bezeichnung")
        self.assertEqual(zuordnung[hilfe.G_DO], "keine Entsprechung")
        self.assertEqual(zuordnung["BAKOM-TP"], "gleiche TransportID")
        # nur in E-Gov vorhandene Gruppen sind als Auswahlhilfe aufgeführt
        self.assertIn("BAKOM-GDS", [z[6] for z in zeilen if z[5] == "nur in E-Gov"])
        # die E-Gov-eigene Untergruppe, die erhalten bleibt, trägt einen Prüfvermerk mit den betroffenen Positionen
        vermerk = [z for z in zeilen if z[5] == "nur in E-Gov – Prüfvermerk"]
        self.assertEqual([z[6] for z in vermerk], ["TP-NA-Numbering"])
        self.assertIn("451.0", vermerk[0][12])
        self.assertIn("BAKOM-TP", vermerk[0][12])
        # im Blatt «Hinweise» stehen die Prüfvermerke zuoberst und sind als «Bitte prüfen» gekennzeichnet
        hinweise = [[zelle.value for zelle in zeile] for zeile in mappe["Hinweise"].iter_rows()]
        self.assertEqual(hinweise[0][:3], ["Prüfung", "Art", "Position"])
        pruefen = [z for z in hinweise[1:] if z[0] == "Bitte prüfen"]
        self.assertEqual(hinweise[1:1 + len(pruefen)], pruefen)
        self.assertIn(("Prüfvermerk: E-Gov-eigene Untergruppe bleibt", "451.0"), [(z[1], z[2]) for z in pruefen])
        self.assertTrue(all(z[0] == "zur Kenntnis" for z in hinweise[1 + len(pruefen):]))


class TestTechnik(Basis):
    """Grundsatz «alles, wo möglich, aus GEVER»: auch die technischen Einstellungen kommen aus GEVER."""

    def hinweise(self, art):
        return [h for h in self.abgleich.hinweise if h[0] == art]

    def test_regeln(self):
        self.lauf()
        a = self.abgleich
        for eig in ("DelimiterPrefixForFile", "ReferenceNumberCreationModeFile", "MaxSubFileNestingLevelForFile",
                    "ValidTo", "IsHidden"):
            self.assertEqual(a.regel_fuer(eig), oa.TECHNIK, eig)
            self.assertIn(eig, a.eig_uebernehmen)
        for eig in ("TransportID", "ParentSubjectArea", "TopLevelSubjectArea"):
            self.assertEqual(a.regel_fuer(eig), oa.SCHLUESSEL, eig)
        # Vorgaben BAKOM vom 22.12.2026
        for eig in ("ShortName", "LeadingShortNameSeparator"):
            self.assertEqual(a.regel_fuer(eig), oa.NUMMER, eig)                    # Vorgabe 5
        self.assertEqual(a.regel_fuer("ValidFrom"), oa.NUR_NEU)                    # Vorgabe 3
        self.assertEqual(a.regel_fuer("CopyRecipientsAttachmentTemplate"), oa.IGNORIEREN)   # Vorgabe 6
        self.assertEqual(oa.AUCH_LEER, {"ValidTo"})                                # Vorgabe 2
        for eig in ("ValidFrom", "CopyRecipientsAttachmentTemplate", "ShortName"):
            self.assertNotIn(eig, a.eig_uebernehmen)
        # jede Spalte des echten E-Gov-Exports hat eine ausdrückliche Regel
        self.assertEqual(len(oa.SPALTENREGELN), 39)
        self.assertEqual(self.hinweise("Spalte ohne Regel"), [])

    def test_verschachtelungstiefe_kommt_aus_gever(self):
        """In GEVER sitzt der Wert am Ordnungssystem. In E-Gov wird er an den obersten Positionen gesetzt
        (die Blätter «Hierarchie» und «Standard» bleiben unverändert), alles darunter erbt."""
        self.lauf(beispiel={"gever_hierarchie": {"MaxSubFileNestingLevelForFile": 5}})
        for nummer in ("0", "4", "9"):
            self.assertEqual(self.zeile(nummer)["MaxSubFileNestingLevelForFile"], 5, nummer)
        for nummer in ("01", "011", "45", "451.0", "452"):
            self.assertEqual(self.zeile(nummer)["MaxSubFileNestingLevelForFile"], "*", nummer)
            self.assertEqual(self.wirksam(nummer, "MaxSubFileNestingLevelForFile"), 5, nummer)
        # «92» gibt es nur in E-Gov: Die Zeile bleibt unangetastet, die Position erbt die 5 mit
        self.assertEqual(self.zeile("92")["MaxSubFileNestingLevelForFile"], "*")
        self.assertEqual(self.wirksam("92", "MaxSubFileNestingLevelForFile"), 5)
        self.assertEqual(self.abgleich.pos["92"].erbt_neu["MaxSubFileNestingLevelForFile"], (None, 5))
        hinweis = self.hinweise("Einstellung aus GEVER ändert E-Gov")
        self.assertEqual(len(hinweis), 1)
        self.assertIn("--belassen MaxSubFileNestingLevelForFile", hinweis[0][4])
        self.assertIn("«(leer)» → «5»", hinweis[0][4])
        self.assertIn("tiefer verschachtelte Dossiers", hinweis[0][4])
        # zweiter Lauf auf dem Ergebnis ändert nichts mehr
        zweiter = oa.Abgleich(oa.Export(self.gever_pfad), oa.Export(self.ergebnis["import"]))
        self.assertEqual(zweiter.aenderungen, [])

    @unittest.skipIf(openpyxl is None, "openpyxl nicht installiert")
    def test_zahl_in_bisher_leerer_spalte_wird_als_zahl_geschrieben(self):
        self.lauf(beispiel={"gever_hierarchie": {"MaxSubFileNestingLevelForFile": 5}})
        blatt = openpyxl.load_workbook(self.ergebnis["import"])["Ordnungsposition"]
        kopf = [str(z.value).split("\n")[-1].rsplit(".", 1)[-1] for z in blatt[1]]
        zelle = blatt.cell(self.zeile("0")["_zeile"], kopf.index("MaxSubFileNestingLevelForFile") + 1)
        self.assertEqual((zelle.value, zelle.data_type), (5, "n"))

    def test_gueltig_von_nur_bei_neuen_positionen(self):
        """Vorgabe 3: Bestehende Positionen behalten ihr «Gültig von»; neue erhalten das Datum aus GEVER."""
        gever = hilfe.beispiel_gever()
        hilfe.aendere(gever, "ActaNova-91-BAKOM", ValidFrom=dt.datetime(2025, 1, 1))
        hilfe.aendere(gever, "ActaNova-451.0-BAKOM", ValidFrom=dt.datetime(2010, 1, 1))
        egov = hilfe.beispiel_egov()
        hilfe.aendere(egov, "011", ValidFrom=None)
        self.lauf(gever, egov)
        self.assertEqual(self.zeile("91")["ValidFrom"], hilfe.DATUM)        # später in GEVER: bleibt
        self.assertEqual(self.zeile("451.0")["ValidFrom"], hilfe.DATUM)     # früher in GEVER: bleibt ebenfalls
        self.assertIsNone(self.zeile("011")["ValidFrom"])                   # in E-Gov leer: bleibt leer
        self.assertEqual([x for x in self.abgleich.aenderungen if x["eig"] == "ValidFrom"], [])
        self.assertEqual(self.zeile("452")["ValidFrom"], dt.datetime(2026, 3, 1))     # neue Position: aus GEVER
        vergleich = dict((x["spalte"].eigenschaft, x) for x in self.abgleich.vergleich)
        self.assertEqual(dict(vergleich["ValidFrom"]["gruende"]), {oa.G_NUR_NEU: 3})

    def test_gueltig_bis_wie_in_gever_auch_wenn_leer(self):
        """Vorgabe 2: «Gültig bis» folgt GEVER, auch wenn es dort leer ist. Verkürzt wird die Gültigkeit einer in
        E-Gov aktiven Position nie (Schutzregel)."""
        ende = dt.datetime(2026, 6, 30)
        gever = hilfe.beispiel_gever()
        hilfe.aendere(gever, "ActaNova-91-BAKOM", ValidTo=ende)        # in E-Gov inaktiv
        hilfe.aendere(gever, "ActaNova-451.0-BAKOM", ValidTo=ende)     # in E-Gov aktiv
        egov = hilfe.beispiel_egov()
        hilfe.aendere(egov, "451.2", ValidTo=dt.datetime(2025, 11, 3))  # in GEVER leer
        hilfe.aendere(egov, "02", ValidTo=dt.datetime(2023, 2, 25))     # in GEVER leer
        self.lauf(gever, egov)
        # in GEVER leer: das Enddatum in E-Gov wird gelöscht
        self.assertIsNone(self.zeile("451.2")["ValidTo"])
        self.assertIsNone(self.zeile("02")["ValidTo"])
        regeln = dict(((x["pos"].nr, x["eig"]), x["regel"]) for x in self.abgleich.aenderungen)
        self.assertIn("Wie in GEVER leer", regeln[("451.2", "ValidTo")])
        # inaktive Position: Enddatum aus GEVER wird übernommen
        self.assertEqual(self.zeile("91")["ValidTo"], ende)
        # in E-Gov aktive Position: ein neues Enddatum würde die Gültigkeit verkürzen – gemeldet, nicht geschrieben
        self.assertIsNone(self.zeile("451.0")["ValidTo"])
        self.assertEqual(self.abgleich.pos["451.0"].gesperrt, {"ValidTo": oa.G_SCHUTZ})
        self.assertEqual([(h[1], h[3]) for h in self.hinweise("Schutzregel: Einschränkung nicht übernommen")],
                         [("451.0", "Gültig bis")])
        # für die übrigen Spalten gilt weiterhin: ein leerer GEVER-Wert löscht nichts
        self.assertEqual(self.zeile("011")["ArchivalValueReasonOptional"], "Rechtliche Relevanz")
        # zweiter Lauf auf dem Ergebnis ändert nichts mehr
        zweiter = oa.Abgleich(oa.Export(self.gever_pfad), oa.Export(self.ergebnis["import"]))
        self.assertEqual(zweiter.aenderungen, [])

    def test_verstecken_nie_an_aktiver_e_gov_position(self):
        gever = hilfe.beispiel_gever()
        hilfe.aendere(gever, "ActaNova-91-BAKOM", IsHidden=True)       # in E-Gov inaktiv
        hilfe.aendere(gever, "ActaNova-451.0-BAKOM", IsHidden=True)    # von E-Gov geführt, dort aktiv
        self.lauf(gever)
        self.assertIs(self.zeile("91")["IsHidden"], True)
        self.assertIs(self.zeile("451.0")["IsHidden"], False)
        self.assertEqual([h[1] for h in self.hinweise("Schutzregel: Einschränkung nicht übernommen")], ["451.0"])

    def test_neue_aktive_position_wird_nicht_versteckt(self):
        """Eine neue Position, die E-Gov führt und die GEVER bei sich versteckt, wird in E-Gov sichtbar angelegt."""
        gever = hilfe.beispiel_gever()
        gever.append(hilfe.g("ActaNova-451.3-BAKOM", "ActaNova-451-BAKOM", "3", "Kurznummern", auswahl=False, trenner=".",
                             Remark=hilfe.HINWEIS_EGOV, IsHidden=True))
        self.lauf(gever)
        neu = self.zeile("451.3")
        self.assertIs(neu["IsActive"], True)
        self.assertIs(neu["IsHidden"], False)
        self.assertEqual([h[1] for h in self.hinweise("Schutzregel: Einschränkung nicht übernommen")], ["451.3"])

    def test_vorlage_wird_nicht_transportiert(self):
        """Vorgabe 6: Die Vorlagen aus GEVER werden ignoriert – weder übernommen noch gemeldet."""
        self.lauf(beispiel={"gever_standard": {"CopyRecipientsAttachmentTemplate": hilfe.VORLAGE}},
                  erlaubte_referenzen=[hilfe.VORLAGE])
        for zeile in self.aus.positionen:
            self.assertEqual(zeile["CopyRecipientsAttachmentTemplate"], "*")
        self.assertIsNone(self.wirksam("0", "CopyRecipientsAttachmentTemplate"))
        self.assertEqual([h for h in self.abgleich.hinweise if "Kopieempfänger" in h[3]], [])
        vergleich = dict((x["spalte"].eigenschaft, x) for x in self.abgleich.vergleich)
        self.assertEqual(dict(vergleich["CopyRecipientsAttachmentTemplate"]["gruende"]), {oa.G_IGNORIERT: 15})
        with self.assertRaises(oa.Abbruch):      # nichts, was sich «belassen» liesse: Die Spalte wird nie übernommen
            self.lauf(belassen=["CopyRecipientsAttachmentTemplate"])

    def test_aktenzeichenbildung(self):
        gever = hilfe.beispiel_gever()
        hilfe.aendere(gever, "ActaNova-91-BAKOM", DelimiterPrefixForFile=None)      # GEVER leer, E-Gov «-»
        hilfe.aendere(gever, "ActaNova-011-BAKOM", DelimiterPrefixForFile=".")      # GEVER anders als E-Gov
        hilfe.aendere(gever, "11111111-2222-3333-4444-555555555555", DelimiterPrefixForFile=None)   # neue Position 452
        self.lauf(gever)
        # leerer GEVER-Wert löscht nichts; die Abweichung wird gemeldet
        self.assertEqual(self.zeile("91")["DelimiterPrefixForFile"], "-")
        vergleich = dict((x["spalte"].eigenschaft, x) for x in self.abgleich.vergleich)
        self.assertEqual(vergleich["DelimiterPrefixForFile"]["abweichend"], 1)
        self.assertEqual(vergleich["DelimiterPrefixForFile"]["beispiele"][("(leer)", "-")], ["91"])
        self.assertEqual(dict(vergleich["DelimiterPrefixForFile"]["gruende"]), {oa.G_LEER: 1})
        self.assertEqual(len(self.hinweise("Aktenzeichenbildung weicht ab")), 1)
        # abweichender GEVER-Wert wird übernommen und ausdrücklich gemeldet
        self.assertEqual(self.zeile("011")["DelimiterPrefixForFile"], ".")
        aendert = self.hinweise("Aktenzeichenbildung ändert sich in E-Gov")
        self.assertEqual(len(aendert), 1)
        self.assertIn("«-» → «.»", aendert[0][4])
        # neue Position: wie in GEVER leer – mit Hinweis, weil das Aktenzeichen anders gebildet würde
        self.assertIsNone(self.zeile("452")["DelimiterPrefixForFile"])
        neu = self.hinweise("Aktenzeichenbildung: neue Position mit abweichendem Wert")
        self.assertEqual(len(neu), 1)
        self.assertIn("452", neu[0][4])
        self.assertEqual(vergleich["ReferenceNumberCreationModeFile"]["abweichend"], 0)

    def test_kein_hinweis_wenn_alles_gleich(self):
        self.lauf()
        arten = set(h[0] for h in self.abgleich.hinweise)
        for art in ("Aktenzeichenbildung weicht ab", "Aktenzeichenbildung ändert sich in E-Gov",
                    "Einstellung aus GEVER ändert E-Gov", "Schutzregel: Einschränkung nicht übernommen"):
            self.assertNotIn(art, arten)

    def test_technische_spalte_ausnehmen(self):
        gever = hilfe.aendere(hilfe.beispiel_gever(), "ActaNova-91-BAKOM", ValidTo=dt.datetime(2026, 6, 30),
                              DelimiterPrefixForFile=".")
        self.lauf(gever, belassen=["ValidTo", "DelimiterPrefixForFile", "MaxSubFileNestingLevelForFile"],
                  beispiel={"gever_hierarchie": {"MaxSubFileNestingLevelForFile": 5}})
        a = self.abgleich
        self.assertEqual(a.regel_fuer("ValidTo"), oa.BELASSEN)
        self.assertIsNone(self.zeile("91")["ValidTo"])
        self.assertEqual(self.zeile("91")["DelimiterPrefixForFile"], "-")
        self.assertEqual(self.zeile("0")["MaxSubFileNestingLevelForFile"], "*")
        self.assertIsNone(self.wirksam("0", "MaxSubFileNestingLevelForFile"))
        # die Abweichung bleibt sichtbar: Vergleich und Hinweis zur Aktenzeichenbildung
        vergleich = dict((x["spalte"].eigenschaft, x) for x in a.vergleich)
        self.assertEqual(dict(vergleich["ValidTo"]["gruende"]), {oa.G_REGEL: 1})
        self.assertEqual(len(self.hinweise("Aktenzeichenbildung weicht ab")), 1)

    def test_vergleich_mit_gever_ist_vollstaendig_begruendet(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        self.lauf(gever, egov, gruppen=True)
        vergleich = dict((x["spalte"].eigenschaft, x) for x in self.abgleich.vergleich)
        for eig in ("TransportID", "TopLevelSubjectArea", "ParentSubjectArea", "IsActive", "CanBeSelected", "Remark"):
            self.assertNotIn(eig, vergleich)       # Identität bzw. berechnete Spalten gehören nicht in den Vergleich
        for eig in ("Name:de", "DefaultDeletionModeCH", "ValidFrom", "LeadingGroup", "ShortName"):
            self.assertIn(eig, vergleich)
        for eig, eintrag in vergleich.items():
            self.assertEqual(eintrag["gleich"] + eintrag["abweichend"], len(self.abgleich.gever.positionen), eig)
            self.assertNotIn("ungeklärt", eintrag["gruende"], eig)
            self.assertEqual(sum(eintrag["gruende"].values()), eintrag["abweichend"], eig)
        self.assertEqual(dict(vergleich["LeadingGroup"]["gruende"]),
                         {oa.G_OHNE_GRUPPE: 1, oa.G_GRUPPE_INAKTIV: 1, oa.G_UNTERGRUPPE: 1, oa.G_LEER: 2})   # 9, 91: GEVER leer
        # gleiche Bezeichnung, andere TransportID: gilt als übereinstimmend (45 und 452)
        self.assertNotIn(("BAKOM-TP-SND", "BAKOM-TP-SND"), vergleich["LeadingGroup"]["paare"])

    def test_spalte_ohne_regel_wird_gemeldet_und_bleibt(self):
        neu = ("Ganz neue Einstellung", hilfe.SA + "BrandNewSetting")
        hilfe.SPALTEN_GEVER.append(neu)
        hilfe.SPALTEN_EGOV.append(neu)
        try:
            gever = hilfe.aendere(hilfe.beispiel_gever(), "ActaNova-91-BAKOM", BrandNewSetting="aus GEVER")
            egov = hilfe.aendere(hilfe.beispiel_egov(), "91", BrandNewSetting="aus E-Gov")
            self.lauf(gever, egov)
        finally:
            hilfe.SPALTEN_GEVER.remove(neu)
            hilfe.SPALTEN_EGOV.remove(neu)
        self.assertEqual(self.zeile("91")["BrandNewSetting"], "aus E-Gov")
        self.assertEqual([h[3] for h in self.hinweise("Spalte ohne Regel")], ["Ganz neue Einstellung"])


class TestDateien(Basis):
    def test_unveraendertes_bleibt_bytegenau(self):
        self.lauf()
        with zipfile.ZipFile(self.egov_pfad) as alt, zipfile.ZipFile(self.ergebnis["import"]) as neu:
            self.assertEqual(alt.namelist(), neu.namelist())
            geaendert = [n for n in alt.namelist() if alt.read(n) != neu.read(n)]
            self.assertEqual(sorted(geaendert), ["xl/sharedStrings.xml", "xl/workbook.xml", "xl/worksheets/sheet2.xml"])
            blatt_alt = alt.read("xl/worksheets/sheet2.xml").decode("utf-8")
            blatt_neu = neu.read("xl/worksheets/sheet2.xml").decode("utf-8")
            sst_alt = alt.read("xl/sharedStrings.xml").decode("utf-8")
            sst_neu = neu.read("xl/sharedStrings.xml").decode("utf-8")
            mappe_neu = neu.read("xl/workbook.xml").decode("utf-8")
        # Kopfzeile und die unveränderte Datenzeile der Position «02» sind zeichengenau gleich
        import re
        zeilen_alt = dict((m.group(1), m.group(0)) for m in re.finditer(r'<x:row r="(\d+)".*?</x:row>', blatt_alt, re.S))
        zeilen_neu = dict((m.group(1), m.group(0)) for m in re.finditer(r'<x:row r="(\d+)".*?</x:row>', blatt_neu, re.S))
        self.assertEqual(zeilen_alt["1"], zeilen_neu["1"])
        unveraendert = [nr for nr in zeilen_alt if zeilen_alt[nr] == zeilen_neu[nr]]
        self.assertIn(str(oa.Export(self.egov_pfad).zeile_von_tid["02"]["_zeile"]), unveraendert)
        self.assertEqual(len(zeilen_neu), len(zeilen_alt) + 1)
        # Bereichsangaben wurden auf die neue letzte Zeile erweitert
        letzte = len(zeilen_neu)
        spalte = oa.spalten_buchstabe(len(hilfe.SPALTEN_EGOV) - 1)
        self.assertIn('<x:dimension ref="A1:%s%d" />' % (spalte, letzte), blatt_neu)
        self.assertIn('<x:autoFilter ref="A1:%s%d" />' % (spalte, letzte), blatt_neu)
        self.assertIn("'Ordnungsposition'!$A$1:$%s$%d<" % (spalte, letzte), mappe_neu)
        # Zeichenkettentabelle: bisherige Einträge unverändert, neue nur angehängt
        self.assertTrue(sst_neu.startswith(sst_alt[:sst_alt.index(">", sst_alt.index("<x:sst")) - 40][:50]))
        self.assertTrue(sst_neu.endswith("</x:sst>"))
        self.assertIn(sst_alt[sst_alt.index("<x:si>"):sst_alt.rindex("</x:sst>")], sst_neu)

    @unittest.skipIf(openpyxl is None, "openpyxl nicht installiert")
    def test_gegenkontrolle_mit_openpyxl(self):
        """Ein unabhängiger Leser sieht in der Importdatei dieselben Werte und Datentypen."""
        self.lauf()
        blatt = openpyxl.load_workbook(self.ergebnis["import"])["Ordnungsposition"]
        kopf = [str(z.value).split("\n")[-1].rsplit(".", 1)[-1] for z in blatt[1]]
        zeilen = {}
        for zeile in blatt.iter_rows(min_row=2, values_only=True):
            zeilen[zeile[0]] = dict(zip(kopf, zeile))
        self.assertEqual(len(zeilen), len(self.aus.positionen))
        for eigene in self.aus.positionen:
            fremde = zeilen[eigene["TransportID"]]
            for eig, wert in fremde.items():
                self.assertEqual(eigene[eig], wert, "%s/%s" % (eigene["TransportID"], eig))
        # Zellformate: Datum als Datum, '*' unterstrichen wie im Export
        neu = self.zeile("452")["_zeile"]
        self.assertTrue(blatt.cell(neu, kopf.index("ValidFrom") + 1).is_date)
        self.assertEqual(blatt.cell(neu, kopf.index("IsActive") + 1).data_type, "b")

    @unittest.skipIf(openpyxl is None, "openpyxl nicht installiert")
    def test_pruefbericht_ist_lesbar(self):
        self.lauf()
        mappe = openpyxl.load_workbook(self.ergebnis["bericht"])
        self.assertEqual(mappe.sheetnames, ["Übersicht", "Entscheide", "Statusänderungen", "Positionen", "Änderungsmuster",
                                            "Zelländerungen", "Neue Positionen", "Nur in E-Gov", "Hinweise",
                                            "Vergleich mit GEVER", "Spaltenregeln"])
        entscheide = mappe["Entscheide"]
        self.assertEqual([z.value for z in entscheide[1]][:3], ["Position", "Titel", "Konflikt"])
        self.assertEqual(sorted(entscheide.cell(nr, 1).value for nr in range(2, entscheide.max_row + 1)), ["012", "451.2", "92"])
        self.assertEqual(len(entscheide.data_validations.dataValidation), 1)
        positionen = mappe["Positionen"]
        self.assertEqual(positionen.max_row, len(self.abgleich.pos) + 1)
        # Positionsnummern sind Text (sonst würde Excel z. B. «451.10» zu 451.1 machen)
        self.assertTrue(all(isinstance(positionen.cell(nr, 1).value, str) for nr in range(2, positionen.max_row + 1)))

    def test_fehlgeschlagener_selbsttest_verhindert_importdatei(self):
        gever, egov = hilfe.schreibe_beispiel(self.ordner)
        original = oa.selbsttests
        oa.selbsttests = lambda *a, **k: [("künstlicher Fehler", False, "Test")]
        try:
            ergebnis = oa.lauf(gever, egov, self.ordner / "aus", melde=STILL)
        finally:
            oa.selbsttests = original
        self.assertFalse(ergebnis["ok"])
        self.assertIsNone(ergebnis["import"])
        self.assertEqual(list((self.ordner / "aus").glob("AN_EGOV_IMPORT_*.xlsx")), [])
        self.assertTrue(ergebnis["bericht"].exists())

    def test_eingangsordner_wird_erkannt(self):
        gever, egov = hilfe.schreibe_beispiel(self.ordner)
        self.assertEqual(oa.finde_eingaben(self.ordner),
                         {"gever": gever, "egov": egov, "bericht": None, "gruppen_gever": None, "gruppen_egov": None})
        # Gruppen-Exporte werden erkannt und dem richtigen System zugeordnet
        gruppen_gever, gruppen_egov = hilfe.schreibe_gruppen(self.ordner)
        gefunden = oa.finde_eingaben(self.ordner)
        self.assertEqual((gefunden["gever"], gefunden["egov"]), (gever, egov))
        self.assertEqual((gefunden["gruppen_gever"], gefunden["gruppen_egov"]), (gruppen_gever, gruppen_egov))
        # nur ein Gruppen-Export: unvollständig
        gruppen_egov.unlink()
        with self.assertRaises(oa.Abbruch) as fehler:
            oa.finde_eingaben(self.ordner)
        self.assertIn("nur ein Gruppen-Export", str(fehler.exception))
        gruppen_gever.unlink()
        # zwei E-Gov-Exporte: mehrdeutig
        (self.ordner / "kopie.xlsx").write_bytes(egov.read_bytes())
        with self.assertRaises(oa.Abbruch):
            oa.finde_eingaben(self.ordner)


if __name__ == "__main__":
    unittest.main(verbosity=2)
