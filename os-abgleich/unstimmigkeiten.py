#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unstimmigkeiten zwischen dem Ordnungssystem in Acta Nova GEVER und in Acta Nova E-Gov
=====================================================================================

Zweck
-----
Das Skript vergleicht einen GEVER-Export und einen E-Gov-Export des Ordnungssystems
(und, falls vorhanden, die Gruppen-Exporte beider Systeme) und schreibt eine
Excel-Datei mit ALLEN Unstimmigkeiten – je Kategorie mit jeder betroffenen
Ordnungsposition.

Ist in einer Kategorie mehr als die Hälfte der Positionen unstimmig, wird die
Unstimmigkeit an Beispielen gezeigt; aufgeführt werden dann die Positionen, die
NICHT unstimmig sind (die Ausnahmen sind dort die kürzere und nützlichere Liste).

Das Skript ändert nichts – weder in Acta Nova noch an den Exporten. Es ergänzt
`os_abgleich.py` (Importdatei und Prüfbericht) um eine reine Bestandesaufnahme.

Aufruf
------
    python unstimmigkeiten.py
        sucht die Exporte im Unterordner «eingang» und schreibt nach «ausgabe»

    python unstimmigkeiten.py --gever GEVER.xlsx --egov EGOV.xlsx
                              [--gruppen-gever GRUPPEN.xlsx --gruppen-egov GRUPPEN.xlsx]
                              [--ausgabe ORDNER]

Voraussetzungen: Python 3.8 oder neuer, `os_abgleich.py` im selben Ordner. Keine Zusatzpakete.
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys
from collections import Counter, OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import os_abgleich as oa  # noqa: E402

VERSION = "0.2.0"
STERN = oa.STERN
SCHWELLE = 0.5          # über diesem Anteil gilt eine Kategorie als «mehrheitlich unstimmig»
MAX_BEISPIELE = 3       # so viele Beispiele werden dann gezeigt (je häufigstem Muster eines)

Z_UNSTIMMIG = "unstimmig"
Z_BEISPIEL = "Beispiel für die Unstimmigkeit"
Z_STIMMT = "NICHT unstimmig"

# Spalten, die nie verglichen werden: Kennung und Verweise des jeweiligen Systems bzw. berechnete Spalten
NICHT_VERGLEICHEN = ("TransportID", "TopLevelSubjectArea", "ParentSubjectArea", "IsActive", "CanBeSelected", "Remark",
                     "ShortName", "LeadingShortNameSeparator", "LeadingGroup")
METADATEN = [e for e, r in oa.SPALTENREGELN.items() if r == oa.UEBERNEHMEN]
# Technische Einstellungen in fester Reihenfolge (so bleiben die Nummern D1 bis D17 von Lauf zu Lauf gleich),
# unabhängig davon, wie os_abgleich.py die einzelne Spalte heute behandelt.
TECHNIK = ["DelimiterPrefixForFile", "DelimiterPrefixForSubFile", "ReferenceNumberCreationModeFile",
           "MaxSubFileNestingLevelForFile", "DefaultHasClosingNote", "KeepSubjectAreaWhenRecording", "AllowUserFolderEdit",
           "IsDocumentPreviewInitiallyVisible", "AdditionalComponentClassificationType", "IsHidden", "Protection", "Code",
           "CopyRecipientsAttachmentTemplate", "CoverSheetAttachmentTemplate", "AttachedDocumentsAttachmentTemplate",
           "ValidFrom", "ValidTo"]
VORLAGEN = ("CopyRecipientsAttachmentTemplate", "CoverSheetAttachmentTemplate", "AttachedDocumentsAttachmentTemplate")
VERWEISE = set(oa.REFERENZ_EIGENSCHAFTEN) | set(VORLAGEN)   # Spalten mit Verweisen oder festen Listenwerten

# Was der Abgleich (os_abgleich.py) mit einer Kategorie macht, soweit es sich aus den Vorgaben von BAKOM ergibt
FOLGE = {
    "A1": "Wird in E-Gov neu angelegt; «Gültig von» und federführende OE aus GEVER (Vorgaben 3 und 7).",
    "A2": "Vorgabe 9: Die Zeilen bleiben unverändert und werden im Prüfbericht ausgewiesen (Blatt «Nur in E-Gov»).",
    "A3": "Vorgabe 9: wird im Prüfbericht ausgewiesen (Hinweis «Struktur verschieden»).",
    "A4": "Vorgabe 5: Kurzbezeichnung und Trennzeichen werden an GEVER angeglichen; die Positionsnummer bleibt gleich.",
    "B1": "Bleibt unverändert, bis ein Mensch entschieden hat (Blatt «Entscheide» im Prüfbericht).",
    "E1": "Vorgabe 7: wird aus GEVER übernommen.",
    "E2": "Vorgabe 7: wird aus GEVER übernommen; an aktiven Endpositionen mit Hinweis «Bitte prüfen».",
}
FOLGE_SPALTE = {
    ("D", "MaxSubFileNestingLevelForFile"): "Vorgabe 4: wird aus GEVER übernommen (vorerst an den obersten Positionen gesetzt, "
                                            "bis Vorgabe 1 geklärt ist).",
    ("D", "CopyRecipientsAttachmentTemplate"): "Vorgabe 6: wird nicht transportiert – kein Handlungsbedarf.",
    ("H", "CopyRecipientsAttachmentTemplate"): "Vorgabe 6: wird nicht transportiert – kein Handlungsbedarf.",
    ("D", "ValidFrom"): "Vorgabe 3: Bestehende Positionen behalten den E-Gov-Wert – kein Handlungsbedarf.",
    ("D", "ValidTo"): "Vorgabe 2: Die Enddaten in E-Gov werden gelöscht.",
}


# =============================================================================
# Kategorien
# =============================================================================

class Kategorie:
    """Eine Art von Unstimmigkeit mit ihrer Grundgesamtheit und den betroffenen Positionen."""

    def __init__(self, nummer, thema, name, regel, grundgesamtheit, bezug="", bemerkung=""):
        self.nummer, self.thema, self.name, self.regel = nummer, thema, name, regel
        self.grundgesamtheit, self.bezug, self.bemerkung = grundgesamtheit, bezug, bemerkung
        self.alle = OrderedDict()       # Positionsnummer -> Zeile (ganze Grundgesamtheit)
        self.unstimmig = OrderedDict()  # Positionsnummer -> Zeile (nur die unstimmigen)

    def zeile(self, nr, unstimmig, merkmal="", g_roh="", g_wirksam="", e_roh="", e_wirksam="", bemerkung="", muster=None):
        eintrag = {"merkmal": merkmal, "g_roh": g_roh, "g_wirksam": g_wirksam, "e_roh": e_roh, "e_wirksam": e_wirksam,
                   "bemerkung": bemerkung, "muster": muster if muster is not None else (g_roh, e_roh)}
        self.alle[nr] = eintrag
        if unstimmig:
            self.unstimmig[nr] = eintrag

    @property
    def anteil(self):
        return len(self.unstimmig) / float(len(self.alle)) if self.alle else 0.0

    @property
    def mehrheitlich(self):
        return self.anteil > SCHWELLE

    def beispiele(self, aktive):
        """Je häufigstem Muster ein Beispiel (bevorzugt eine in E-Gov aktive Position)."""
        muster = Counter(z["muster"] for z in self.unstimmig.values())
        ergebnis = []
        for schluessel, anzahl in muster.most_common(MAX_BEISPIELE):
            kandidaten = [nr for nr, z in self.unstimmig.items() if z["muster"] == schluessel]
            nr = next((n for n in kandidaten if n in aktive), kandidaten[0])
            ergebnis.append((nr, self.unstimmig[nr], anzahl))
        return ergebnis

    def darstellung(self):
        if not self.unstimmig:
            return "keine Unstimmigkeit"
        if self.mehrheitlich:
            stimmig = len(self.alle) - len(self.unstimmig)
            beispiele = min(MAX_BEISPIELE, len(set(z["muster"] for z in self.unstimmig.values())))
            return ("mehrheitlich unstimmig: %s, dazu %s"
                    % ("1 Beispiel" if beispiele == 1 else "%d Beispiele" % beispiele,
                       ("die eine Position, die NICHT unstimmig ist" if stimmig == 1
                        else "alle %d Positionen, die NICHT unstimmig sind" % stimmig) if stimmig
                       else "keine Ausnahme (alle Positionen sind unstimmig)"))
        if len(self.unstimmig) == 1:
            return "die eine unstimmige Position ist aufgeführt"
        return "alle %d unstimmigen Positionen sind aufgeführt" % len(self.unstimmig)


class Bestandesaufnahme:
    def __init__(self, gever, egov, gruppen_gever=None, gruppen_egov=None):
        # Der Abgleich liefert den zusammengeführten Baum (Zuordnung über die Positionsnummer), die Führung laut
        # GEVER, die Konflikte und die Übersetzung der Gruppen. Verglichen werden hier aber die EXPORTE selbst.
        self.a = oa.Abgleich(gever, egov, gruppen_gever=gruppen_gever, gruppen_egov=gruppen_egov)
        self.g, self.e, self.u = gever, egov, self.a.uebersetzung
        self.pos = self.a.pos
        self.gemeinsam = [nr for nr, p in self.pos.items() if p.gever is not None and p.egov is not None]
        self.in_gever = [nr for nr, p in self.pos.items() if p.gever is not None]
        self.in_egov = [nr for nr, p in self.pos.items() if p.egov is not None]
        self.aktiv = set(nr for nr, p in self.pos.items() if p.egov is not None and p.egov.get("IsActive") is True)
        self.kategorien = []
        self._baue()

    # -- Anzeige --------------------------------------------------------------------
    def text(self, wert, eig=None, aus_gever=True):
        """Lesbarer Wert: «*» = geerbt, leer = (leer), Gruppen mit Kurzbezeichnung, Verweise gekürzt."""
        if wert == STERN:
            return "* (geerbt)"
        if oa.leer(wert):
            return "(leer)"
        if eig == "LeadingGroup" and self.u is not None:
            gruppen = self.u.gever if aus_gever else self.u.egov
            return gruppen.kurz(oa.Export.verweis(wert)[0])
        text = oa.kurz(wert)
        return text if len(text) <= 300 else text[:297] + "…"

    def name(self, eig):
        e_name = self.e.spalte[eig].bezeichnung if eig in self.e.spalte else None
        g_name = self.g.spalte[eig].bezeichnung if eig in self.g.spalte else None
        if e_name and g_name and e_name != g_name:
            return "%s (GEVER: %s)" % (e_name, g_name)
        return e_name or g_name or eig

    def werte(self, nr, eig):
        """(GEVER roh, GEVER wirksam, E-Gov roh, E-Gov wirksam) – None, wo es die Position nicht gibt."""
        p = self.pos[nr]
        g_roh = g_wirk = e_roh = e_wirk = None
        if p.gever is not None and eig in self.g.spalte:
            g_roh, g_wirk = p.gever.get(eig), self.g.wirksam(p.gever_tid, eig)
        if p.egov is not None and eig in self.e.spalte:
            e_roh, e_wirk = p.egov.get(eig), self.e.wirksam(p.egov_tid, eig)
        return g_roh, g_wirk, e_roh, e_wirk

    def neu(self, *argumente, **optionen):
        kategorie = Kategorie(*argumente, **optionen)
        self.kategorien.append(kategorie)
        return kategorie

    def status_gever(self, p):
        if p.gever is None:
            return "fehlt"
        return "Aktiv %s, Auswahl möglich %s, Vermerk E-Gov: %s" % (
            oa.ja_nein(p.gever.get("IsActive")), oa.ja_nein(p.gever.get("CanBeSelected")), "ja" if p.markierung else "nein")

    @staticmethod
    def status_egov(p):
        if p.egov is None:
            return "fehlt"
        return "Aktiv %s, Auswahl möglich %s" % (oa.ja_nein(p.egov.get("IsActive")), oa.ja_nein(p.egov.get("CanBeSelected")))

    # -- Aufbau aller Kategorien ---------------------------------------------------------
    def _baue(self):
        self._bestand_und_struktur()
        self._aktenfuehrendes_system()
        self._wirksame_werte("C", "Aktenführungs-Metadaten", METADATEN)
        self._bemerkung()
        self._wirksame_werte("D", "Technische Einstellungen", TECHNIK)
        self._technik_besonderheiten()
        self._federfuehrung()
        self._vererbung()
        self._nur_in_gever()
        self._verweise()
        self._stammdaten()
        self._wurzel()
        for kategorie in self.kategorien:
            if kategorie.nummer in FOLGE and not kategorie.bemerkung:
                kategorie.bemerkung = FOLGE[kategorie.nummer]
        for (buchstabe, eig), text in FOLGE_SPALTE.items():
            kategorie = self.kat_von(buchstabe, eig) if (eig in self.e.spalte and eig in self.g.spalte) else None
            if kategorie is not None and not kategorie.bemerkung:
                kategorie.bemerkung = text

    # -- A: Bestand und Struktur ------------------------------------------------------------
    def _bestand_und_struktur(self):
        g, e, pos = self.g, self.e, self.pos
        thema = "A  Bestand und Struktur"
        k = self.neu("A1", thema, "Position fehlt in E-Gov (nur in GEVER vorhanden)",
                     "Die Positionsnummer gibt es in GEVER, in E-Gov aber nicht.", "alle Positionen in GEVER",
                     bezug="Neue Positionen")
        for nr in self.in_gever:
            p = pos[nr]
            k.zeile(nr, p.egov is None, "Position", self.status_gever(p), "", "fehlt" if p.egov is None else "vorhanden", "",
                    "Wird in E-Gov neu angelegt. Übergeordnete Position: %s. Federführende OE in GEVER: %s. Gültig von in "
                    "GEVER: %s." % (p.eltern or "–", self.text(g.wirksam(p.gever_tid, "LeadingGroup"), "LeadingGroup"),
                                    self.text(p.gever.get("ValidFrom"))) if p.egov is None else "")

        k = self.neu("A2", thema, "Position nur in E-Gov (im GEVER-OS nicht vorhanden)",
                     "Die Positionsnummer gibt es in E-Gov, in GEVER aber nicht.", "alle Positionen in E-Gov",
                     bezug="Vorgabe 9; E8")
        for nr in self.in_egov:
            p = pos[nr]
            bemerkung = ""
            if p.gever is None:
                erbt = [self.e.spalte[s.eigenschaft].bezeichnung for s in e.spalten if p.egov.get(s.eigenschaft) == STERN]
                bemerkung = ("Übergeordnete Position: %s. %s" % (
                    p.eltern or "–",
                    "Erbt %d Werte von der übergeordneten Position (%s); diese ändern sich mit, wenn sich die "
                    "übergeordnete Position ändert." % (len(erbt), ", ".join(erbt)) if erbt else "Erbt keine Werte."))
            k.zeile(nr, p.gever is None, "Position", "fehlt" if p.gever is None else "vorhanden", "",
                    self.status_egov(p), "", bemerkung)

        k = self.neu("A3", thema, "Strukturknoten im einen System, Endposition im andern",
                     "Die Position hat nur in einem der beiden Systeme Unterpositionen.", "Positionen in beiden Systemen",
                     bezug="Vorgabe 9")
        for nr in self.gemeinsam:
            p = pos[nr]
            def art(knoten, kinder):
                return "Strukturknoten (%d Unterpositionen: %s)" % (len(kinder), ", ".join(kinder)) if knoten else "Endposition"
            kinder_g = [g.nummer[t] for t in g.kinder[p.gever_tid]]
            kinder_e = [e.nummer[t] for t in e.kinder[p.egov_tid]]
            k.zeile(nr, p.knoten_gever != p.knoten_egov, "Art der Position", art(p.knoten_gever, kinder_g), "",
                    art(p.knoten_egov, kinder_e), "")

        k = self.neu("A4", thema, "Positionsnummer anders zusammengesetzt (Kurzbezeichnung / vorangestelltes Trennzeichen)",
                     "Kurzbezeichnung oder wirksames vorangestelltes Trennzeichen sind verschieden. Die Positionsnummer "
                     "selbst ist gleich.", "Positionen in beiden Systemen", bezug="Vorgabe 5")
        for nr in self.gemeinsam:
            p = pos[nr]
            _gr, g_w, _er, e_w = self.werte(nr, "LeadingShortNameSeparator")
            kurz_g, kurz_e = oa.anzeige(p.gever.get("ShortName")), oa.anzeige(p.egov.get("ShortName"))
            def paar(kurz, trenner):
                return "Kurzbezeichnung «%s», Trennzeichen %s" % (kurz, self.text(trenner))
            k.zeile(nr, kurz_g != kurz_e or not oa.gleich(g_w, e_w), "Kurzbezeichnung + vorangestelltes Trennzeichen",
                    paar(kurz_g, p.gever.get("LeadingShortNameSeparator")), paar(kurz_g, g_w),
                    paar(kurz_e, p.egov.get("LeadingShortNameSeparator")), paar(kurz_e, e_w),
                    "Ergibt in beiden Systemen die Nummer %s." % nr)

        muster = "ActaNova-%%s-%s" % (g.hier_kurz or "BAKOM")
        k = self.neu("A5", thema, "TransportID folgt nicht dem üblichen Muster",
                     "Üblich: GEVER «%s» und E-Gov «<Nummer>». Unstimmig: jede andere Kombination (meist GUIDs später "
                     "angelegter Positionen)." % (muster % "<Nummer>"), "Positionen in beiden Systemen",
                     bemerkung="Kein Fehler: Die Zuordnung läuft über die Positionsnummer.")
        for nr in self.gemeinsam:
            p = pos[nr]
            ueblich = p.gever_tid == muster % p.egov_tid and p.egov_tid == nr
            if p.gever_tid == p.egov_tid:
                art = "Gleiche TransportID in beiden Systemen."
            elif oa.RE_GUID.match(p.gever_tid) and oa.RE_GUID.match(p.egov_tid):
                art = "Verschiedene GUID: in beiden Systemen unabhängig angelegt."
            elif oa.RE_GUID.match(p.gever_tid):
                art = "GEVER mit GUID, E-Gov mit Nummer."
            else:
                art = ""
            k.zeile(nr, not ueblich, "TransportID", p.gever_tid, "", p.egov_tid, "", "" if ueblich else art)

        k = self.neu("A6", thema, "Übergeordnete Position verschieden",
                     "Die Position hängt in den beiden Systemen an verschiedenen übergeordneten Positionen.",
                     "Positionen in beiden Systemen")
        for nr in self.gemeinsam:
            p = pos[nr]
            eltern_g = g.nummer[g.eltern[p.gever_tid]] if g.eltern[p.gever_tid] is not None else "(oberste Ebene)"
            eltern_e = e.nummer[e.eltern[p.egov_tid]] if e.eltern[p.egov_tid] is not None else "(oberste Ebene)"
            k.zeile(nr, eltern_g != eltern_e, "Übergeordnete Position", eltern_g, "", eltern_e, "")

    # -- B: Aktenführendes System ------------------------------------------------------------
    def _aktenfuehrendes_system(self):
        g, pos = self.g, self.pos
        thema = "B  Aktenführendes System"
        k = self.neu("B1", thema, "Konflikt: Zustand in E-Gov widerspricht den Angaben in GEVER",
                     "K1: in GEVER wählbar, in E-Gov aktiv. K2: in GEVER gesperrt ohne Vermerk E-Gov, in E-Gov aktiv. "
                     "K3: Vermerk E-Gov, aber in GEVER wählbar. K4: nur in E-Gov und dort aktiv. K5: in GEVER inaktiv, in "
                     "E-Gov aktiv. K6: in GEVER Strukturknoten, in E-Gov aktive Endposition.", "alle Positionen in E-Gov",
                     bezug="E1; Blatt «Entscheide» im Prüfbericht")
        for nr in self.in_egov:
            p = pos[nr]
            k.zeile(nr, bool(p.konflikt), "Aktiv / Auswahl möglich", self.status_gever(p), "", self.status_egov(p), "",
                    "%s: %s" % (p.konflikt, oa.KONFLIKT_TEXT[p.konflikt]) if p.konflikt else "", muster=p.konflikt)

        k = self.neu("B2", thema, "Laut GEVER führt E-Gov – in E-Gov aber nicht aktiv und wählbar",
                     "GEVER: Auswahl möglich = Nein und Vermerk E-Gov. E-Gov: nicht aktiv oder nicht wählbar (oder die "
                     "Position fehlt).", "Positionen, die laut GEVER von E-Gov geführt werden")
        for nr in self.in_gever:
            p = pos[nr]
            if p.fuehrung != oa.F_EGOV:
                continue
            in_ordnung = p.egov is not None and p.egov.get("IsActive") is True and p.egov.get("CanBeSelected") is True
            k.zeile(nr, not in_ordnung, "Aktiv / Auswahl möglich", self.status_gever(p), "", self.status_egov(p), "",
                    "" if in_ordnung else "Wird in E-Gov aktiviert.")

        k = self.neu("B3", thema, "GEVER-Angaben widersprüchlich: «nach E-Gov migriert», aber nicht als E-Gov gekennzeichnet",
                     "In «Beschreibung Dossierbildung» steht, die Position sei nach E-Gov migriert; sie trägt aber keinen "
                     "Vermerk E-Gov.", "alle Positionen in GEVER", bezug="Hinweis «GEVER-Stammdaten prüfen»")
        if "FileMappingDescription" in g.spalte:
            for nr in self.in_gever:
                p = pos[nr]
                text = p.gever.get("FileMappingDescription")
                treffer = isinstance(text, str) and bool(oa.MUSTER_MIGRIERT.search(text)) and not p.markierung
                k.zeile(nr, treffer, g.spalte["FileMappingDescription"].bezeichnung,
                        self.status_gever(p) + (" | «%s»" % self.text(text) if treffer else ""), "", self.status_egov(p), "")

        k = self.neu("B4", thema, "Vermerk E-Gov an einem Strukturknoten",
                     "Der Vermerk «… in der Fachapplikation E-Gov geführt» steht an einer Position mit Unterpositionen.",
                     "Positionen mit Vermerk E-Gov in GEVER",
                     bemerkung="Massgebend für die Führung sind die Endpositionen; der Vermerk am Knoten hat keine Wirkung.")
        for nr in self.in_gever:
            p = pos[nr]
            if p.markierung:
                k.zeile(nr, p.knoten_gever, "Vermerk E-Gov", "Strukturknoten" if p.knoten_gever else "Endposition", "",
                        self.status_egov(p), "")

        k = self.neu("B5", thema, "Strukturknoten ist in E-Gov wählbar",
                     "Die Position hat in GEVER Unterpositionen, in E-Gov steht «Auswahl möglich = Ja».",
                     "Strukturknoten (laut GEVER), die es in E-Gov gibt")
        for nr in self.gemeinsam:
            p = pos[nr]
            if p.knoten_gever:
                k.zeile(nr, p.egov.get("CanBeSelected") is True, "Auswahl möglich", self.status_gever(p), "",
                        self.status_egov(p), "")

        k = self.neu("B6", thema, "E-Gov-Bemerkung enthält den Vermerk «… werden in GEVER geführt»",
                     "Der umgekehrte Vermerk steht nur an wenigen der von GEVER geführten Positionen.",
                     "alle Positionen in E-Gov",
                     bemerkung="Uneinheitlich: Der Vermerk steht nur an einem kleinen Teil der von GEVER geführten Positionen.")
        for nr in self.in_egov:
            p = pos[nr]
            text = p.egov.get("Remark")
            treffer = isinstance(text, str) and bool(oa.MUSTER_GEVER.search(text) and oa.MUSTER_VERB_GEFUEHRT.search(text))
            k.zeile(nr, treffer, self.name("Remark"), self.status_gever(p), "", self.status_egov(p), "",
                    "Führung laut GEVER: %s." % p.fuehrung if treffer else "")

    # -- C / D: wirksame Werte je Spalte ----------------------------------------------------
    def _wirksame_werte(self, buchstabe, thema_name, eigenschaften):
        thema = "%s  %s (wirksamer Wert)" % (buchstabe, thema_name)
        laufnummer = 0
        for eig in eigenschaften:
            if eig not in self.e.spalte or eig not in self.g.spalte:
                continue
            laufnummer += 1
            bezug = {"ValidTo": "Vorgabe 2", "ValidFrom": "Vorgabe 3", "MaxSubFileNestingLevelForFile": "Vorgabe 4",
                     "CopyRecipientsAttachmentTemplate": "Vorgabe 6", "PublicDisclosureIntention": "E2",
                     "ArchivalValueReasonOptional": "E3", "DataProtection": "E6", "Name:de": "E7"}.get(eig, "")
            k = self.neu("%s%d" % (buchstabe, laufnummer), thema, "%s: wirksamer Wert verschieden" % self.name(eig),
                         "Der wirksame Wert (Vererbung aufgelöst) ist in GEVER und E-Gov verschieden.",
                         "Positionen in beiden Systemen", bezug=bezug)
            bekannt = self.e.bekannte_werte(eig) if eig in VERWEISE else None
            for nr in self.gemeinsam:
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                verschieden = not oa.gleich(g_w, e_w)
                bemerkung = ""
                if verschieden:
                    if oa.leer(g_w):
                        bemerkung = "GEVER leer, E-Gov hat einen Wert."
                    elif oa.leer(e_w):
                        bemerkung = "E-Gov leer, GEVER hat einen Wert."
                    if bekannt is not None and not oa.leer(g_w) and g_w not in bekannt:
                        bemerkung = "Der GEVER-Wert kommt im E-Gov-Export nirgends vor."
                k.zeile(nr, verschieden, self.name(eig), self.text(g_roh, eig), self.text(g_w, eig),
                        self.text(e_roh, eig, False), self.text(e_w, eig, False), bemerkung,
                        muster=(self.text(g_w, eig), self.text(e_w, eig, False)))

    def _bemerkung(self):
        """Bemerkung / Beschreibung Position: verglichen wird der fachliche Text ohne die Vermerke zur Führung."""
        if "Remark" not in self.e.spalte or "Remark" not in self.g.spalte:
            return
        nummer = "C%d" % (1 + sum(1 for k in self.kategorien if k.nummer.startswith("C")))
        k = self.neu(nummer, "C  Aktenführungs-Metadaten (wirksamer Wert)",
                     "%s: fachlicher Text verschieden" % self.name("Remark"),
                     "Verglichen ohne die Vermerke «… in der Fachapplikation E-Gov geführt» (GEVER) und «… in GEVER "
                     "geführt» (E-Gov).", "Positionen in beiden Systemen")
        for nr in self.gemeinsam:
            p = self.pos[nr]
            text_g = oa.Abgleich.ohne_fachapp_hinweis(p.gever.get("Remark"))
            text_e = oa.Abgleich.ohne_gever_hinweis(p.egov.get("Remark"))
            verschieden = not oa.gleich(text_g, text_e)
            bemerkung = ""
            if verschieden:
                bemerkung = ("Fachliche Beschreibung nur in GEVER." if oa.leer(text_e)
                             else ("Text nur in E-Gov." if oa.leer(text_g) else "Texte verschieden."))
            k.zeile(nr, verschieden, self.name("Remark"), self.text(p.gever.get("Remark")), self.text(text_g),
                    self.text(p.egov.get("Remark")), self.text(text_e), bemerkung,
                    muster=("Text" if not oa.leer(text_g) else "(leer)", "Text" if not oa.leer(text_e) else "(leer)"))

    def _technik_besonderheiten(self):
        g, pos = self.g, self.pos
        thema = "D  Technische Einstellungen (wirksamer Wert)"
        basis = sum(1 for k in self.kategorien if k.nummer.startswith("D"))
        eig = "DelimiterPrefixForFile"
        if eig in g.spalte:
            k = self.neu("D%d" % (basis + 1), thema, "%s: in GEVER wirksam leer" % self.name(eig),
                         "Dossiers an dieser Position erhalten ein Aktenzeichen ohne Trennzeichen nach der Positionsnummer.",
                         "alle Positionen in GEVER", bezug="S6")
            for nr in self.in_gever:
                p = pos[nr]
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                bemerkung = ""
                if oa.leer(g_w):
                    quelle = p.gever_tid
                    while g.zeile_von_tid[quelle].get(eig) == STERN and g.eltern[quelle] is not None:
                        quelle = g.eltern[quelle]
                    bemerkung = ("In GEVER ausdrücklich leer." if quelle == p.gever_tid
                                 else "Erbt «leer» von %s." % g.nummer[quelle])
                k.zeile(nr, oa.leer(g_w), self.name(eig), self.text(g_roh), self.text(g_w),
                        "fehlt" if p.egov is None else self.text(e_roh), "" if p.egov is None else self.text(e_w), bemerkung)
        eig = "ValidFrom"
        if eig in g.spalte:
            k = self.neu("D%d" % (basis + 2), thema, "%s: in GEVER leer" % self.name(eig),
                         "Die Position hat in GEVER kein «Gültig von».", "alle Positionen in GEVER", bezug="Vorgabe 3")
            for nr in self.in_gever:
                p = pos[nr]
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                k.zeile(nr, oa.leer(g_w), self.name(eig), self.text(g_roh), self.text(g_w),
                        "fehlt" if p.egov is None else self.text(e_roh), "" if p.egov is None else self.text(e_w),
                        ("Neue Position: würde in E-Gov ohne «Gültig von» angelegt." if p.egov is None else "")
                        if oa.leer(g_w) else "")

    # -- E: Federführende Organisationseinheit ----------------------------------------------
    def _federfuehrung(self):
        eig = "LeadingGroup"
        if eig not in self.g.spalte or eig not in self.e.spalte:
            return
        g, e, u, pos = self.g, self.e, self.u, self.pos
        thema = "E  Federführende Organisationseinheit"

        def tid(wert):
            return None if oa.leer(wert) else oa.Export.verweis(wert)[0]

        def entspricht(g_w, e_w):
            if oa.gleich(g_w, e_w):
                return True
            return u is not None and not oa.leer(g_w) and not oa.leer(e_w) and u.ziel(tid(g_w)) == tid(e_w)

        leer_k = self.neu("E1", thema, "In E-Gov leer, in GEVER gesetzt",
                          "GEVER nennt (wirksam) eine federführende Organisationseinheit, in E-Gov ist das Feld leer.",
                          "Positionen in beiden Systemen", bezug="Vorgabe 7")
        andere = self.neu("E2", thema, "In E-Gov eine andere Gruppe als in GEVER",
                          "Beide Systeme nennen eine Gruppe, aber nicht dieselbe. (Ohne die Fälle E3 bis E5.)",
                          "Positionen in beiden Systemen", bezug="Vorgabe 7; S2, S3")
        fehlt = self.neu("E3", thema, "GEVER-Gruppe hat in E-Gov keine Entsprechung",
                         "Die in GEVER federführende Gruppe gibt es in E-Gov nicht.", "alle Positionen in GEVER",
                         bezug="Vorgaben 7 und 8; S1",
                         bemerkung="Punkt für die Human Review. Entfällt, sobald die Gruppe in E-Gov nachgebildet ist "
                                   "(gleiche Kurzbezeichnung und gleiche Bezeichnung, aktiv) – siehe Blatt «Gruppen».")
        inaktiv = self.neu("E4", thema, "Entsprechung der GEVER-Gruppe ist in E-Gov inaktiv",
                           "Die Gruppe gibt es in E-Gov, sie ist dort aber inaktiv.", "alle Positionen in GEVER",
                           bezug="Vorgabe 8", bemerkung="Punkt für die Human Review.")
        unter = self.neu("E5", thema, "E-Gov verwendet eine eigene Untergruppe der GEVER-Gruppe",
                         "E-Gov nennt eine nur dort vorhandene Untergruppe der Gruppe, die GEVER nennt.",
                         "Positionen in beiden Systemen", bezug="S9; Prüfvermerk",
                         bemerkung="Punkt für die Human Review (Prüfvermerk): Die Untergruppe bleibt erhalten.")
        egov_inaktiv = self.neu("E6", thema, "In E-Gov federführende Gruppe ist dort inaktiv",
                                "Die Position nennt in E-Gov (wirksam) eine Gruppe, die in E-Gov inaktiv ist.",
                                "alle Positionen in E-Gov", bezug="S8")
        gever_inaktiv = self.neu("E7", thema, "In E-Gov federführende Gruppe ist in GEVER inaktiv",
                                 "Die Position nennt in E-Gov (wirksam) eine Gruppe, die es in GEVER gibt, die dort aber "
                                 "inaktiv ist.", "alle Positionen in E-Gov")
        gever_leer = self.neu("E8", thema, "In GEVER leer, in E-Gov gesetzt",
                              "E-Gov nennt (wirksam) eine federführende Organisationseinheit, GEVER keine.",
                              "Positionen in beiden Systemen")
        ohne_gruppen = u is None
        for k in (fehlt, inaktiv, unter, egov_inaktiv, gever_inaktiv):
            if ohne_gruppen:
                k.bemerkung = "Nicht geprüft: Dafür braucht es die Gruppen-Exporte beider Systeme."

        for nr in self.in_gever:
            p = pos[nr]
            g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
            spalte = self.name(eig)
            felder = (spalte, self.text(g_roh, eig), self.text(g_w, eig),
                      "fehlt" if p.egov is None else self.text(e_roh, eig, False),
                      "" if p.egov is None else self.text(e_w, eig, False))
            ziel = u.ziel(tid(g_w)) if (u is not None and not oa.leer(g_w)) else None
            ohne_entsprechung = u is not None and not oa.leer(g_w) and ziel is None
            ziel_inaktiv = ziel is not None and not u.egov.aktiv(ziel)
            if not ohne_gruppen:
                fehlt.zeile(nr, ohne_entsprechung, *felder, bemerkung=(
                    "GEVER-Gruppe «%s» (%s). %s" % (u.gever.kurz(tid(g_w)), u.gever.bezeichnung(tid(g_w)),
                                                  "Neue Position: würde ohne federführende OE angelegt." if p.egov is None
                                                  else "E-Gov behält vorerst «%s»." % self.text(e_w, eig, False))
                    if ohne_entsprechung else ""), muster=(self.text(g_w, eig), "fehlt"))
                inaktiv.zeile(nr, ziel_inaktiv, *felder,
                              bemerkung="E-Gov-Gruppe «%s» ist inaktiv." % u.egov.kurz(ziel) if ziel_inaktiv else "")
            if p.egov is None:
                continue
            untergruppe = (ziel is not None and not oa.leer(e_w) and tid(e_w) != ziel
                           and u.ist_egov_verfeinerung(tid(e_w), ziel))
            verschieden = not entspricht(g_w, e_w)
            leer_k.zeile(nr, verschieden and oa.leer(e_w) and not oa.leer(g_w), *felder,
                         bemerkung=("Strukturknoten." if p.kinder else "Endposition.")
                         if (verschieden and oa.leer(e_w)) else "", muster=("Gruppe", "(leer)"))
            andere.zeile(nr, verschieden and not oa.leer(e_w) and not oa.leer(g_w) and not ohne_entsprechung
                         and not ziel_inaktiv and not untergruppe, *felder)
            gever_leer.zeile(nr, oa.leer(g_w) and not oa.leer(e_w), *felder, muster=("(leer)", "Gruppe"))
            if not ohne_gruppen:
                unter.zeile(nr, untergruppe, *felder,
                            bemerkung="«%s» ist eine nur in E-Gov vorhandene Untergruppe von «%s»."
                                      % (self.text(e_w, eig, False), u.egov.kurz(ziel)) if untergruppe else "")
        if not ohne_gruppen:
            for nr in self.in_egov:
                p = pos[nr]
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                felder = (self.name(eig), "fehlt" if p.gever is None else self.text(g_roh, eig),
                          "" if p.gever is None else self.text(g_w, eig), self.text(e_roh, eig, False),
                          self.text(e_w, eig, False))
                e_tid = tid(e_w)
                egov_inaktiv.zeile(nr, e_tid is not None and e_tid in u.egov.gruppen and not u.egov.aktiv(e_tid), *felder,
                                   bemerkung="Gruppe «%s» (%s) ist in E-Gov inaktiv."
                                             % (u.egov.kurz(e_tid), u.egov.bezeichnung(e_tid))
                                   if (e_tid in u.egov.gruppen and not u.egov.aktiv(e_tid)) else "")
                gever_inaktiv.zeile(nr, e_tid is not None and e_tid in u.gever.gruppen and not u.gever.aktiv(e_tid), *felder,
                                    bemerkung="Gruppe «%s» (%s) ist in GEVER inaktiv."
                                              % (u.gever.kurz(e_tid), u.gever.bezeichnung(e_tid))
                                    if (e_tid in u.gever.gruppen and not u.gever.aktiv(e_tid)) else "")

    # -- F: Vererbung ---------------------------------------------------------------------------
    def _vererbung(self):
        thema = "F  Vererbung («*» geerbt oder ausdrücklich gesetzt)"
        laufnummer = 0
        for spalte in self.e.spalten:
            eig = spalte.eigenschaft
            if eig not in self.g.spalte or eig in ("TransportID", "TopLevelSubjectArea", "ParentSubjectArea"):
                continue
            erbt = [(self.pos[nr].gever.get(eig) == STERN, self.pos[nr].egov.get(eig) == STERN) for nr in self.gemeinsam]
            if not any(a or b for a, b in erbt):
                continue   # in dieser Spalte wird in keinem der beiden Systeme vererbt
            laufnummer += 1
            k = self.neu("F%d" % laufnummer, thema, "%s: Vererbung verschieden gespeichert" % self.name(eig),
                         "Im einen System ist der Wert geerbt («*»), im andern ausdrücklich gesetzt.",
                         "Positionen in beiden Systemen", bezug="Vorgabe 1")
            for nr, (erbt_g, erbt_e) in zip(self.gemeinsam, erbt):
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                if erbt_g != erbt_e:
                    bemerkung = "Wirksamer Wert gleich." if oa.gleich(g_w, e_w) else "Wirksamer Wert verschieden."
                else:
                    bemerkung = "In beiden Systemen geerbt." if erbt_g else "In beiden Systemen ausdrücklich gesetzt."
                k.zeile(nr, erbt_g != erbt_e, self.name(eig), self.text(g_roh, eig), self.text(g_w, eig),
                        self.text(e_roh, eig, False), self.text(e_w, eig, False), bemerkung,
                        muster=("geerbt" if erbt_g else "ausdrücklich", "geerbt" if erbt_e else "ausdrücklich"))

    # -- G: Angaben, die es nur in GEVER gibt -------------------------------------------------------
    def _nur_in_gever(self):
        thema = "G  Angaben, die es nur in GEVER gibt"
        laufnummer = 0
        for spalte in self.g.spalten:
            eig = spalte.eigenschaft
            if eig in self.e.spalte:
                continue
            laufnummer += 1
            k = self.neu("G%d" % laufnummer, thema, "%s: Angabe in GEVER, für die E-Gov keine Spalte hat" % spalte.bezeichnung,
                         "Die Position hat in GEVER (wirksam) einen Wert. E-Gov kann ihn nicht aufnehmen.",
                         "alle Positionen in GEVER", bezug="E4" if eig in ("DeletionModeMethod", "FileMappingDescription") else "")
            for nr in self.in_gever:
                p = self.pos[nr]
                roh, wirksam = p.gever.get(eig), self.g.wirksam(p.gever_tid, eig)
                k.zeile(nr, not oa.leer(wirksam), spalte.bezeichnung, self.text(roh), self.text(wirksam),
                        "Spalte gibt es nicht" if not oa.leer(wirksam) else "", "", muster=(self.text(wirksam)[:40], ""))

    # -- H: Verweise und Listenwerte, die E-Gov nicht kennt ---------------------------------------------
    def _verweise(self):
        thema = "H  Werte aus GEVER, die E-Gov nicht kennt"
        laufnummer = 0
        for spalte in self.e.spalten:
            eig = spalte.eigenschaft
            if eig not in VERWEISE or eig not in self.g.spalte or eig == "LeadingGroup":
                continue
            bekannt = self.e.bekannte_werte(eig)
            unbekannt = [nr for nr in self.in_gever
                         if not oa.leer(self.g.wirksam(self.pos[nr].gever_tid, eig))
                         and self.g.wirksam(self.pos[nr].gever_tid, eig) not in bekannt]
            if not unbekannt:
                continue
            laufnummer += 1
            k = self.neu("H%d" % laufnummer, thema, "%s: GEVER-Wert kommt in E-Gov nicht vor" % self.name(eig),
                         "Der wirksame GEVER-Wert (Verweis oder Listenwert) kommt im E-Gov-Export nirgends vor. Er lässt "
                         "sich nicht übernehmen, solange nicht feststeht, dass E-Gov ihn kennt.", "alle Positionen in GEVER",
                         bezug={"CopyRecipientsAttachmentTemplate": "Vorgabe 6", "DataProtection": "E6"}.get(eig, ""))
            menge = set(unbekannt)
            for nr in self.in_gever:
                p = self.pos[nr]
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                k.zeile(nr, nr in menge, self.name(eig), self.text(g_roh, eig), self.text(g_w, eig),
                        "fehlt" if p.egov is None else self.text(e_roh, eig, False),
                        "" if p.egov is None else self.text(e_w, eig, False), muster=(self.text(g_w, eig), ""))

    # -- I: Auffälligkeiten in den Stammdaten ---------------------------------------------------------------
    def _stammdaten(self):
        g, e, pos = self.g, self.e, self.pos
        thema = "I  Auffälligkeiten in den Stammdaten"
        alle = list(pos)
        eig = "DefaultDeletionBackupYears"
        if eig in g.spalte:
            k = self.neu("I1", thema, "%s: 0 Jahre" % self.name(eig), "Die wirksame Aufbewahrungsfrist beträgt 0 Jahre.",
                         "alle Positionen (GEVER und E-Gov)")
            for nr in alle:
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                null = (g_w == 0 and not isinstance(g_w, bool)) or (e_w == 0 and not isinstance(e_w, bool))
                k.zeile(nr, null, self.name(eig), *self._vier(nr, eig, g_roh, g_w, e_roh, e_w))
        eig = "PublicDisclosureReason"
        if eig in g.spalte:
            k = self.neu("I2", thema, "%s: Einzelbuchstabe statt Begründung" % self.name(eig),
                         "Im Feld steht ein einzelner Buchstabe (N, R, E, B, Z, G, D). Die Buchstaben entsprechen den "
                         "Begründungen der Archivwürdigkeit, nicht einer Begründung zum Öffentlichkeitsstatus.",
                         "alle Positionen (GEVER und E-Gov)", bezug="Analyse, Kapitel 7")
            for nr in alle:
                g_roh, g_w, e_roh, e_w = self.werte(nr, eig)
                buchstabe = any(isinstance(w, str) and len(w.strip()) == 1 for w in (g_w, e_w))
                k.zeile(nr, buchstabe, self.name(eig), *self._vier(nr, eig, g_roh, g_w, e_roh, e_w),
                        muster=("Buchstabe" if isinstance(g_w, str) and len(g_w.strip()) == 1 else "–",
                                "Buchstabe" if isinstance(e_w, str) and len(e_w.strip()) == 1 else "–"))
        if "Name:it" in g.spalte and "Name:fr" in g.spalte:
            k = self.neu("I3", thema, "Bezeichnung:it ist identisch mit Bezeichnung:fr (GEVER)",
                         "Die italienische Bezeichnung ist wortgleich mit der französischen.", "alle Positionen in GEVER",
                         bezug="Analyse, Kapitel 7")
            for nr in self.in_gever:
                p = pos[nr]
                fr, it = p.gever.get("Name:fr"), p.gever.get("Name:it")
                k.zeile(nr, not oa.leer(it) and it == fr, "Bezeichnung:fr / Bezeichnung:it",
                        "fr: %s | it: %s" % (self.text(fr), self.text(it)), "",
                        "" if p.egov is None else "fr: %s | it: %s" % (self.text(p.egov.get("Name:fr")),
                                                                      self.text(p.egov.get("Name:it"))), "",
                        muster=("it = fr", ""))
            k = self.neu("I4", thema, "Bezeichnung fehlt in einer Sprache (GEVER)",
                         "Die deutsche, englische, französische oder italienische Bezeichnung ist leer.",
                         "alle Positionen in GEVER")
            for nr in self.in_gever:
                p = pos[nr]
                fehlend = [s for s in ("de", "en", "fr", "it") if oa.leer(p.gever.get("Name:" + s))]
                k.zeile(nr, bool(fehlend), "Bezeichnung", "leer: %s" % ", ".join(fehlend) if fehlend else "vollständig", "",
                        "" if p.egov is None else "leer: %s" % (", ".join(
                            s for s in ("de", "en", "fr", "it") if oa.leer(p.egov.get("Name:" + s))) or "–"), "")

    def _vier(self, nr, eig, g_roh, g_w, e_roh, e_w):
        p = self.pos[nr]
        return ("fehlt" if p.gever is None else self.text(g_roh, eig), "" if p.gever is None else self.text(g_w, eig),
                "fehlt" if p.egov is None else self.text(e_roh, eig, False), "" if p.egov is None else self.text(e_w, eig, False))

    # -- Oberste Ebene (Ordnungssystem und Standardeinstellung) ------------------------------------------------
    def _wurzel(self):
        """Welche Vorgabewerte liefert die oberste Ebene – und wie viele GEVER-Positionen erben direkt von dort?"""
        g, e = self.g, self.e
        self.wurzel = []
        for spalte in e.spalten:
            eig = spalte.eigenschaft
            if eig not in g.spalte or eig in NICHT_VERGLEICHEN[:6] or eig.startswith("Name:") or eig == "ShortName":
                continue
            direkt = 0
            for tid in g.zeile_von_tid:
                aktuell = tid
                while aktuell is not None and g.zeile_von_tid[aktuell].get(eig) == STERN:
                    aktuell = g.eltern[aktuell]
                if aktuell is None:
                    direkt += 1
            oben_g, oben_e = g.wirksam_oben(eig), e.wirksam_oben(eig)
            self.wurzel.append({
                "eig": eig, "name": self.name(eig),
                "g_hier": g.hierarchie.get(eig) if eig in [s.eigenschaft for s in g.hier_spalten] else None,
                "g_std": g.standard.get(eig), "g_oben": oben_g,
                "e_hier": e.hierarchie.get(eig) if eig in [s.eigenschaft for s in e.hier_spalten] else None,
                "e_std": e.standard.get(eig), "e_oben": oben_e,
                "gleich": oa.gleich(oben_g, oben_e), "direkt": direkt})

    # -- Kennzahlen für die Prüfung der Vorgaben --------------------------------------------------------------------
    def rohkopie(self):
        """Simulation zu Vorgabe 1: Rohwerte («*» inbegriffen) 1:1 aus GEVER, oberste Ebene von E-Gov unverändert.
        Liefert je Spalte die Zahl der GEVER-Positionen, deren wirksamer Wert in E-Gov dann NICHT dem von GEVER
        entspräche (und wie viele davon in E-Gov aktiv sind)."""
        ergebnis = OrderedDict()
        for eintrag in self.wurzel:
            eig = eintrag["eig"]
            if eintrag["gleich"]:
                continue
            falsch = aktiv = 0
            for nr in self.in_gever:
                p = self.pos[nr]
                aktuell = p.gever_tid
                while aktuell is not None and self.g.zeile_von_tid[aktuell].get(eig) == STERN:
                    aktuell = self.g.eltern[aktuell]
                if aktuell is None:      # erbt in GEVER direkt von der obersten Ebene
                    falsch += 1
                    aktiv += 1 if nr in self.aktiv else 0
            ergebnis[eig] = (falsch, aktiv)
        return ergebnis

    def kat(self, nummer):
        return next(k for k in self.kategorien if k.nummer == nummer)

    def kat_von(self, buchstabe, eig):
        """Kategorie eines Buchstabens (C, D, F, H) zu einer Eigenschaft – oder None."""
        name = self.name(eig)
        return next((k for k in self.kategorien if k.nummer.startswith(buchstabe) and k.name.startswith(name + ":")), None)


# =============================================================================
# Excel-Datei
# =============================================================================

def schreibe(b, pfad, zeitpunkt):
    g, e, u = b.g, b.e, b.u
    mappe = oa.Berichtsmappe()
    Zelle, S = oa.Z, oa

    # ---- Lesehilfe ---------------------------------------------------------------------
    mehrheitlich = [k for k in b.kategorien if k.unstimmig and k.mehrheitlich]
    mit = [k for k in b.kategorien if k.unstimmig]
    zeilen = [[Zelle("Unstimmigkeiten zwischen Acta Nova GEVER und Acta Nova E-Gov – Ordnungssystem %s"
                     % (g.hier_kurz or ""), S.S_TITEL)], []]
    zeilen.append([Zelle("Grundlage", S.S_FETT)])
    zeilen.append(["GEVER-Export", "%s – %s, exportiert %s" % (g.name, g.app_titel, g.export_zeit)])
    zeilen.append(["E-Gov-Export", "%s – %s, exportiert %s" % (e.name, e.app_titel, e.export_zeit)])
    zeilen.append(["Gruppen-Exporte", "GEVER: %s | E-Gov: %s" % (u.gever.name, u.egov.name) if u is not None
                   else "nicht angegeben – die Kategorien E3 bis E7 konnten nicht geprüft werden"])
    zeilen.append(["Erzeugt am", zeitpunkt.strftime("%d.%m.%Y %H:%M")])
    zeilen.append(["Werkzeug", "unstimmigkeiten.py Version %s (mit os_abgleich.py Version %s)" % (VERSION, oa.VERSION)])
    zeilen.append(["Herkunft der Zahlen", "Alle Zahlen sind aus den oben genannten Exporten berechnet. Es wurde nichts "
                                          "von Hand eingetragen und nichts in Acta Nova verändert."])
    zeilen.append([])
    zeilen.append([Zelle("Kennzahlen", S.S_FETT)])
    zeilen.append(["Positionen in GEVER / in E-Gov", "%d / %d" % (len(g.positionen), len(e.positionen))])
    zeilen.append(["Positionen in beiden Systemen (Zuordnung über die Positionsnummer)", len(b.gemeinsam)])
    zeilen.append(["In E-Gov aktive Positionen", len(b.aktiv)])
    zeilen.append(["Geprüfte Kategorien", len(b.kategorien)])
    zeilen.append(["davon mit Unstimmigkeiten", len(mit)])
    zeilen.append(["davon mehrheitlich unstimmig (über 50 %)", len(mehrheitlich)])
    zeilen.append([])
    zeilen.append([Zelle("So lesen Sie diese Datei", S.S_FETT)])
    for titel, text in [
        ("Blatt «Prüfung der Vorgaben»", "Ihre neun Punkte: Befund an den Daten, was es braucht, wo die betroffenen "
                                         "Positionen stehen und ob der Punkt im Werkzeug umgesetzt ist."),
        ("Blatt «Kategorien»", "Alle geprüften Kategorien mit der Zahl der unstimmigen Positionen – auch die Kategorien "
                               "ohne Unstimmigkeit, damit sichtbar ist, dass sie geprüft wurden."),
        ("Blatt «Unstimmigkeiten»", "Jede betroffene Ordnungsposition, eine Zeile je Kategorie und Position. Mit dem "
                                    "Filter in der Kopfzeile nach Kategorie oder Position filtern."),
        ("Spalte «Zeilenart»", "«%s»: Die Position ist in dieser Kategorie unstimmig. – Ist mehr als die Hälfte der "
                               "Positionen einer Kategorie unstimmig, stehen dort stattdessen «%s» (bis zu %d Beispiele, "
                               "je häufigstem Muster eines) und alle Positionen mit «%s»."
                               % (Z_UNSTIMMIG, Z_BEISPIEL, MAX_BEISPIELE, Z_STIMMT)),
        ("Rohwert und wirksamer Wert", "Rohwert = was in der Zelle des Exports steht; «* (geerbt)» heisst: Der Wert kommt "
                                       "von der übergeordneten Position. Wirksamer Wert = der Wert, der nach dem Auflösen "
                                       "der Vererbung tatsächlich gilt."),
        ("Blatt «Ordnungssystem-Ebene»", "Die Vorgabewerte der obersten Ebene (Ordnungssystem und Standardeinstellung). "
                                         "Sie entscheiden, was eine Position erbt, wenn die ganze Kette «*» ist."),
        ("Blatt «Gruppen»", "Gruppen, die für die federführende Organisationseinheit von Belang sind – unter anderem "
                            "die Gruppen, die in E-Gov fehlen, mit den Angaben zum Nachbilden."),
    ]:
        zeilen.append([titel, text])
    mappe.blatt("Lesehilfe", zeilen, [58, 120], kopfzeile=False, filter=False)

    # ---- Prüfung der Vorgaben ----------------------------------------------------------------
    mappe.blatt("Prüfung der Vorgaben", pruefung_der_vorgaben(b), [6, 44, 70, 86, 22, 26, 26])

    # ---- Unstimmigkeiten (zuerst aufbauen, damit die Zeilenzahlen bekannt sind) ----------------------
    liste = [["Nr.", "Kategorie", "Zeilenart", "Position", "Titel", "Spalte / Merkmal", "GEVER: Rohwert",
              "GEVER: wirksamer Wert", "E-Gov: Rohwert", "E-Gov: wirksamer Wert", "In E-Gov aktiv", "Führung laut GEVER",
              "Bemerkung"]]
    zeilen_je_kategorie = Counter()

    def anfuegen(k, art, nr, z, bemerkung=None):
        p = b.pos[nr]
        stil = {Z_BEISPIEL: S.S_INFO, Z_STIMMT: S.S_GUT}.get(art, S.S_NORMAL)
        liste.append([k.nummer, k.name, Zelle(art, stil), nr, p.titel, z["merkmal"], z["g_roh"], z["g_wirksam"], z["e_roh"],
                      z["e_wirksam"], oa.ja_nein(p.egov.get("IsActive")) if p.egov is not None else "fehlt in E-Gov",
                      p.fuehrung, z["bemerkung"] if bemerkung is None else bemerkung])
        zeilen_je_kategorie[k.nummer] += 1

    for k in b.kategorien:
        if not k.unstimmig:
            continue
        if k.mehrheitlich:
            for nr, z, anzahl in k.beispiele(b.aktiv):
                anfuegen(k, Z_BEISPIEL, nr, z,
                         "Beispiel: so an %d von %d unstimmigen Positionen. %s" % (anzahl, len(k.unstimmig), z["bemerkung"]))
            for nr, z in k.alle.items():
                if nr not in k.unstimmig:
                    anfuegen(k, Z_STIMMT, nr, z)
        else:
            for nr, z in k.unstimmig.items():
                anfuegen(k, Z_UNSTIMMIG, nr, z)

    # ---- Kategorien ---------------------------------------------------------------------------------
    zeilen = [["Nr.", "Thema", "Kategorie", "Was gilt als unstimmig", "Grundgesamtheit", "Positionen in der Grundgesamtheit",
               "davon unstimmig", "Anteil", "unstimmig und in E-Gov aktiv", "Darstellung im Blatt «Unstimmigkeiten»",
               "Zeilen im Blatt «Unstimmigkeiten»", "Bezug", "Bemerkung"]]
    for nummer, k in enumerate(b.kategorien, start=2):
        stil = S.S_NORMAL if not k.unstimmig else (S.S_WARNUNG if k.mehrheitlich else S.S_INFO)
        zeilen.append([k.nummer, k.thema, k.name, k.regel, k.grundgesamtheit, len(k.alle),
                       Zelle(len(k.unstimmig), stil),
                       oa.Formel("IF(F%d=0,0,G%d/F%d)" % (nummer, nummer, nummer), k.anteil, S.S_PROZENT),
                       sum(1 for nr in k.unstimmig if nr in b.aktiv), k.darstellung(),
                       oa.Formel("COUNTIF(Unstimmigkeiten!$A:$A,A%d)" % nummer, zeilen_je_kategorie[k.nummer]),
                       k.bezug, k.bemerkung])
    mappe.blatt("Kategorien", zeilen, [7, 34, 60, 70, 30, 14, 12, 10, 12, 44, 14, 24, 70], textspalten=(0,))
    mappe.blatt("Unstimmigkeiten", liste, [7, 50, 18, 11, 40, 34, 34, 34, 34, 34, 11, 18, 70], textspalten=(0, 3, 6, 7, 8, 9))

    # ---- Ordnungssystem-Ebene ---------------------------------------------------------------------------
    zeilen = [["Spalte", "GEVER: am Ordnungssystem", "GEVER: Standardeinstellung", "GEVER: wirksame Vorgabe",
               "E-Gov: am Ordnungssystem", "E-Gov: Standardeinstellung", "E-Gov: wirksame Vorgabe", "Vorgabe gleich",
               "GEVER-Positionen, die direkt von oben erben", "Bedeutung, wenn die Rohwerte («*») 1:1 übernommen werden"]]
    for w in b.wurzel:
        if w["gleich"]:
            bedeutung = "Keine: Beide Systeme liefern oben denselben Wert."
        elif w["direkt"] == 0:
            bedeutung = "Keine: In GEVER erbt keine Position direkt von oben."
        else:
            bedeutung = ("%d Positionen erhielten in E-Gov «%s» statt «%s» – ausser der Wert wird in E-Gov ebenfalls am "
                         "Ordnungssystem gesetzt." % (w["direkt"], b.text(w["e_oben"], w["eig"], False),
                                                      b.text(w["g_oben"], w["eig"])))
        zeilen.append([w["name"], b.text(w["g_hier"], w["eig"]), b.text(w["g_std"], w["eig"]), b.text(w["g_oben"], w["eig"]),
                       b.text(w["e_hier"], w["eig"], False), b.text(w["e_std"], w["eig"], False),
                       b.text(w["e_oben"], w["eig"], False),
                       Zelle("Ja" if w["gleich"] else "Nein", S.S_GUT if w["gleich"] else S.S_WARNUNG), w["direkt"], bedeutung])
    mappe.blatt("Ordnungssystem-Ebene", zeilen, [44, 26, 26, 26, 26, 26, 26, 10, 16, 90],
                textspalten=(1, 2, 3, 4, 5, 6))

    # ---- Gruppen ---------------------------------------------------------------------------------------------
    if u is not None:
        im_os_g, im_os_e = OrderedDict(), OrderedDict()
        for nr in b.in_gever:
            wert = g.wirksam(b.pos[nr].gever_tid, "LeadingGroup")
            if not oa.leer(wert):
                im_os_g.setdefault(oa.Export.verweis(wert)[0], []).append(nr)
        for nr in b.in_egov:
            wert = e.wirksam(b.pos[nr].egov_tid, "LeadingGroup")
            if not oa.leer(wert):
                im_os_e.setdefault(oa.Export.verweis(wert)[0], []).append(nr)
        zeilen = [["Befund", "System", "Kurzbezeichnung", "Bezeichnung", "Übergeordnete Gruppe", "Aktiv",
                   "Im Ordnungssystem federführend an (Anzahl Positionen)", "Positionen", "Was zu tun ist"]]

        def gruppenzeile(befund, system, gruppen, tid, positionen, tun, stil=S.S_NORMAL):
            eltern = gruppen.eltern(tid)
            zeilen.append([Zelle(befund, stil), system, gruppen.kurz(tid), gruppen.bezeichnung(tid),
                           gruppen.kurz(eltern) if eltern else "–", oa.ja_nein(gruppen.aktiv(tid)), len(positionen),
                           ", ".join(positionen), tun])

        offen = [tid for tid, eintrag in u.eintraege.items() if eintrag["ziel"] is None]
        for tid in sorted(offen, key=lambda t: (0 if im_os_g.get(t) else 1, u.gever.kurz(t).lower())):
            verwendet = im_os_g.get(tid, [])
            gruppenzeile("GEVER-Gruppe fehlt in E-Gov" + (" – im OS verwendet" if verwendet else ""), "GEVER", u.gever, tid,
                         verwendet,
                         "In E-Gov nachbilden: Kurzbezeichnung UND Bezeichnung genau so übernehmen, Gruppe aktiv setzen. "
                         "Danach die Gruppen neu aus E-Gov exportieren; das Werkzeug ordnet die Gruppe dann selbst zu."
                         if verwendet else "Wird im Ordnungssystem nicht verwendet: kein Handlungsbedarf für den Abgleich.",
                         S.S_WARNUNG if verwendet else S.S_NORMAL)
        for tid, positionen in im_os_e.items():
            if tid in u.egov.gruppen and not u.egov.aktiv(tid):
                gruppenzeile("In E-Gov federführend, dort aber inaktiv", "E-Gov", u.egov, tid, positionen,
                             "In E-Gov bereinigen (andere Gruppe zuweisen oder Position bereinigen).", S.S_WARNUNG)
        for tid, positionen in im_os_e.items():
            if tid in u.egov.gruppen and u.nur_in_egov(tid):
                gruppenzeile("Nur in E-Gov vorhanden und dort federführend", "E-Gov", u.egov, tid, positionen,
                             "Prüfen, ob die Gruppe an diesen Positionen richtig ist (GEVER kann sie nicht nennen).",
                             S.S_INFO)
        for tid, positionen in im_os_e.items():
            if tid in u.gever.gruppen and not u.gever.aktiv(tid):
                gruppenzeile("In E-Gov federführend, in GEVER inaktiv", "GEVER", u.gever, tid, positionen,
                             "In GEVER nicht mehr aktiv. Wo GEVER für die Position eine andere Gruppe nennt, gilt künftig "
                             "diese (Kategorien E2 und E3); Positionen, die es nur in E-Gov gibt, in E-Gov bereinigen.")
        mappe.blatt("Gruppen", zeilen, [44, 9, 26, 44, 24, 8, 16, 50, 90], textspalten=(2, 3, 4, 7))

    mappe.speichern(pfad)
    return zeilen_je_kategorie


def pruefung_der_vorgaben(b):
    """Die neun Vorgaben von BAKOM (22.12.2026), geprüft an den Exporten."""
    g, e, u = b.g, b.e, b.u
    S, Zelle = oa, oa.Z
    kopf = ["Nr.", "Vorgabe", "Befund an den Daten", "Was die Vorgabe voraussetzt oder bewirkt", "Beurteilung",
            "Betroffene Positionen: Kategorie", "Stand im Werkzeug (os_abgleich.py %s)" % oa.VERSION]
    zeilen = [kopf]
    umgesetzt = set(nr for nr, erfuellt in (
        (2, "ValidTo" in oa.AUCH_LEER), (3, oa.SPALTENREGELN.get("ValidFrom") == oa.NUR_NEU),
        (4, oa.SPALTENREGELN.get("MaxSubFileNestingLevelForFile") == oa.TECHNIK),
        (5, oa.SPALTENREGELN.get("ShortName") == oa.NUMMER),
        (6, oa.SPALTENREGELN.get("CopyRecipientsAttachmentTemplate") == oa.IGNORIEREN),
        (7, True), (8, "Prüfvermerk: Gruppe ohne Entsprechung in E-Gov" in oa.PRUEF_ARTEN),
        (9, "Nur in E-Gov: geerbte Werte ändern sich" in oa.PRUEF_ARTEN)) if erfuellt)

    def zeile(nr, vorgabe, befund, wirkung, urteil, kategorien, stil):
        if nr in umgesetzt:
            stand = Zelle("umgesetzt", S.S_GUT)
        else:
            stand = Zelle("offen – wird später geklärt" if nr == 1 else "offen", S.S_WARNUNG)
        zeilen.append([nr, vorgabe, befund, wirkung, Zelle(urteil, stil), kategorien, stand])

    def n(nummer):
        return len(b.kat(nummer).unstimmig)

    def namen(eintraege):
        return ", ".join("«%s»" % w["name"] for w in eintraege)

    # 1 Vererbung
    f_kat = [k for k in b.kategorien if k.nummer.startswith("F")]
    roh = b.rohkopie()
    # Die Vorlagen sind nach Vorgabe 6 ausgenommen und zählen hier nicht mit.
    ungleich = [w for w in b.wurzel if not w["gleich"] and w["direkt"] and "Template" not in w["eig"]]
    folgen = "; ".join("%s: %d Positionen (%d davon in E-Gov aktiv) erhielten «%s» statt «%s»"
                       % (w["name"], roh[w["eig"]][0], roh[w["eig"]][1], b.text(w["e_oben"], w["eig"], False),
                          b.text(w["g_oben"], w["eig"])) for w in ungleich)
    geerbt_leer = []
    for eig in METADATEN + TECHNIK:
        if eig not in g.spalte or eig not in e.spalte:
            continue
        anzahl = sum(1 for nr in b.gemeinsam if b.pos[nr].gever.get(eig) == STERN
                     and oa.leer(g.wirksam(b.pos[nr].gever_tid, eig))
                     and b.pos[nr].egov.get(eig) != STERN and not oa.leer(b.pos[nr].egov.get(eig)))
        if anzahl:
            geerbt_leer.append("%d× %s" % (anzahl, b.name(eig)))
    zeile(1, "Vererbung nicht auflösen, sondern direkt aus GEVER übernehmen.",
          "GEVER vererbt, E-Gov schreibt aus: In %d von %d Spalten mit Vererbung ist sie an mehr als der Hälfte der "
          "Positionen verschieden gespeichert. Die oberste Ebene liefert in E-Gov andere Vorgabewerte als in GEVER bei: %s."
          % (sum(1 for k in f_kat if k.mehrheitlich), len(f_kat), namen(ungleich) or "–"),
          "VORAUSSETZUNG: E-Gov muss oben dieselben Vorgabewerte liefern wie GEVER. Sonst gilt nach einer 1:1-Übernahme: "
          "%s. Abhilfe: diese Werte in E-Gov am Ordnungssystem setzen (Blatt «Ordnungssystem-Ebene»); dann stimmen alle "
          "wirksamen Werte mit GEVER überein. NEBENWIRKUNGEN: (a) Allein wegen der Vererbung ändern sich rund %d Zellen "
          "bestehender Positionen, weil E-Gov heute ausschreibt. (b) Positionen, die es nur in E-Gov gibt, erben neu die "
          "Werte ihrer übergeordneten Position (Kategorie A2). (c) Wo GEVER «leer» erbt, ginge ein ausdrücklicher "
          "E-Gov-Wert verloren%s."
          % (folgen or "keine Abweichung", sum(len(k.unstimmig) for k in f_kat),
             ": " + ", ".join(geerbt_leer) if geerbt_leer else " (kommt nicht vor)"),
          "machbar – aber nur zusammen mit den Vorgabewerten am Ordnungssystem", "F1 bis F%d; A2" % len(f_kat),
          S.S_WARNUNG)

    # 2 Gültig bis
    k = b.kat_von("D", "ValidTo")
    bis = list(k.unstimmig) if k else []
    zeile(2, "«Gültig bis» soll wie in GEVER überall leer sein.",
          "In GEVER ist «Gültig bis» an %d Positionen gesetzt. In E-Gov an %d: %s."
          % (sum(1 for z in g.positionen if not oa.leer(z.get("ValidTo"))), len(bis),
             ", ".join("%s (%s, %s)" % (nr, k.unstimmig[nr]["e_wirksam"], "aktiv" if nr in b.aktiv else "inaktiv")
                       for nr in bis) or "–"),
          "Die Enddaten in E-Gov werden gelöscht. Das verlängert die Gültigkeit, schränkt also nichts ein. Die bisherige "
          "Regel «ein leerer GEVER-Wert löscht nichts» gilt für diese Spalte dann nicht mehr.",
          "machbar", k.nummer if k else "–", S.S_GUT)

    # 3 Gültig von
    k = b.kat_von("D", "ValidFrom")
    neue = [nr for nr in b.in_gever if b.pos[nr].egov is None]
    neue_mit = [nr for nr in neue if not oa.leer(b.pos[nr].gever.get("ValidFrom"))]
    zeile(3, "«Gültig von»: bei bestehenden Positionen nicht überschreiben, bei neuen das Datum aus GEVER übernehmen.",
          "An %d bestehenden Positionen ist «Gültig von» verschieden; sie behalten den E-Gov-Wert. Von den %d neuen "
          "Positionen haben in GEVER nur %d ein «Gültig von» (%s)."
          % (len(k.unstimmig) if k else 0, len(neue), len(neue_mit), ", ".join(neue_mit) or "–"),
          "%d neue Positionen würden ohne «Gültig von» angelegt, weil GEVER keines hat. Falls E-Gov eines verlangt: zuerst "
          "in GEVER nachtragen." % (len(neue) - len(neue_mit)),
          "machbar", "%s; %s" % (k.nummer if k else "–", next((x.nummer for x in b.kategorien
                                                              if x.name.endswith("in GEVER leer")
                                                              and x.name.startswith(b.name("ValidFrom"))), "")), S.S_GUT)

    # 4 Verschachtelungstiefe
    eig = "MaxSubFileNestingLevelForFile"
    w = next((x for x in b.wurzel if x["eig"] == eig), None)
    k = b.kat_von("D", eig)
    zeile(4, "Maximale Dossier-Verschachtelungstiefe aus GEVER übernehmen.",
          "GEVER: «%s» am Ordnungssystem, alle Positionen erben. E-Gov: am Ordnungssystem «%s»."
          % (b.text(w["g_oben"]) if w else "?", b.text(w["e_oben"]) if w else "?"),
          "Das Werkzeug setzt den Wert an den obersten Positionen; alles darunter erbt, auch die Positionen, die es nur "
          "in E-Gov gibt. Ob der Wert stattdessen ans Ordnungssystem gehört, wird mit Vorgabe 1 geklärt. Vor dem Import "
          "prüfen, ob E-Gov bereits tiefer verschachtelte Dossiers hat.",
          "machbar", k.nummer if k else "–", S.S_GUT)

    # 5 Kurzbezeichnung / Trennzeichen
    k_f = b.kat_von("F", "LeadingShortNameSeparator")
    zeile(5, "Kurzbezeichnung und vorangestelltes Trennzeichen aus GEVER übernehmen.",
          "Wirksam verschieden an %d Positionen (%s): Die Nummer ist gleich, nur anders zusammengesetzt. Roh verschieden "
          "gespeichert ist das Trennzeichen an %d Positionen."
          % (n("A4"), ", ".join(b.kat("A4").unstimmig) or "–", len(k_f.unstimmig) if k_f else 0),
          "Die Positionsnummern bleiben gleich. Kurzbezeichnung und Trennzeichen müssen je Position zusammen geändert "
          "werden; das Werkzeug ordnet über die Positionsnummer zu und prüft, dass sie sich nicht verändert.",
          "machbar", "A4; %s" % (k_f.nummer if k_f else "–"), S.S_GUT)

    # 6 Vorlage
    eig = "CopyRecipientsAttachmentTemplate"
    k = b.kat_von("D", eig)
    ausdruecklich = [nr for nr in b.in_egov if eig in e.spalte and b.pos[nr].egov.get(eig) != STERN]
    zeile(6, "Vorlage aus GEVER ignorieren (nicht transportieren).",
          "GEVER verweist oben auf eine Vorlage «Kopieempfänger»; E-Gov hat keine. In E-Gov trägt %s den Wert ausdrücklich "
          "(leer), alle übrigen Positionen erben."
          % (", ".join(ausdruecklich) if ausdruecklich else "keine Position"),
          "Die Vorlagen-Spalten werden nicht transportiert und nicht mehr als Unstimmigkeit gemeldet.",
          "machbar", k.nummer if k else "–", S.S_GUT)

    # 7 fehlende Gruppen
    if u is not None:
        fehlende = OrderedDict()
        for nr, z in b.kat("E3").unstimmig.items():
            fehlende.setdefault(z["g_wirksam"], []).append(nr)
        zeile(7, "Die zwei fehlenden Gruppen werden von Hand nachgebildet; die federführende OE kommt weiterhin aus GEVER.",
              "In E-Gov fehlen: %s. Insgesamt ist die federführende OE an %d bestehenden Positionen verschieden "
              "(%d in E-Gov leer, %d andere Gruppe, %d Gruppe fehlt in E-Gov, %d E-Gov-eigene Untergruppe)."
              % ("; ".join("%s (%s)" % (gruppe, ", ".join(nummern)) for gruppe, nummern in fehlende.items()) or "keine",
                 n("E1") + n("E2") + n("E5") + sum(1 for nr in b.kat("E3").unstimmig if b.pos[nr].egov is not None),
                 n("E1"), n("E2"), sum(1 for nr in b.kat("E3").unstimmig if b.pos[nr].egov is not None), n("E5")),
              "Von Hand angelegte Gruppen erhalten in E-Gov eine eigene TransportID. Das Werkzeug erkennt sie trotzdem, wenn "
              "Kurzbezeichnung UND Bezeichnung genau gleich lauten wie in GEVER und die Gruppe aktiv ist (Angaben im Blatt "
              "«Gruppen»). Danach braucht es einen neuen Gruppen-Export aus E-Gov.",
              "machbar", "E1, E2, E3; Blatt «Gruppen»", S.S_GUT)
        zeile(8, "Hat die GEVER-Gruppe in E-Gov keine Entsprechung oder ist die Entsprechung dort inaktiv: Punkt für die "
                 "Human Review.",
              "Keine Entsprechung: %d Positionen (%s). Entsprechung inaktiv: %d Positionen."
              % (n("E3"), ", ".join(b.kat("E3").unstimmig) or "–", n("E4")),
              "Der E-Gov-Wert bleibt in diesen Fällen stehen. Jede betroffene Position erhält einen Prüfvermerk (wie bei "
              "den E-Gov-eigenen Untergruppen).",
              "machbar", "E3, E4", S.S_GUT)
    else:
        zeile(7, "Die zwei fehlenden Gruppen werden von Hand nachgebildet; die federführende OE kommt weiterhin aus GEVER.",
              "Nicht geprüft: Es wurden keine Gruppen-Exporte angegeben.", "", "nicht geprüft", "–", S.S_GRAU)
        zeile(8, "Hat die GEVER-Gruppe in E-Gov keine Entsprechung oder ist die Entsprechung dort inaktiv: Punkt für die "
                 "Human Review.", "Nicht geprüft: Es wurden keine Gruppen-Exporte angegeben.", "", "nicht geprüft", "–",
              S.S_GRAU)

    # 9 nur in E-Gov
    nur = b.kat("A2").unstimmig
    erbend = sum(1 for nr in nur if any(v == STERN for v in b.pos[nr].egov.values()))
    zeile(9, "Positionen, die es in GEVER so nicht gibt, im Prüfbericht anzeigen und nicht a priori ändern.",
          "%d Positionen gibt es nur in E-Gov (%d davon aktiv: %s). %d davon erben Werte von ihrer übergeordneten "
          "Position. Dazu %d Positionen mit anderer Struktur (%s)."
          % (len(nur), sum(1 for nr in nur if nr in b.aktiv), ", ".join(nr for nr in nur if nr in b.aktiv) or "–",
             erbend, n("A3"), ", ".join(b.kat("A3").unstimmig) or "–"),
          "Die Zeilen dieser Positionen bleiben unverändert. Folge: Ändert sich die übergeordnete Position, ändert sich "
          "bei ihnen der geerbte, wirksame Wert mit. Der Prüfbericht weist jede solche Änderung unter «Bitte prüfen» aus.",
          "machbar", "A2, A3", S.S_GUT)

    # Querschnitt: leerer GEVER-Wert
    leer = []
    for eig in METADATEN + TECHNIK:
        k = b.kat_von("C", eig) or b.kat_von("D", eig)
        if k is None:
            continue
        anzahl = sum(1 for z in k.unstimmig.values() if z["bemerkung"].startswith("GEVER leer"))
        if anzahl:
            leer.append("%d× %s (%s)" % (anzahl, b.name(eig), k.nummer))
    zeile("–", "Offen (aus den Vorgaben 1 und 2): Gilt «wie in GEVER leer» auch für andere Spalten?",
          "GEVER leer, E-Gov hat einen Wert: %s." % (", ".join(leer) or "kommt nicht vor"),
          "Bisher gilt: Ein leerer GEVER-Wert löscht in E-Gov nichts. Für «Gültig bis» hebt Vorgabe 2 das auf. Für die "
          "übrigen Spalten braucht es einen Entscheid – vor allem für die Begründungen der Archivwürdigkeit, die nur in "
          "E-Gov stehen.",
          "Entscheid nötig", "siehe Befund", S.S_WARNUNG)
    return zeilen


# =============================================================================
# Programmablauf
# =============================================================================

def lauf(gever_pfad, egov_pfad, ausgabe, gruppen_gever_pfad=None, gruppen_egov_pfad=None, zeitpunkt=None, melde=print):
    zeitpunkt = zeitpunkt or dt.datetime.now()
    ausgabe = Path(ausgabe)
    ausgabe.mkdir(parents=True, exist_ok=True)
    melde("Lese GEVER-Export:  %s" % gever_pfad)
    gever = oa.Export(gever_pfad)
    melde("Lese E-Gov-Export:  %s" % egov_pfad)
    egov = oa.Export(egov_pfad)
    gruppen_gever = gruppen_egov = None
    if gruppen_gever_pfad or gruppen_egov_pfad:
        if not (gruppen_gever_pfad and gruppen_egov_pfad):
            raise oa.Abbruch("Bitte die Gruppen-Exporte beider Systeme angeben oder keinen.")
        melde("Lese Gruppen GEVER: %s" % gruppen_gever_pfad)
        gruppen_gever = oa.Gruppenexport(gruppen_gever_pfad)
        melde("Lese Gruppen E-Gov: %s" % gruppen_egov_pfad)
        gruppen_egov = oa.Gruppenexport(gruppen_egov_pfad)
    melde("Vergleiche ...")
    bestand = Bestandesaufnahme(gever, egov, gruppen_gever, gruppen_egov)
    pfad = ausgabe / ("Unstimmigkeiten_%s.xlsx" % zeitpunkt.strftime("%Y%m%d_%H%M%S"))
    zeilen = schreibe(bestand, pfad, zeitpunkt)
    return {"bestand": bestand, "datei": pfad, "zeilen": zeilen}


def hauptprogramm(argumente=None):
    parser = argparse.ArgumentParser(
        description="Schreibt eine Excel-Datei mit allen Unstimmigkeiten zwischen dem Ordnungssystem in Acta Nova GEVER "
                    "und in Acta Nova E-Gov, je Kategorie mit jeder betroffenen Position.")
    parser.add_argument("--gever", help="Excel-Export des Ordnungssystems aus Acta Nova GEVER")
    parser.add_argument("--egov", help="Excel-Export des Ordnungssystems aus Acta Nova E-Gov")
    parser.add_argument("--gruppen-gever", help="Export der Gruppen aus Acta Nova GEVER (freiwillig)")
    parser.add_argument("--gruppen-egov", help="Export der Gruppen aus Acta Nova E-Gov (freiwillig)")
    parser.add_argument("--ausgabe", help="Zielordner (Standard: Unterordner «ausgabe»)")
    parser.add_argument("--version", action="version", version="unstimmigkeiten.py " + VERSION)
    args = parser.parse_args(argumente)
    for strom in (sys.stdout, sys.stderr):
        try:
            strom.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    basis = Path(__file__).resolve().parent
    try:
        if args.gever and args.egov:
            pfade = (args.gever, args.egov, args.gruppen_gever, args.gruppen_egov)
        elif args.gever or args.egov:
            raise oa.Abbruch("Bitte entweder beide Dateien (--gever und --egov) angeben oder keine.")
        else:
            gefunden = oa.finde_eingaben(basis / "eingang")
            pfade = (gefunden["gever"], gefunden["egov"], args.gruppen_gever or gefunden["gruppen_gever"],
                     args.gruppen_egov or gefunden["gruppen_egov"])
        ergebnis = lauf(pfade[0], pfade[1], args.ausgabe or (basis / "ausgabe"), pfade[2], pfade[3])
    except oa.Abbruch as fehler:
        print("\nABBRUCH: %s" % fehler, file=sys.stderr)
        return 1
    b = ergebnis["bestand"]
    mit = [k for k in b.kategorien if k.unstimmig]
    print()
    print("Geprüfte Kategorien:             %d" % len(b.kategorien))
    print("davon mit Unstimmigkeiten:       %d (mehrheitlich unstimmig: %d)"
          % (len(mit), sum(1 for k in mit if k.mehrheitlich)))
    print("Zeilen im Blatt Unstimmigkeiten: %d" % sum(ergebnis["zeilen"].values()))
    print()
    print("Datei: %s" % ergebnis["datei"])
    return 0


if __name__ == "__main__":
    sys.exit(hauptprogramm())
