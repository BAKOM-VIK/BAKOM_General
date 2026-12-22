# -*- coding: utf-8 -*-
"""Automatische Tests für unstimmigkeiten.py (künstliche Mini-Exporte, keine echten Daten).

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
import unstimmigkeiten as un  # noqa: E402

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

    def lauf(self, gever_zeilen=None, egov_zeilen=None, gruppen=True, beispiel=None):
        if gever_zeilen is None and egov_zeilen is None:
            gever_zeilen, egov_zeilen = hilfe.beispiel_mit_gruppen()
        gever, egov = hilfe.schreibe_beispiel(self.ordner, gever_zeilen, egov_zeilen, **(beispiel or {}))
        paar = hilfe.schreibe_gruppen(self.ordner) if gruppen else (None, None)
        self.ergebnis = un.lauf(gever, egov, self.ordner / "aus", paar[0], paar[1], melde=STILL,
                                zeitpunkt=dt.datetime(2026, 12, 22, 9, 0, 0))
        self.b = self.ergebnis["bestand"]
        return self.ergebnis

    def unstimmig(self, nummer):
        return list(self.b.kat(nummer).unstimmig)

    def liste(self):
        """Blatt «Unstimmigkeiten» als Liste von Zeilen (ohne Kopf), gelesen mit einem unabhängigen Leser."""
        if openpyxl is None:
            self.skipTest("openpyxl nicht installiert (wird nur für diesen Test benötigt)")
        mappe = openpyxl.load_workbook(self.ergebnis["datei"])
        return [[zelle.value for zelle in zeile] for zeile in mappe["Unstimmigkeiten"].iter_rows(min_row=2)]


class TestKategorien(Basis):
    def test_bestand_struktur_und_fuehrung(self):
        self.lauf()
        self.assertEqual(self.unstimmig("A1"), ["452"])           # nur in GEVER
        self.assertEqual(self.unstimmig("A2"), ["92"])            # nur in E-Gov
        self.assertEqual(self.unstimmig("A4"), ["451.1"])         # E-Gov: Kurzbezeichnung «.1» ohne Trennzeichen
        self.assertEqual(self.unstimmig("A6"), [])
        self.assertEqual(self.unstimmig("B1"), ["012", "451.2", "92"])
        self.assertEqual([self.b.kat("B1").unstimmig[nr]["muster"] for nr in self.unstimmig("B1")], ["K1", "K2", "K4"])
        self.assertEqual(self.unstimmig("B2"), ["451.1"])         # laut GEVER führt E-Gov, in E-Gov noch inaktiv
        self.assertEqual(self.unstimmig("B3"), ["451.9"])         # «migriert», aber nicht gekennzeichnet
        self.assertEqual(self.unstimmig("B6"), ["451.1"])         # E-Gov-Vermerk «in GEVER geführt»
        # Grundgesamtheiten
        self.assertEqual(len(self.b.kat("A1").alle), 15)
        self.assertEqual(len(self.b.kat("A2").alle), 15)
        self.assertEqual(len(self.b.kat("A6").alle), 14)

    def test_wirksame_werte(self):
        self.lauf()
        b = self.b
        self.assertEqual(list(b.kat_von("C", "Name:de").unstimmig), ["011"])
        archiv = b.kat_von("C", "DefaultDeletionModeCH")
        self.assertIn("0", archiv.unstimmig)                       # GEVER archivwürdig, E-Gov «noch nicht bewertet»
        self.assertNotIn("02", archiv.unstimmig)
        self.assertEqual(archiv.unstimmig["0"]["g_wirksam"], "Archivwuerdig")
        # GEVER leer, E-Gov hat einen Wert: wird als solches gekennzeichnet
        begruendung = b.kat_von("C", "ArchivalValueReasonOptional")
        self.assertTrue(begruendung.unstimmig["011"]["bemerkung"].startswith("GEVER leer"))
        # Verweis, den E-Gov nicht kennt
        datenschutz = b.kat_von("C", "DataProtection")
        self.assertIn("nirgends", datenschutz.unstimmig["012"]["bemerkung"])
        self.assertEqual(list(b.kat_von("H", "DataProtection").unstimmig), ["012"])
        # technische Einstellung ohne Abweichung: Kategorie vorhanden, aber leer
        self.assertEqual(list(b.kat_von("D", "ReferenceNumberCreationModeFile").unstimmig), [])

    def test_federfuehrung(self):
        self.lauf()
        self.assertEqual(self.unstimmig("E1"), ["02"])                                   # in E-Gov leer
        self.assertEqual(self.unstimmig("E2"), ["4", "45", "451", "451.1", "451.2", "451.9"])
        self.assertEqual(self.unstimmig("E3"), ["011"])                                  # Digital Office fehlt in E-Gov
        self.assertEqual(self.unstimmig("E4"), ["012"])                                  # BAKOM-ALT in E-Gov inaktiv
        self.assertEqual(self.unstimmig("E5"), ["451.0"])                                # E-Gov-eigene Untergruppe
        self.assertEqual(self.unstimmig("E8"), ["9", "91"])                              # in GEVER leer
        # gleiche Bezeichnung, andere TransportID gilt nicht als verschieden – aber 45 hat in E-Gov eine andere Gruppe
        self.assertEqual(self.b.kat("E2").unstimmig["45"]["g_wirksam"], "BAKOM-TP-SND")
        self.assertIn("Human Review", self.b.kat("E3").bemerkung)

    def test_ohne_gruppen_exporte(self):
        self.lauf(gruppen=False)
        self.assertIsNone(self.b.u)
        for nummer in ("E3", "E4", "E5", "E6", "E7"):
            self.assertEqual(self.unstimmig(nummer), [])
            self.assertIn("Nicht geprüft", self.b.kat(nummer).bemerkung)
        self.assertEqual(self.unstimmig("E1"), ["02"])
        if openpyxl is not None:
            self.assertNotIn("Gruppen", openpyxl.load_workbook(self.ergebnis["datei"]).sheetnames)

    def test_oberste_ebene_und_rohkopie(self):
        """Vorgabe 1: Erbt GEVER einen Wert von ganz oben, den E-Gov oben nicht liefert, wird das ausgewiesen."""
        self.lauf(beispiel={"gever_hierarchie": {"MaxSubFileNestingLevelForFile": 5}})
        wurzel = dict((w["eig"], w) for w in self.b.wurzel)
        self.assertFalse(wurzel["MaxSubFileNestingLevelForFile"]["gleich"])
        self.assertEqual(wurzel["MaxSubFileNestingLevelForFile"]["direkt"], 15)       # alle GEVER-Positionen erben
        self.assertFalse(wurzel["DelimiterPrefixForFile"]["gleich"])                  # GEVER «-», E-Gov leer
        self.assertEqual(wurzel["DelimiterPrefixForFile"]["g_oben"], "-")
        self.assertIsNone(wurzel["DelimiterPrefixForFile"]["e_oben"])
        self.assertTrue(wurzel["ReferenceNumberCreationModeFile"]["gleich"])
        roh = self.b.rohkopie()
        self.assertEqual(roh["MaxSubFileNestingLevelForFile"][0], 15)
        self.assertEqual(roh["DelimiterPrefixForFile"][0], 15)
        self.assertNotIn("ReferenceNumberCreationModeFile", roh)


class TestMehrheitlichUnstimmig(Basis):
    """Über 50 % unstimmig: Beispiele zeigen und die Positionen aufführen, die NICHT unstimmig sind."""

    def test_beispiele_und_ausnahmen(self):
        gever, egov = hilfe.beispiel_mit_gruppen()
        hilfe.aendere(gever, "ActaNova-91-BAKOM", DelimiterPrefixForFile="-")      # ausdrücklich wie in E-Gov
        hilfe.aendere(gever, "ActaNova-02-BAKOM", DelimiterPrefixForFile="-")
        self.lauf(gever, egov)
        k = self.b.kat_von("F", "DelimiterPrefixForFile")
        self.assertEqual(len(k.alle), 14)
        self.assertEqual(len(k.unstimmig), 12)          # GEVER erbt («*»), E-Gov schreibt aus
        self.assertTrue(k.mehrheitlich)
        zeilen = [z for z in self.liste() if z[0] == k.nummer]
        self.assertEqual(sorted(set(z[2] for z in zeilen)), [un.Z_BEISPIEL, un.Z_STIMMT])
        self.assertEqual([z[3] for z in zeilen if z[2] == un.Z_STIMMT], ["02", "91"])
        beispiele = [z for z in zeilen if z[2] == un.Z_BEISPIEL]
        self.assertEqual(len(beispiele), 1)
        self.assertIn("so an 12 von 12", beispiele[0][12])
        self.assertEqual((beispiele[0][6], beispiele[0][8]), ("* (geerbt)", "-"))
        # eine Kategorie unter 50 %: alle unstimmigen Positionen einzeln
        zeilen = [z for z in self.liste() if z[0] == "E2"]
        self.assertEqual([z[2] for z in zeilen], [un.Z_UNSTIMMIG] * 6)

    def test_genau_die_haelfte_gilt_nicht_als_mehrheitlich(self):
        k = un.Kategorie("X1", "Test", "Test", "", "")
        for nr in ("1", "2"):
            k.zeile(nr, nr == "1")
        self.assertFalse(k.mehrheitlich)
        k.zeile("3", True)
        self.assertTrue(k.mehrheitlich)


@unittest.skipIf(openpyxl is None, "openpyxl nicht installiert")
class TestDatei(Basis):
    def test_blaetter_formeln_und_zeilenzahlen(self):
        self.lauf()
        mappe = openpyxl.load_workbook(self.ergebnis["datei"])
        self.assertEqual(mappe.sheetnames, ["Lesehilfe", "Prüfung der Vorgaben", "Kategorien", "Unstimmigkeiten",
                                            "Ordnungssystem-Ebene", "Gruppen"])
        werte = openpyxl.load_workbook(self.ergebnis["datei"], data_only=True)["Kategorien"]
        formeln = mappe["Kategorien"]
        liste = self.liste()
        self.assertEqual(formeln.max_row - 1, len(self.b.kategorien))
        for nr in range(2, formeln.max_row + 1):
            nummer = formeln.cell(nr, 1).value
            k = self.b.kat(nummer)
            self.assertEqual(formeln.cell(nr, 7).value, len(k.unstimmig), nummer)
            self.assertEqual(formeln.cell(nr, 8).value, "=IF(F%d=0,0,G%d/F%d)" % (nr, nr, nr))
            self.assertEqual(formeln.cell(nr, 11).value, "=COUNTIF(Unstimmigkeiten!$A:$A,A%d)" % nr)
            # mitgeschriebene Ergebnisse stimmen mit dem Blatt «Unstimmigkeiten» überein
            self.assertEqual(werte.cell(nr, 11).value, sum(1 for z in liste if z[0] == nummer), nummer)
            self.assertAlmostEqual(werte.cell(nr, 8).value, k.anteil, places=9)
        # Positionsnummern sind Text (sonst würde Excel «451.10» zu 451.1 machen)
        self.assertTrue(all(isinstance(z[3], str) for z in liste))

    def test_pruefung_der_vorgaben(self):
        self.lauf()
        blatt = openpyxl.load_workbook(self.ergebnis["datei"])["Prüfung der Vorgaben"]
        nummern = [blatt.cell(nr, 1).value for nr in range(2, blatt.max_row + 1)]
        self.assertEqual(nummern, [1, 2, 3, 4, 5, 6, 7, 8, 9, "–"])
        text = " ".join(str(blatt.cell(nr, spalte).value) for nr in range(2, blatt.max_row + 1) for spalte in (3, 4))
        self.assertIn("011", text)        # Position mit Gruppe ohne Entsprechung wird genannt
        self.assertIn("VORAUSSETZUNG", text)

    def test_keine_benutzerkennungen(self):
        self.lauf()
        with zipfile.ZipFile(self.ergebnis["datei"]) as paket:
            for name in paket.namelist():
                self.assertNotIn(hilfe.TESTBENUTZER.encode("utf-8"), paket.read(name), name)

    def test_aufruf_ueber_die_kommandozeile(self):
        gever_zeilen, egov_zeilen = hilfe.beispiel_mit_gruppen()
        gever, egov = hilfe.schreibe_beispiel(self.ordner, gever_zeilen, egov_zeilen)
        code = un.hauptprogramm(["--gever", str(gever), "--egov", str(egov), "--ausgabe", str(self.ordner / "aus2")])
        self.assertEqual(code, 0)
        self.assertEqual(len(list((self.ordner / "aus2").glob("Unstimmigkeiten_*.xlsx"))), 1)
        self.assertEqual(un.hauptprogramm(["--gever", str(gever)]), 1)      # nur eine Datei: Abbruch mit Meldung


if __name__ == "__main__":
    unittest.main(verbosity=2)
