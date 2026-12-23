#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OS-Abgleich: Ordnungssystem aus Acta Nova GEVER nach Acta Nova E-Gov übertragen
================================================================================

Zweck
-----
Das Ordnungssystem (OS) wird in Acta Nova GEVER geführt (Master, synchronisiert
mit StrucTool). Die Fachapplikation Acta Nova E-Gov muss dasselbe OS führen,
aber mit *invertiertem* aktenführendem System:

  * Positionen, die GEVER an E-Gov abgetreten hat (in GEVER «Auswahl möglich =
    Nein» plus Markierung «E-Gov»), sind in E-Gov aktiv und wählbar.
  * Positionen, die GEVER selbst führt, sind in E-Gov inaktiv.
  * Alles Übrige kommt, wo immer E-Gov den Wert aufnehmen kann, aus GEVER:
    die Aktenführungs-Metadaten (Titel, Archivwürdigkeit, Fristen, Datenschutz,
    Klassifizierung, Öffentlichkeitsstatus ...) ebenso wie die technischen
    Einstellungen (Aktenzeichenbildung, Verschachtelungstiefe, Gültigkeit ...)
    und - mit den Gruppen-Exporten - die federführende Organisationseinheit.
  * In E-Gov bleibt nur, was GEVER nicht liefern kann oder gemäss Vorgabe
    BAKOM nicht überschrieben wird: TransportID und übergeordnete Position,
    «Gültig von» bestehender Positionen, die Vorlagen, Verweise auf Objekte,
    die es in E-Gov nicht gibt, und Werte, die eine in E-Gov aktive Position
    einschränken würden (Schutzregel).
  * Positionen, die es nur in E-Gov gibt, bleiben unverändert und werden im
    Prüfbericht ausgewiesen.
  * Widersprechen sich GEVER und der heutige Zustand von E-Gov, wird nichts
    automatisch abgeschaltet: Der Fall kommt auf eine Entscheidliste.

Das Skript liest einen GEVER-Export und einen E-Gov-Export (Transportkanal
«SubjectAreaTransportChannel», Excel) und erzeugt daraus

  1. eine Importdatei für E-Gov (Struktur und TransportIDs des E-Gov-Exports
     bleiben erhalten; alles Unveränderte bleibt bytegenau wie exportiert) und
  2. einen Prüfbericht (Excel) für die Kontrolle durch einen Menschen
     («Human in the loop») inklusive Entscheidliste für Konfliktfälle.

Es werden KEINE Daten in Acta Nova verändert. Der Import der erzeugten Datei
erfolgt bewusst von Hand durch die zuständige Stelle.

Aufruf
------
    python os_abgleich.py --gever GEVER.xlsx --egov EGOV.xlsx
                          [--entscheide Pruefbericht.xlsx] [--ausgabe ORDNER]
                          [--gruppen-gever GRUPPEN.xlsx --gruppen-egov GRUPPEN.xlsx]
                          [--belassen EIGENSCHAFT] [--referenz-erlauben WERT]

Ohne Argumente gestartet sucht das Skript die beiden Exporte (und einen
allfälligen Prüfbericht mit Entscheiden) im Unterordner «eingang» und schreibt
nach «ausgabe».

Dokumentation: siehe Ordner «docs» (Analyse, Lösungsvorschlag, Anleitung).

Voraussetzungen: Python 3.8 oder neuer. Es werden keine Zusatzpakete benötigt.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import posixpath
import re
import sys
import zipfile
from collections import Counter, OrderedDict
from pathlib import Path
from xml.etree import ElementTree as ET

VERSION = "0.4.0 (Prototyp)"

# =============================================================================
# 1. Fachliche Regeln (hier wird festgelegt, WAS das Skript macht)
# =============================================================================

STERN = "*"  # Acta Nova: «Wert wird von der übergeordneten Position geerbt»

# Regelarten für Spalten
SCHLUESSEL = "Schlüssel/Struktur"
INVERTIEREN = "Invertierung"
BEMERKUNG = "Bemerkung"
UEBERNEHMEN = "Übernehmen"            # Aktenführungs-Metadaten
TECHNIK = "Übernehmen (Technik)"      # technische Einstellungen: ebenfalls aus GEVER, wo E-Gov den Wert aufnehmen kann
NUMMER = "Positionsnummer"            # Kurzbezeichnung und vorangestelltes Trennzeichen aus GEVER; die Nummer bleibt gleich
NUR_NEU = "Nur neue Positionen"       # bestehende Positionen behalten den E-Gov-Wert, neue erhalten den GEVER-Wert
IGNORIEREN = "Nicht transportieren"   # bleibt in E-Gov, wie es ist; wird weder übernommen noch gemeldet
BELASSEN = "Belassen"
FEDERFUEHRUNG = "Federführung"   # nur wenn die Gruppen-Exporte beider Systeme vorliegen

# Regel je Eigenschaft. Die Eigenschaft ist der letzte Teil des technischen
# Spaltennamens (zweite Zeile der Spaltenüberschrift im Export), weil sich die
# Namensräume zwischen GEVER und E-Gov unterscheiden
# (z. B. ...Bund.Domain.Mixins... gegenüber ...Bund.Deletion.Domain.Mixins...).
# Grundsatz: Alles kommt aus GEVER, wo E-Gov den Wert aufnehmen kann. Eine Spalte, die hier (noch) nicht
# aufgeführt ist, wird in E-Gov BELASSEN und im Prüfbericht gemeldet, bis ihre Regel festgelegt ist.
SPALTENREGELN = OrderedDict([
    # -- Identität und Struktur: bei bestehenden Positionen bleibt E-Gov unverändert
    ("TransportID", SCHLUESSEL),
    ("TopLevelSubjectArea", SCHLUESSEL),
    ("ParentSubjectArea", SCHLUESSEL),
    # -- Bildung der Positionsnummer: aus GEVER (Vorgabe 5 vom 22.12.2026); die Nummer selbst bleibt gleich
    ("ShortName", NUMMER),
    ("LeadingShortNameSeparator", NUMMER),
    # -- Aktenführendes System: wird berechnet (Invertierung)
    ("IsActive", INVERTIEREN),
    ("CanBeSelected", INVERTIEREN),
    ("Remark", BEMERKUNG),
    # -- Aktenführungs-Metadaten: wirksamer GEVER-Wert wird übernommen
    ("Name:de", UEBERNEHMEN),
    ("Name:en", UEBERNEHMEN),
    ("Name:fr", UEBERNEHMEN),
    ("Name:it", UEBERNEHMEN),
    ("DefaultDeletionModeCH", UEBERNEHMEN),          # Archivwürdigkeit
    ("ArchivalValueReasonOptional", UEBERNEHMEN),    # Beschreibung Methode / Archivwürdigkeit Begründung
    ("DefaultDeletionBackupYears", UEBERNEHMEN),     # Aufbewahrungsfrist (Jahre)
    ("DefaultDeletionDelayYears", UEBERNEHMEN),      # Aussonderungsfrist (Jahre)
    ("RetentionPeriodCategory", UEBERNEHMEN),        # Schutzfristkategorie
    ("PublicDisclosureIntention", UEBERNEHMEN),      # Öffentlichkeitsstatus Zugangsgesuch
    ("PublicDisclosureReason", UEBERNEHMEN),         # Öffentlichkeitsstatus Begründung
    ("DataProtection", UEBERNEHMEN),                 # Datenschutz
    ("ClassificationCategory", UEBERNEHMEN),         # Klassifizierungskategorie
    # -- Technische Einstellungen: ebenfalls der wirksame GEVER-Wert
    ("DelimiterPrefixForFile", TECHNIK),             # Trennzeichen nach Ordnungsposition
    ("DelimiterPrefixForSubFile", TECHNIK),          # Trennzeichen zwischen Subdossiers
    ("ReferenceNumberCreationModeFile", TECHNIK),    # Geschäftszeichenbildung Dossier
    ("MaxSubFileNestingLevelForFile", TECHNIK),      # Maximale Dossier-Verschachtelungstiefe
    ("DefaultHasClosingNote", TECHNIK),              # Standard-Verschlussvermerk
    ("KeepSubjectAreaWhenRecording", TECHNIK),       # Ordnungsposition beim Registrieren behalten
    ("AllowUserFolderEdit", TECHNIK),                # Bearbeitung von Ordnern erlauben
    ("IsDocumentPreviewInitiallyVisible", TECHNIK),  # Dokumentvorschau initial anzeigen
    ("AdditionalComponentClassificationType", TECHNIK),  # Zusatzkomponentenkategorie
    ("IsHidden", TECHNIK),                           # Versteckt (Schutzregel, siehe EINSCHRAENKUNGEN)
    ("Protection", TECHNIK),                         # Schutz
    ("Code", TECHNIK),                               # Code
    ("ValidTo", TECHNIK),                            # Gültig bis: wie in GEVER, auch wenn dort leer (Vorgabe 2)
    # -- Gültig von: bestehende Positionen nicht überschreiben, neue aus GEVER (Vorgabe 3)
    ("ValidFrom", NUR_NEU),
    # -- Vorlagen: nicht transportieren (Vorgabe 6)
    ("CopyRecipientsAttachmentTemplate", IGNORIEREN),   # Vorlage für Anlage «Kopieempfänger»
    ("CoverSheetAttachmentTemplate", IGNORIEREN),       # Vorlage für Deckblatt
    ("AttachedDocumentsAttachmentTemplate", IGNORIEREN),  # Vorlage für Anlage «Auflistung der Anlagen»
    # -- Federführende Organisationseinheit: aus GEVER, sobald die Gruppen-Exporte beider Systeme vorliegen
    #    (dann gilt FEDERFUEHRUNG); ohne Gruppen-Exporte lässt sich die Gruppe nicht prüfen, der E-Gov-Wert bleibt.
    ("LeadingGroup", BELASSEN),
])

# Eigenschaften, deren Werte Verweise/Wertelisten sind. Ein GEVER-Wert wird nur
# geschrieben, wenn er in E-Gov nachweislich vorkommt (sonst könnte der Import
# an einem unbekannten Verweis scheitern). Ausnahmen: --referenz-erlauben.
REFERENZ_EIGENSCHAFTEN = {
    "DefaultDeletionModeCH", "RetentionPeriodCategory", "PublicDisclosureIntention",
    "DataProtection", "ClassificationCategory", "LeadingGroup",
    # technische Einstellungen mit Verweis (Kategorien) oder fester Werteliste
    "AdditionalComponentClassificationType", "ReferenceNumberCreationModeFile", "Protection",
}

# Spalten, bei denen auch ein LEERER GEVER-Wert übernommen wird: Der E-Gov-Wert wird dann gelöscht. Für alle
# übrigen Spalten gilt weiterhin: Ein leerer GEVER-Wert löscht in E-Gov nichts.
AUCH_LEER = {"ValidTo"}

# Spalten, die bestimmen, wie das Aktenzeichen (Geschäftszeichen) eines Dossiers gebildet wird. Auch sie kommen
# aus GEVER (wirksamer Wert, nie der Rohwert «*»). Jede Änderung und jede verbleibende Abweichung wird im
# Prüfbericht ausdrücklich gemeldet.
AKTENZEICHEN_EIGENSCHAFTEN = ["DelimiterPrefixForFile", "DelimiterPrefixForSubFile", "ReferenceNumberCreationModeFile"]

# Schutzregel: Aus GEVER wird nichts übernommen, was eine in E-Gov aktive Position einschränkt. Solche Fälle
# werden gemeldet statt geschrieben (gleicher Grundsatz wie bei «Aktiv»: im Zweifel nichts abschalten).
EINSCHRAENKUNGEN = {
    "IsHidden": "die Position würde in E-Gov versteckt",
    "ValidFrom": "die Gültigkeit würde in E-Gov später beginnen",
    "ValidTo": "die Gültigkeit würde in E-Gov früher enden",
}

# Gründe, weshalb ein GEVER-Wert an einer Position nicht geschrieben wird (Pos.gesperrt)
G_VERWEIS = "Verweis oder Listenwert in E-Gov nicht nachgewiesen"
G_SCHUTZ = "Schutzregel: würde eine in E-Gov aktive Position einschränken"
G_OHNE_GRUPPE = "Gruppe hat in E-Gov keine Entsprechung"
G_GRUPPE_INAKTIV = "Gruppe ist in E-Gov inaktiv"
G_UNTERGRUPPE = "E-Gov-eigene Untergruppe bleibt"
G_LEER = "GEVER leer – E-Gov-Wert bleibt"
G_REGEL = "Spalte bleibt gemäss Regel in E-Gov"
G_NUR_NEU = "Bestehende Position behält den E-Gov-Wert (Vorgabe)"
G_IGNORIERT = "Wird gemäss Vorgabe nicht transportiert"
G_NUMMER = "Positionsnummer nicht angeglichen (siehe Hinweis)"

# Kennzahlen zur federführenden Organisationseinheit im Blatt «Übersicht»: (Zähler, Anzeigetext), in dieser
# Reihenfolge. «Bestehende Position» = gibt es in E-Gov schon; «neue Position» = gibt es dort noch nicht.
FFOE_ZEILEN = [
    ("bereits gleich", "bestehende Position: bereits gleich wie in GEVER"),
    ("übernommen: in E-Gov bisher leer", "bestehende Position: aus GEVER übernommen, das Feld war in E-Gov bisher leer"),
    ("übernommen: in E-Gov bisher andere Gruppe",
     "bestehende Position: aus GEVER übernommen, in E-Gov stand bisher eine andere Gruppe"),
    ("übernommen: neue Position", "neue Position (gibt es in E-Gov noch nicht): mit der Gruppe aus GEVER angelegt"),
    ("nicht übernommen: Gruppe ohne Entsprechung in E-Gov",
     "nicht übernommen: die GEVER-Gruppe hat in E-Gov keine Entsprechung (bestehende und neue Positionen)"),
    ("nicht übernommen: Gruppe in E-Gov inaktiv", "nicht übernommen: die Gruppe ist in E-Gov inaktiv"),
    ("nicht übernommen: E-Gov-eigene Untergruppe bleibt (Prüfvermerk)",
     "nicht übernommen: E-Gov-eigene Untergruppe bleibt (Prüfvermerk)"),
]

# Hinweise, die ein Mensch bei der Prüfung ausdrücklich beurteilen soll («Bitte prüfen»). Alle übrigen
# Hinweise dienen der Kenntnisnahme.
PRUEF_ARTEN = {
    "Prüfvermerk: E-Gov-eigene Untergruppe bleibt",
    "Prüfvermerk: Gruppe ohne Entsprechung in E-Gov",
    "Prüfvermerk: Gruppe in E-Gov inaktiv",
    "Federführung ändert an aktiver E-Gov-Position",
    "Nur in E-Gov: geerbte Werte ändern sich",
    "Struktur verschieden",
    "Positionsnummer nicht angeglichen",
    "Titeländerung an aktiver E-Gov-Position",
    "Einstellung aus GEVER ändert E-Gov",
    "Aktenzeichenbildung ändert sich in E-Gov",
    "Aktenzeichenbildung: neue Position mit abweichendem Wert",
    "Aktenzeichenbildung weicht ab",
    "Schutzregel: Einschränkung nicht übernommen",
    "Referenz nicht nachgewiesen",
    "Hierarchie abweichend",
    "TransportID-Kollision",
    "Position nicht angelegt",
    "Nacharbeit in GEVER",
    "GEVER-Stammdaten prüfen",
    "Nur in E-Gov",
    "Spalte ohne Regel",
    "E-Gov-Export verändert",
    "Entscheid nicht verwendet",
}

# Woran wird erkannt, dass GEVER eine Position an die Fachapplikation abgetreten hat?
# a) Text in «Beschreibung Position» (heutiger Stand der Daten)
MUSTER_HINWEIS_FACHAPP = re.compile(
    r"(fachapplikation|fachanwendung|application|applicazione)\s+«?\s*e[\s\-]?gov\b", re.I)
# b) Spalten, deren Überschrift «Fachanwendung»/«Fachapplikation» enthält, sowie
#    «Standort» (falls GEVER diese Attribute künftig exportiert) mit Wert «E-Gov»
MUSTER_SPALTE_FACHANWENDUNG = re.compile(r"fachanwendung|fachapplikation", re.I)
MUSTER_NAME_FACHAPP = re.compile(r"\be[\s\-]?gov\b", re.I)
ZUSATZ_MARKER_EIGENSCHAFTEN = {"Location"}
# Hinweis in E-Gov «Dossiers werden in GEVER geführt» (wird entfernt, sobald E-Gov führt)
MUSTER_GEVER = re.compile(r"\bGEVER\b")
MUSTER_VERB_GEFUEHRT = re.compile(r"gef(ü|ue)hrt|g[ée]r[ée]s|gestiti", re.I)
# Indiz in «Beschreibung Dossierbildung» (nur Hinweis, keine Markierung)
MUSTER_MIGRIERT = re.compile(r"e[\s\-]?gov\S*\s+migriert", re.I)

# Führung (Soll) einer Position
F_EGOV = "E-Gov führt"
F_GEVER = "GEVER führt"
F_GESPERRT = "in GEVER gesperrt"
F_UNKLAR = "unklar"
F_INAKTIV = "in GEVER inaktiv"
F_STRUKTUR = "Strukturknoten"
F_NUR_EGOV = "nur in E-Gov"

# Entscheide des Menschen (Blatt «Entscheide» im Prüfbericht)
E_EGOV = "E-Gov führt"
E_GEVER = "GEVER führt"
E_BELASSEN = "belassen"
ENTSCHEID_WERTE = [E_EGOV, E_GEVER, E_BELASSEN]

KONFLIKT_TEXT = {
    "K1": "In GEVER wählbar (GEVER führt), in E-Gov aber aktiv – die Position ist heute in beiden Systemen nutzbar.",
    "K2": "In GEVER nicht wählbar, aber ohne Markierung «E-Gov»; in E-Gov aktiv.",
    "K3": "In GEVER als «E-Gov» markiert, aber weiterhin wählbar (Auswahl möglich = Ja).",
    "K4": "Position existiert nur in E-Gov und ist dort aktiv (im GEVER-/StrucTool-OS nicht vorhanden).",
    "K5": "In GEVER inaktiv, in E-Gov aktiv.",
    "K6": "In GEVER Strukturknoten (hat Unterpositionen), in E-Gov aktive Position ohne Unterpositionen.",
}


class Abbruch(Exception):
    """Fachlicher Abbruch mit einer für Anwender verständlichen Meldung."""


# =============================================================================
# 2. Kleine Helfer
# =============================================================================

NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
RE_ZELLREF = re.compile(r"^([A-Z]+)(\d+)$")
RE_GUID = re.compile(r"^[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}$")
RE_STEUERZEICHEN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
RE_VERWEIS = re.compile(
    r"^(?:[#!][^#!]*[#!])?(.*?)(?:#GEV)?:\w*(?:ClassificationType|TenantGroup|SubjectArea|Template|ApplicationContext)$")
EXCEL_NULLDATUM = dt.datetime(1899, 12, 30)


def spalten_buchstabe(index):
    """0 -> 'A', 26 -> 'AA'"""
    text, n = "", index + 1
    while n:
        n, rest = divmod(n - 1, 26)
        text = chr(65 + rest) + text
    return text


def spalten_index(buchstaben):
    """'A' -> 0, 'AA' -> 26"""
    n = 0
    for zeichen in buchstaben:
        n = n * 26 + (ord(zeichen) - 64)
    return n - 1


def leer(wert):
    return wert is None or (isinstance(wert, str) and wert == "")


def gleich(a, b):
    """Wertevergleich: leer == leer, 5 == 5.0, aber True != 1."""
    if leer(a) and leer(b):
        return True
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return float(a) == float(b)
    return a == b


def anzeige(wert):
    """Wert für den Prüfbericht als Text."""
    if wert is None:
        return ""
    if wert is True:
        return "Ja"
    if wert is False:
        return "Nein"
    if isinstance(wert, dt.datetime):
        if wert.time() == dt.time(0, 0):
            return wert.strftime("%d.%m.%Y")
        return wert.strftime("%d.%m.%Y %H:%M")
    if isinstance(wert, float) and wert.is_integer():
        return str(int(wert))
    return str(wert)


def kurz(wert):
    """Lesbare Kurzform (Verweise wie '#Typ#Wert#GEV:Typ' werden auf 'Wert' gekürzt)."""
    if wert == STERN:
        return "* (geerbt)"
    if isinstance(wert, str) and "\n" not in wert:
        treffer = RE_VERWEIS.match(wert)
        if treffer and treffer.group(1):
            return treffer.group(1)
    return anzeige(wert)


def zeilenumbrueche(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")


def xml_text(text):
    text = RE_STEUERZEICHEN.sub("", text)
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def xml_attr(text):
    return xml_text(text).replace('"', "&quot;")


def nummernschluessel(nummer):
    """Sortierschlüssel: lexikografisch entspricht der Baumreihenfolge des OS."""
    return nummer


# =============================================================================
# 3. Excel-Dateien lesen (nur Standardbibliothek)
# =============================================================================

def _si_text(element):
    """Text eines <si>/<is>-Elements (einfacher Text oder Rich-Text-Läufe)."""
    teile = []
    for kind in element:
        name = kind.tag.rsplit("}", 1)[-1]
        if name == "t":
            teile.append(kind.text or "")
        elif name == "r":
            for enkel in kind:
                if enkel.tag.rsplit("}", 1)[-1] == "t":
                    teile.append(enkel.text or "")
    text = "".join(teile)
    text = re.sub(r"_x([0-9A-Fa-f]{4})_", lambda m: chr(int(m.group(1), 16)), text)
    return zeilenumbrueche(text)


def _ist_datumsformat(numfmt_id, eigene_formate):
    if numfmt_id in eigene_formate:
        code = eigene_formate[numfmt_id]
        code = re.sub(r'"[^"]*"', "", code)
        code = re.sub(r"\[[^\]]*\]", "", code)
        code = re.sub(r"\\.", "", code)
        return bool(re.search(r"[dmyhs]", code, re.I)) and "general" not in code.lower()
    return 14 <= numfmt_id <= 22 or 27 <= numfmt_id <= 36 or 45 <= numfmt_id <= 47 or 50 <= numfmt_id <= 58


class Arbeitsmappe:
    """Eine .xlsx-Datei: alle Paketteile als Bytes plus gelesene Zellwerte."""

    def __init__(self, pfad):
        self.pfad = Path(pfad)
        try:
            with zipfile.ZipFile(self.pfad) as paket:
                self.infos = paket.infolist()
                self.teile = OrderedDict((info.filename, paket.read(info.filename)) for info in self.infos)
        except FileNotFoundError:
            raise Abbruch("Die Datei «%s» wurde nicht gefunden." % self.pfad)
        except (zipfile.BadZipFile, OSError) as fehler:
            raise Abbruch("Die Datei «%s» ist keine lesbare Excel-Datei (.xlsx): %s" % (self.pfad.name, fehler))
        self._cache = {}
        self.formeln = 0   # Anzahl gelesener Formelzellen (ein unveränderter Acta-Nova-Export enthält keine)
        self._lese_struktur()

    # -- Paketstruktur -------------------------------------------------------
    def _xml(self, teil):
        try:
            return ET.fromstring(self.teile[teil])
        except KeyError:
            raise Abbruch("In «%s» fehlt der Teil «%s» – ist das eine Excel-Arbeitsmappe?" % (self.pfad.name, teil))
        except ET.ParseError as fehler:
            raise Abbruch("«%s»: Teil «%s» ist kein gültiges XML (%s)." % (self.pfad.name, teil, fehler))

    @staticmethod
    def _ziel(basis_teil, ziel):
        if ziel.startswith("/"):
            return ziel[1:]
        return posixpath.normpath(posixpath.join(posixpath.dirname(basis_teil), ziel))

    def _beziehungen(self, teil):
        rels = posixpath.join(posixpath.dirname(teil), "_rels", posixpath.basename(teil) + ".rels")
        ergebnis = []
        if rels in self.teile:
            for rel in self._xml(rels):
                ergebnis.append((rel.get("Id"), rel.get("Type") or "", self._ziel(teil, rel.get("Target") or "")))
        return ergebnis

    def _lese_struktur(self):
        self.wb_teil = "xl/workbook.xml"
        if "_rels/.rels" in self.teile:
            for rel in self._xml("_rels/.rels"):
                if (rel.get("Type") or "").endswith("/officeDocument"):
                    self.wb_teil = self._ziel("", rel.get("Target") or "")
        wurzel = self._xml(self.wb_teil)
        if wurzel.tag != "{%s}workbook" % NS_MAIN:
            raise Abbruch("«%s» hat ein nicht unterstütztes Excel-Format (bitte als normale .xlsx-Datei speichern)."
                          % self.pfad.name)
        ns = "{%s}" % NS_MAIN
        beziehungen = self._beziehungen(self.wb_teil)
        ziel_von_id = dict((rid, ziel) for rid, _typ, ziel in beziehungen)
        self.sst_teil = next((z for _i, t, z in beziehungen if t.endswith("/sharedStrings")), None)
        self.stil_teil = next((z for _i, t, z in beziehungen if t.endswith("/styles")), None)
        eigenschaften = wurzel.find(ns + "workbookPr")
        self.date1904 = eigenschaften is not None and eigenschaften.get("date1904") in ("1", "true")
        self.blaetter = []  # (Name, Teil)
        for blatt in wurzel.find(ns + "sheets"):
            self.blaetter.append((blatt.get("name"), ziel_von_id.get(blatt.get("{%s}id" % NS_REL))))
        # gemeinsame Zeichenketten
        self.sst = []
        if self.sst_teil and self.sst_teil in self.teile:
            for si in self._xml(self.sst_teil):
                if si.tag == ns + "si":
                    self.sst.append(_si_text(si))
        # Datumsformate
        self.datumsstile = set()
        self.xf_numfmt = []
        if self.stil_teil and self.stil_teil in self.teile:
            stile = self._xml(self.stil_teil)
            eigene = {}
            numfmts = stile.find(ns + "numFmts")
            if numfmts is not None:
                for nf in numfmts:
                    try:
                        eigene[int(nf.get("numFmtId"))] = nf.get("formatCode") or ""
                    except (TypeError, ValueError):
                        pass
            xfs = stile.find(ns + "cellXfs")
            if xfs is not None:
                for index, xf in enumerate(xfs):
                    numfmt = int(xf.get("numFmtId") or 0)
                    self.xf_numfmt.append(numfmt)
                    if _ist_datumsformat(numfmt, eigene):
                        self.datumsstile.add(index)

    # -- Zellwerte -----------------------------------------------------------
    def blattnamen(self):
        return [name for name, _teil in self.blaetter]

    def teil_von_blatt(self, name):
        for blattname, teil in self.blaetter:
            if blattname == name:
                return teil
        raise Abbruch("In «%s» fehlt das Arbeitsblatt «%s»." % (self.pfad.name, name))

    def _zellwert(self, zelle, ns):
        typ = zelle.get("t")
        v = zelle.find(ns + "v")
        text = v.text if v is not None else None
        if zelle.find(ns + "f") is not None:
            self.formeln += 1
            if text is None:
                raise Abbruch("«%s», Zelle %s enthält eine Formel ohne berechneten Wert. Bitte den Export unverändert "
                              "verwenden, so wie er aus Acta Nova heruntergeladen wurde." % (self.pfad.name, zelle.get("r")))
        if typ == "s":
            if text is None:
                return None
            wert = self.sst[int(text)]
            return wert if wert != "" else None
        if typ == "inlineStr":
            inline = zelle.find(ns + "is")
            wert = _si_text(inline) if inline is not None else None
            return wert if wert else None
        if typ == "b":
            return None if text is None else text.strip() in ("1", "true")
        if typ in ("str", "e"):
            return zeilenumbrueche(text) if text else None
        if text is None or text.strip() == "":
            return None
        if typ == "d":
            try:
                return dt.datetime.fromisoformat(text.strip().rstrip("Z"))
            except ValueError:
                return text
        try:
            stil = int(zelle.get("s") or 0)
        except ValueError:
            stil = 0
        try:
            if stil in self.datumsstile:
                tage = float(text)
                if self.date1904:
                    tage += 1462
                return EXCEL_NULLDATUM + dt.timedelta(days=tage)
            if re.match(r"^-?\d+$", text.strip()):
                return int(text)
            zahl = float(text)
            return int(zahl) if zahl.is_integer() and abs(zahl) < 1e15 else zahl
        except ValueError:
            return text

    def zellen(self, blattname):
        """dict: Zeilennummer (ab 1) -> dict: Spaltenindex (ab 0) -> Wert (nur gefüllte Zellen)."""
        if blattname in self._cache:
            return self._cache[blattname]
        teil = self.teil_von_blatt(blattname)
        wurzel = self._xml(teil)
        ns = "{%s}" % NS_MAIN
        daten = OrderedDict()
        blattdaten = wurzel.find(ns + "sheetData")
        zeilennr = 0
        if blattdaten is not None:
            for zeile in blattdaten.findall(ns + "row"):
                zeilennr = int(zeile.get("r")) if zeile.get("r") else zeilennr + 1
                spalte = -1
                for zelle in zeile.findall(ns + "c"):
                    ref = RE_ZELLREF.match(zelle.get("r") or "")
                    spalte = spalten_index(ref.group(1)) if ref else spalte + 1
                    wert = self._zellwert(zelle, ns)
                    if wert is not None:
                        daten.setdefault(zeilennr, {})[spalte] = wert
        self._cache[blattname] = daten
        return daten

    def matrix(self, blattname):
        """Liste von Zeilen (Index 0 = Zeile 1), jede Zeile als Liste gleicher Länge."""
        daten = self.zellen(blattname)
        if not daten:
            return []
        breite = max(max(z) for z in daten.values() if z) + 1
        hoehe = max(daten)
        return [[daten.get(nr, {}).get(sp) for sp in range(breite)] for nr in range(1, hoehe + 1)]


# =============================================================================
# 4. Ein Acta-Nova-Export des Ordnungssystems
# =============================================================================

def lese_inhalt(mappe):
    """Liest das Blatt «Inhalt» eines Transportkanal-Exports.

    Liefert (Kanal-Eigenschaften, Zuordnung Alias -> Arbeitsblattname, technischer Bezeichner des Kanals).
    Die Auswertung ist sprachunabhängig: Sie stützt sich auf den Aufbau, nicht auf die Beschriftungen.
    """
    namen = mappe.blattnamen()
    if not namen:
        raise Abbruch("«%s» enthält keine Arbeitsblätter." % mappe.pfad.name)
    zeilen = mappe.matrix(namen[0])
    kanal, alias, bezeichner, json_zeile = {}, OrderedDict(), "", None
    for index, zeile in enumerate(zeilen):
        zelle = zeile[1] if len(zeile) > 1 else None
        if not isinstance(zelle, str):
            continue
        if re.match(r"^\w+TransportChannel$", zelle.strip()):
            bezeichner = zelle.strip()
        if zelle.lstrip().startswith("{"):
            try:
                kanal = json.loads(zelle)
                json_zeile = index
                break
            except ValueError:
                pass
    for zeile in zeilen[(json_zeile + 1) if json_zeile is not None else 0:]:
        a = zeile[0] if len(zeile) > 0 else None
        b = zeile[1] if len(zeile) > 1 else None
        c = zeile[2] if len(zeile) > 2 else None
        if isinstance(a, str) and isinstance(b, str) and RE_GUID.match(b.strip()):
            alias[a.strip()] = c.strip() if isinstance(c, str) and c.strip() else None
    return kanal, alias, bezeichner


class Spalte:
    def __init__(self, index, kopf):
        self.index = index
        self.buchstabe = spalten_buchstabe(index)
        kopf = zeilenumbrueche(str(kopf)).strip()
        erste, _trenner, zweite = kopf.partition("\n")
        self.bezeichnung = erste.strip()
        self.technisch = (zweite.strip() or erste.strip())
        self.eigenschaft = self.technisch.rsplit(".", 1)[-1]

    def __repr__(self):
        return "<Spalte %s %s>" % (self.buchstabe, self.eigenschaft)


class Export:
    """Ein Excel-Export des Transportkanals «SubjectAreaTransportChannel»."""

    PFLICHT = ["TransportID", "ParentSubjectArea", "TopLevelSubjectArea", "ShortName",
               "LeadingShortNameSeparator", "IsActive", "CanBeSelected", "Remark", "Name:de"]

    def __init__(self, pfad):
        self.mappe = Arbeitsmappe(pfad)
        self.name = self.mappe.pfad.name
        self._lese_inhalt()
        self._lese_positionen()
        self._lese_hierarchie()
        self._baue_baum()

    # -- Blatt «Inhalt» ------------------------------------------------------
    def _lese_inhalt(self):
        namen = self.mappe.blattnamen()
        self.kanal, self.alias, self.kanal_bezeichner = lese_inhalt(self.mappe)
        if self.kanal_bezeichner and self.kanal_bezeichner != "SubjectAreaTransportChannel":
            raise Abbruch("«%s» ist kein Export des Ordnungssystems (Transportkanal «%s»)."
                          % (self.name, self.kanal_bezeichner))
        self.app_titel = str(self.kanal.get("AppTitle") or "")
        self.export_zeit = str(self.kanal.get("ExportDateTime") or "")
        self.export_name = str(self.kanal.get("Name") or "")
        self.ist_egov = bool(re.search(r"e-?gov", self.app_titel, re.I))

        def blatt(alias, ersatz_index):
            name = self.alias.get(alias)
            if name and name in namen:
                return name
            return namen[ersatz_index] if len(namen) > ersatz_index else None

        self.blatt_positionen = blatt("SubjectArea", 1)
        self.blatt_hierarchie = blatt("TopLevelSubjectArea", 2)
        self.blatt_standard = blatt("DefaultSubjectArea", 3)
        if not self.blatt_positionen:
            raise Abbruch("«%s» sieht nicht wie ein Export des Ordnungssystems aus "
                          "(Arbeitsblatt «Ordnungsposition» fehlt)." % self.name)

    # -- Tabellenblätter -----------------------------------------------------
    def _lese_tabelle(self, blattname):
        zeilen = self.mappe.zellen(blattname)
        kopf = zeilen.get(1, {})
        if not kopf:
            raise Abbruch("«%s», Blatt «%s»: Die Kopfzeile fehlt." % (self.name, blattname))
        spalten = [Spalte(index, kopf[index]) for index in sorted(kopf)]
        doppelt = [e for e, n in Counter(s.eigenschaft for s in spalten).items() if n > 1]
        if doppelt:
            raise Abbruch("«%s», Blatt «%s»: Spaltennamen sind nicht eindeutig: %s"
                          % (self.name, blattname, ", ".join(doppelt)))
        eintraege = []
        for nr in sorted(zeilen):
            if nr == 1 or not zeilen[nr]:
                continue
            eintrag = dict((s.eigenschaft, zeilen[nr].get(s.index)) for s in spalten)
            eintrag["_zeile"] = nr
            eintraege.append(eintrag)
        return spalten, eintraege

    def _lese_positionen(self):
        self.spalten, self.positionen = self._lese_tabelle(self.blatt_positionen)
        self.spalte = dict((s.eigenschaft, s) for s in self.spalten)
        fehlend = [e for e in self.PFLICHT if e not in self.spalte]
        if fehlend:
            raise Abbruch("«%s»: Im Blatt «%s» fehlen erwartete Spalten: %s. Ist das ein Export des "
                          "Ordnungssystems (Transportkanal SubjectAreaTransportChannel)?"
                          % (self.name, self.blatt_positionen, ", ".join(fehlend)))
        if not self.positionen:
            raise Abbruch("«%s»: Das Blatt «%s» enthält keine Positionen." % (self.name, self.blatt_positionen))
        for pos in self.positionen:
            if leer(pos.get("TransportID")):
                raise Abbruch("«%s», Zeile %d: TransportID fehlt." % (self.name, pos["_zeile"]))
            pos["TransportID"] = str(pos["TransportID"])
            for eig in ("IsActive", "CanBeSelected"):
                if not isinstance(pos.get(eig), bool):
                    raise Abbruch("«%s», Zeile %d: Die Spalte «%s» enthält keinen Ja/Nein-Wert (gefunden: «%s»). "
                                  "Bitte den Export unverändert verwenden." % (self.name, pos["_zeile"],
                                                                                self.spalte[eig].bezeichnung, anzeige(pos.get(eig))))
        self.zeile_von_tid = OrderedDict()
        for pos in self.positionen:
            if pos["TransportID"] in self.zeile_von_tid:
                raise Abbruch("«%s»: TransportID «%s» kommt mehrfach vor." % (self.name, pos["TransportID"]))
            self.zeile_von_tid[pos["TransportID"]] = pos

    def _lese_hierarchie(self):
        self.hierarchie = {}
        self.hier_spalten = []
        self.standard = {}
        self.std_spalten = []
        if self.blatt_hierarchie:
            self.hier_spalten, zeilen = self._lese_tabelle(self.blatt_hierarchie)
            if len(zeilen) != 1:
                raise Abbruch("«%s»: Das Blatt «%s» muss genau eine Ordnungspositionshierarchie enthalten "
                              "(gefunden: %d). Bitte nur das eine Ordnungssystem exportieren."
                              % (self.name, self.blatt_hierarchie, len(zeilen)))
            self.hierarchie = zeilen[0]
        if self.blatt_standard:
            self.std_spalten, zeilen = self._lese_tabelle(self.blatt_standard)
            ziel = str(self.hierarchie.get("ParentSubjectArea") or "").rpartition(":")[0]
            for zeile in zeilen:
                if str(zeile.get("TransportID")) == ziel or len(zeilen) == 1:
                    self.standard = zeile
                    break
        self.hier_id = str(self.hierarchie.get("TransportID") or "")
        self.hier_kurz = str(self.hierarchie.get("ShortName") or "")

    def abweichungen_vom_original(self):
        """Indizien, dass die Datei nach dem Export in einer Office-Anwendung gespeichert wurde."""
        gruende = []
        teil = self.mappe.teil_von_blatt(self.blatt_positionen)
        anfang = self.mappe.teile[teil][:400].decode("utf-8", "replace")
        if "<x:worksheet" not in anfang:
            gruende.append("anderer innerer Aufbau als ein Acta-Nova-Export")
        if not any(name.endswith(".psmdcp") for name in self.mappe.teile):
            gruende.append("Dateieigenschaften fehlen")
        if self.mappe.formeln:
            gruende.append("%d Zellen enthalten Formeln" % self.mappe.formeln)
        return gruende

    # -- Baum, Positionsnummern, Vererbung ------------------------------------
    @staticmethod
    def verweis(wert):
        """'<TransportID>:<Alias>' -> (TransportID, Alias)"""
        tid, _trenner, alias = str(wert or "").rpartition(":")
        return tid, alias

    def _baue_baum(self):
        self.eltern = {}
        self.kinder = dict((tid, []) for tid in self.zeile_von_tid)
        alias_zaehler = Counter()
        for tid, pos in self.zeile_von_tid.items():
            eltern_tid, alias = self.verweis(pos.get("ParentSubjectArea"))
            if eltern_tid in self.zeile_von_tid and alias != "TopLevelSubjectArea":
                self.eltern[tid] = eltern_tid
                self.kinder[eltern_tid].append(tid)
                alias_zaehler[alias] += 1
            elif alias == "TopLevelSubjectArea" or eltern_tid == self.hier_id:
                self.eltern[tid] = None
            else:
                raise Abbruch("«%s», Zeile %d: Die übergeordnete Position «%s» ist im Export nicht enthalten. "
                              "Bitte das Ordnungssystem vollständig exportieren."
                              % (self.name, pos["_zeile"], pos.get("ParentSubjectArea")))
        self.alias_position = alias_zaehler.most_common(1)[0][0] if alias_zaehler else "SubjectArea"
        self._wirksam = {}
        self.tiefe = {}
        self.nummer = {}
        for tid in self.zeile_von_tid:
            self._berechne_nummer(tid, set())
        self.tid_von_nummer = {}
        for tid, nummer in self.nummer.items():
            if nummer in self.tid_von_nummer:
                raise Abbruch("«%s»: Die Positionsnummer «%s» kommt mehrfach vor (TransportID «%s» und «%s»)."
                              % (self.name, nummer, self.tid_von_nummer[nummer], tid))
            self.tid_von_nummer[nummer] = tid

    def _berechne_nummer(self, tid, unterwegs):
        if tid in self.nummer:
            return self.nummer[tid]
        if tid in unterwegs:
            raise Abbruch("«%s»: Die Hierarchie enthält einen Zirkelbezug bei TransportID «%s»." % (self.name, tid))
        unterwegs.add(tid)
        pos = self.zeile_von_tid[tid]
        kurzname = anzeige(pos.get("ShortName"))
        eltern = self.eltern[tid]
        if eltern is None:
            self.tiefe[tid] = 0
            self.nummer[tid] = kurzname
        else:
            oben = self._berechne_nummer(eltern, unterwegs)
            trenner = self.wirksam(tid, "LeadingShortNameSeparator")
            self.tiefe[tid] = self.tiefe[eltern] + 1
            self.nummer[tid] = oben + (anzeige(trenner) if not leer(trenner) else "") + kurzname
        unterwegs.discard(tid)
        return self.nummer[tid]

    def wirksam_oben(self, eigenschaft):
        """Wert, den eine Position der obersten Ebene erbt (Hierarchie, sonst Standardeinstellung)."""
        wert = self.hierarchie.get(eigenschaft, STERN) if self.hierarchie else STERN
        if wert == STERN:
            wert = self.standard.get(eigenschaft) if self.standard else None
            if wert == STERN:
                wert = None
        return wert

    def wirksam(self, tid, eigenschaft):
        """Wirksamer Wert einer Eigenschaft (löst '*' = geerbt über die Hierarchie auf)."""
        schluessel = (tid, eigenschaft)
        if schluessel in self._wirksam:
            return self._wirksam[schluessel]
        kette = []
        aktuell = tid
        wert = None
        while True:
            if (aktuell, eigenschaft) in self._wirksam:
                wert = self._wirksam[(aktuell, eigenschaft)]
                break
            kette.append(aktuell)
            wert = self.zeile_von_tid[aktuell].get(eigenschaft)
            if wert != STERN:
                break
            aktuell = self.eltern[aktuell]
            if aktuell is None:
                wert = self.wirksam_oben(eigenschaft)
                break
            if len(kette) > 1000:
                raise Abbruch("«%s»: Zirkelbezug in der Hierarchie." % self.name)
        for element in kette:
            self._wirksam[(element, eigenschaft)] = wert
        return wert

    def bekannte_werte(self, eigenschaft):
        """Alle Werte, die in diesem Export für eine Eigenschaft vorkommen (ohne '*' und leer)."""
        werte = set()
        for quelle in (self.positionen, [self.hierarchie], [self.standard]):
            for zeile in quelle:
                wert = zeile.get(eigenschaft) if zeile else None
                if not leer(wert) and wert != STERN:
                    werte.add(wert)
        return werte


# =============================================================================
# 4b. Gruppen (Organisationseinheiten) und ihre Übersetzung GEVER -> E-Gov
# =============================================================================

class Gruppenexport:
    """Export des Transportkanals «GroupTransportChannel» (Gruppen / Organisationseinheiten).

    Gelesen wird ausschliesslich das Blatt der Gruppen. Das Blatt «Rolle» (wer gehört zu welcher Gruppe) wird
    nie ausgewertet; von den Gruppen selbst werden nur Kennung, Bezeichnung, übergeordnete Gruppe und
    Aktiv-Zustand behalten.
    """

    PFLICHT = ["TransportID", "Parent", "IsActive", "MultilingualName:de", "MultilingualShortName:de"]

    def __init__(self, pfad):
        self.mappe = Arbeitsmappe(pfad)
        self.name = self.mappe.pfad.name
        self.kanal, alias, self.kanal_bezeichner = lese_inhalt(self.mappe)
        blatt = alias.get("Group")
        if self.kanal_bezeichner != "GroupTransportChannel" or not blatt or blatt not in self.mappe.blattnamen():
            raise Abbruch("«%s» ist kein Export der Gruppen (Transportkanal GroupTransportChannel)." % self.name)
        self.app_titel = str(self.kanal.get("AppTitle") or "")
        self.export_zeit = str(self.kanal.get("ExportDateTime") or "")
        self.ist_egov = bool(re.search(r"e-?gov", self.app_titel, re.I))
        zellen = self.mappe.zellen(blatt)
        kopf = zellen.get(1, {})
        spalten = [Spalte(index, kopf[index]) for index in sorted(kopf)]
        vorhanden = set(spalte.eigenschaft for spalte in spalten)
        fehlend = [eig for eig in self.PFLICHT if eig not in vorhanden]
        if fehlend:
            raise Abbruch("«%s»: Im Blatt «%s» fehlen erwartete Spalten: %s." % (self.name, blatt, ", ".join(fehlend)))
        self.gruppen = OrderedDict()   # TransportID -> dict
        for nr in sorted(zellen):
            if nr == 1 or not zellen[nr]:
                continue
            eintrag = dict((spalte.eigenschaft, zellen[nr].get(spalte.index)) for spalte in spalten
                           if spalte.eigenschaft in self.PFLICHT)
            if leer(eintrag.get("TransportID")):
                continue
            tid = str(eintrag["TransportID"])
            if tid in self.gruppen:
                raise Abbruch("«%s»: Gruppen-TransportID «%s» kommt mehrfach vor." % (self.name, tid))
            self.gruppen[tid] = eintrag
        if not self.gruppen:
            raise Abbruch("«%s»: Das Blatt «%s» enthält keine Gruppen." % (self.name, blatt))

    def kurz(self, tid):
        """Kurzbezeichnung der Gruppe (ersatzweise die TransportID)."""
        gruppe = self.gruppen.get(tid)
        return (anzeige(gruppe.get("MultilingualShortName:de")) or tid) if gruppe else tid

    def bezeichnung(self, tid):
        gruppe = self.gruppen.get(tid)
        return anzeige(gruppe.get("MultilingualName:de")) if gruppe else ""

    def aktiv(self, tid):
        gruppe = self.gruppen.get(tid)
        return bool(gruppe) and gruppe.get("IsActive") is not False

    def eltern(self, tid):
        gruppe = self.gruppen.get(tid)
        oben = Export.verweis(gruppe.get("Parent"))[0] if gruppe and not leer(gruppe.get("Parent")) else ""
        return oben or None

    def vorfahren(self, tid):
        """Übergeordnete Gruppen von unten nach oben."""
        kette = []
        oben = self.eltern(tid)
        while oben and oben not in kette:
            kette.append(oben)
            oben = self.eltern(oben)
        return kette


class Gruppenuebersetzung:
    """«Übersetzungsbibliothek»: Welche E-Gov-Gruppe entspricht einer GEVER-Gruppe?

    Automatisch zugeordnet wird,
      1. wenn die Gruppe in E-Gov dieselbe TransportID hat;
      2. sonst, wenn genau eine nur in E-Gov vorhandene Gruppe dieselbe Kurzbezeichnung UND Bezeichnung trägt.
    Alles andere bleibt offen, bis ein Mensch die Entsprechung im Blatt «Gruppen» des Prüfberichts einträgt.
    """

    GLEICHE_ID = "gleiche TransportID"
    GLEICHER_NAME = "gleiche Kurzbezeichnung und Bezeichnung"
    VON_HAND = "von Hand zugeordnet"
    KEINE = "keine Entsprechung"

    def __init__(self, gever, egov, von_hand=None):
        self.gever, self.egov = gever, egov
        self.eintraege = OrderedDict()   # GEVER-TransportID -> {ziel, art, vorschlag, eingabe}

        def schluessel(export, tid):
            return (export.kurz(tid).strip().lower(), export.bezeichnung(tid).strip().lower())

        nach_name = {}
        for tid in egov.gruppen:
            if tid not in gever.gruppen:
                nach_name.setdefault(schluessel(egov, tid), []).append(tid)
        for tid in gever.gruppen:
            ziel, art = None, self.KEINE
            if tid in egov.gruppen:
                ziel, art = tid, self.GLEICHE_ID
            else:
                kandidaten = nach_name.get(schluessel(gever, tid), [])
                if len(kandidaten) == 1 and not leer(gever.gruppen[tid].get("MultilingualShortName:de")):
                    ziel, art = kandidaten[0], self.GLEICHER_NAME
            self.eintraege[tid] = {"ziel": ziel, "art": art, "vorschlag": None, "eingabe": ""}
        fehler = []
        for tid, text in (von_hand or {}).items():
            text = anzeige(text).strip()
            if not text:
                continue
            if tid not in self.eintraege:
                fehler.append("GEVER-Gruppe «%s» gibt es im Gruppen-Export nicht (mehr)." % tid)
                continue
            ziel = self.finde_egov(text)
            if ziel is None:
                fehler.append("«%s» (für GEVER-Gruppe %s) ist weder Kurzbezeichnung noch TransportID einer E-Gov-Gruppe."
                              % (text, gever.kurz(tid)))
                continue
            self.eintraege[tid].update(ziel=ziel, art=self.VON_HAND, eingabe=text)
        if fehler:
            raise Abbruch("Im Blatt «Gruppen» sind von Hand eingetragene Zuordnungen fehlerhaft:\n  - %s"
                          % "\n  - ".join(fehler))
        for tid, eintrag in self.eintraege.items():
            if eintrag["ziel"] is None:   # Vorschlag: nächste übergeordnete GEVER-Gruppe, die E-Gov kennt
                for oben in gever.vorfahren(tid):
                    if self.eintraege.get(oben, {}).get("ziel"):
                        eintrag["vorschlag"] = self.eintraege[oben]["ziel"]
                        break
        self.ziele = set(eintrag["ziel"] for eintrag in self.eintraege.values() if eintrag["ziel"])

    def finde_egov(self, text):
        """E-Gov-Gruppe zu einer Eingabe (TransportID oder Kurzbezeichnung, Gross-/Kleinschreibung egal)."""
        if text in self.egov.gruppen:
            return text
        treffer = [tid for tid in self.egov.gruppen if self.egov.kurz(tid).strip().lower() == text.strip().lower()]
        return treffer[0] if len(treffer) == 1 else None

    def ziel(self, gever_tid):
        eintrag = self.eintraege.get(gever_tid)
        return eintrag["ziel"] if eintrag else None

    def nur_in_egov(self, egov_tid):
        return egov_tid in self.egov.gruppen and egov_tid not in self.gever.gruppen and egov_tid not in self.ziele

    def ist_egov_verfeinerung(self, egov_tid, ziel_tid):
        """E-Gov verwendet eine nur dort vorhandene Untergruppe der (übersetzten) GEVER-Gruppe."""
        return self.nur_in_egov(egov_tid) and ziel_tid in self.egov.vorfahren(egov_tid)


def lese_gruppenzuordnung(pfad):
    """Von Hand eingetragene Zuordnungen aus dem Blatt «Gruppen» eines früheren Prüfberichts:
    dict GEVER-TransportID -> Eingabe (Kurzbezeichnung oder TransportID der E-Gov-Gruppe)."""
    mappe = Arbeitsmappe(pfad)
    if "Gruppen" not in mappe.blattnamen():
        return {}
    zeilen = mappe.matrix("Gruppen")
    if not zeilen:
        return {}
    kopf = [str(z).strip().lower() if z is not None else "" for z in zeilen[0]]
    sp_tid = next((i for i, text in enumerate(kopf) if text.startswith("transportid gever")), None)
    sp_ein = next((i for i, text in enumerate(kopf) if text.startswith("e-gov-gruppe von hand")), None)
    if sp_tid is None or sp_ein is None:
        return {}
    zuordnung = OrderedDict()
    for zeile in zeilen[1:]:
        tid, eingabe = zeile[sp_tid], zeile[sp_ein]
        if not leer(tid) and not leer(eingabe):
            zuordnung[anzeige(tid).strip()] = anzeige(eingabe).strip()
    return zuordnung


# =============================================================================
# 5. Entscheide einlesen (Blatt «Entscheide» eines früheren Prüfberichts)
# =============================================================================

def lese_entscheide(pfad):
    """Liefert dict: Positionsnummer -> (Entscheid, Bemerkung)."""
    mappe = Arbeitsmappe(pfad)
    if "Entscheide" not in mappe.blattnamen():
        raise Abbruch("«%s» enthält kein Blatt «Entscheide». Bitte den Prüfbericht eines früheren Laufs angeben."
                      % mappe.pfad.name)
    zeilen = mappe.matrix("Entscheide")
    if not zeilen:
        return {}
    kopf = [str(z).strip().lower() if z is not None else "" for z in zeilen[0]]

    def spalte(*namen):
        for name in namen:
            for index, text in enumerate(kopf):
                if text.startswith(name):
                    return index
        return None

    sp_pos, sp_ent, sp_bem = spalte("position"), spalte("entscheid"), spalte("bemerkung")
    if sp_pos is None or sp_ent is None:
        raise Abbruch("«%s», Blatt «Entscheide»: Die Spalten «Position» und «Entscheid» wurden nicht gefunden."
                      % mappe.pfad.name)
    entscheide = OrderedDict()
    fehler = []
    for nr, zeile in enumerate(zeilen[1:], start=2):
        position, entscheid = zeile[sp_pos], zeile[sp_ent]
        if leer(position) or leer(entscheid):
            continue
        if not isinstance(position, str):
            fehler.append("Zeile %d: Die Position «%s» ist als Zahl statt als Text gespeichert." % (nr, position))
            continue
        text = str(entscheid).strip().lower().replace(chr(0x2011), "-")  # geschützter Bindestrich
        if text.startswith("e-gov") or text.startswith("egov"):
            code = E_EGOV
        elif text.startswith("gever"):
            code = E_GEVER
        elif text.startswith("belassen"):
            code = E_BELASSEN
        else:
            fehler.append("Zeile %d: Entscheid «%s» ist ungültig (erlaubt: %s)."
                          % (nr, entscheid, ", ".join(ENTSCHEID_WERTE)))
            continue
        bemerkung = zeile[sp_bem] if sp_bem is not None and sp_bem < len(zeile) else None
        entscheide[position.strip()] = (code, anzeige(bemerkung))
    if fehler:
        raise Abbruch("Im Blatt «Entscheide» von «%s» sind Einträge fehlerhaft:\n  - %s"
                      % (mappe.pfad.name, "\n  - ".join(fehler)))
    return entscheide


# =============================================================================
# 6. Der eigentliche Abgleich
# =============================================================================

class Pos:
    """Eine Position im zusammengeführten Baum (GEVER und/oder E-Gov)."""

    def __init__(self, nr):
        self.nr = nr
        self.gever = None        # Zeile aus dem GEVER-Export
        self.egov = None         # Zeile aus dem E-Gov-Export (None = neue Position)
        self.gever_tid = None
        self.egov_tid = None     # TransportID in E-Gov (bestehend oder neu vergeben)
        self.eltern = None       # Nummer der übergeordneten Position
        self.kinder = []
        self.tiefe = 0
        self.knoten_gever = False
        self.knoten_egov = False
        self.markierung = []     # Quellen der Markierung «E-Gov» in GEVER
        self.fuehrung = None
        self.konflikt = None
        self.entscheid = None
        self.entscheid_bemerkung = ""
        self.eigen_aktiv = False
        self.aktiv_neu = None
        self.auswahl_neu = None
        self.grund = ""
        self.neu_werte = {}      # Eigenschaft -> neuer Rohwert
        self.regel = {}          # Eigenschaft -> Begründung der Änderung
        self.gesperrt = {}       # Eigenschaft -> Grund, weshalb der GEVER-Wert nicht geschrieben wird
        self.erbt_neu = OrderedDict()   # nur in E-Gov: Eigenschaft -> (wirksam vorher, wirksam nachher), geerbt
        self.zeile_neu = None    # Zeilennummer in der Importdatei

    @property
    def neu(self):
        return self.egov is None

    @property
    def titel(self):
        quelle = self.gever or self.egov or {}
        return anzeige(quelle.get("Name:de"))

    def roh(self, eigenschaft):
        """Aktueller Rohwert in der Zieldatei (nach bisher beschlossenen Änderungen)."""
        if eigenschaft in self.neu_werte:
            return self.neu_werte[eigenschaft]
        return self.egov.get(eigenschaft) if self.egov else None

    def roh_alt(self, eigenschaft):
        return self.egov.get(eigenschaft) if self.egov else None


class Abgleich:
    def __init__(self, gever, egov, entscheide=None, erlaubte_referenzen=(), belassen=(),
                 gruppen_gever=None, gruppen_egov=None, gruppen_von_hand=None):
        self.gever = gever
        self.egov = egov
        self.entscheide = dict(entscheide or {})
        self.erlaubte_referenzen = set(erlaubte_referenzen or ())
        self.belassen = set(belassen or ())   # Eigenschaften, die ausnahmsweise NICHT übernommen werden
        moeglich = [e for e, r in SPALTENREGELN.items() if r in (UEBERNEHMEN, TECHNIK)] + ["LeadingGroup"]
        unbekannt = [e for e in self.belassen if e not in moeglich]
        if unbekannt:
            raise Abbruch("--belassen: «%s» ist keine Eigenschaft, die übernommen wird. Möglich sind: %s"
                          % (", ".join(unbekannt), ", ".join(moeglich)))
        self.uebersetzung = None   # Gruppen-Übersetzung GEVER -> E-Gov (nur mit beiden Gruppen-Exporten)
        if gruppen_gever is not None or gruppen_egov is not None:
            if gruppen_gever is None or gruppen_egov is None:
                raise Abbruch("Für die Übernahme der federführenden Organisationseinheit braucht es die Gruppen-Exporte "
                              "beider Systeme (GEVER und E-Gov). Es wurde nur einer angegeben.")
            if gruppen_gever.ist_egov or not gruppen_egov.ist_egov:
                raise Abbruch("Die Gruppen-Exporte sind vertauscht oder stammen aus demselben System "
                              "(als GEVER angegeben: %s; als E-Gov angegeben: %s)."
                              % (gruppen_gever.app_titel, gruppen_egov.app_titel))
            self.uebersetzung = Gruppenuebersetzung(gruppen_gever, gruppen_egov, gruppen_von_hand)
        self.ziel_wirksam = {}   # (Nummer, Eigenschaft) -> Zielwert (für die Selbsttests)
        self.ffoe = Counter()    # Kennzahlen zur federführenden Organisationseinheit
        self.untergruppen = OrderedDict()   # E-Gov-eigene Untergruppe -> [(Position, GEVER-Gruppe)] (bleibt erhalten)
        self.ohne_gruppe = OrderedDict()    # GEVER-Gruppe ohne Entsprechung in E-Gov -> [Position]
        self.gruppe_inaktiv = OrderedDict()  # in E-Gov inaktive Entsprechung -> [Position]
        self.hinweise = []       # (Art, Position, Titel, Spalte, Text)
        self.pos = OrderedDict()
        self.markierungsquellen = Counter()
        self._bekannt = {}       # Eigenschaft -> Menge der in E-Gov vorkommenden Werte
        self.rechne()

    # -- Hilfen ----------------------------------------------------------------
    def hinweis(self, art, pos, spalte, text):
        self.hinweise.append((art, pos.nr if pos else "", pos.titel if pos else "", spalte, text))

    def regel_fuer(self, eigenschaft):
        if eigenschaft in self.belassen:
            return BELASSEN
        if eigenschaft == "LeadingGroup" and self.uebersetzung is not None:
            return FEDERFUEHRUNG
        return SPALTENREGELN.get(eigenschaft, BELASSEN)

    def bezeichnung(self, eigenschaft):
        spalte = self.egov.spalte.get(eigenschaft) or self.gever.spalte.get(eigenschaft)
        return spalte.bezeichnung if spalte else eigenschaft

    # -- Ablauf ----------------------------------------------------------------
    def rechne(self):
        self._pruefe_rollen()
        self._fuehre_zusammen()
        self._bestimme_fuehrung()
        self._lege_neue_positionen_an()
        self._berechne_status()
        self._berechne_bemerkung()
        self._uebernehme_nummernbildung()
        self._uebernehme_metadaten()
        self._uebernehme_federfuehrung()
        self._vergleiche_mit_gever()
        self._melde_einstellungen()
        self._sammle_hinweise()
        self._sammle_aenderungen()

    def _pruefe_rollen(self):
        if self.gever.ist_egov:
            raise Abbruch("Die als GEVER-Export angegebene Datei «%s» stammt laut Blatt «Inhalt» aus E-Gov "
                          "(%s). Wurden die Dateien vertauscht?" % (self.gever.name, self.gever.app_titel))
        if not self.egov.ist_egov:
            raise Abbruch("Die als E-Gov-Export angegebene Datei «%s» stammt laut Blatt «Inhalt» nicht aus E-Gov "
                          "(%s). Wurden die Dateien vertauscht?" % (self.egov.name, self.egov.app_titel))
        if self.gever.hier_kurz and self.egov.hier_kurz and self.gever.hier_kurz != self.egov.hier_kurz:
            raise Abbruch("Die Exporte gehören zu verschiedenen Ordnungssystemen (GEVER: «%s», E-Gov: «%s»)."
                          % (self.gever.hier_kurz, self.egov.hier_kurz))
        self.egov_veraendert = self.egov.abweichungen_vom_original()
        if self.egov.mappe.formeln:
            raise Abbruch("Der E-Gov-Export «%s» enthält Formeln (z. B. =TRUE()). Das geschieht, wenn die Datei nach dem "
                          "Export in einer Office-Anwendung gespeichert wurde. Bitte den Export neu aus Acta Nova "
                          "herunterladen und unverändert verwenden." % self.egov.name)
        if self.egov_veraendert:
            self.hinweise.append((
                "E-Gov-Export verändert", "", "", "",
                "Der E-Gov-Export scheint nach dem Herunterladen in einer Office-Anwendung gespeichert worden zu sein "
                "(%s). Die Importdatei wird trotzdem erzeugt; sicherer ist es, den Export neu herunterzuladen und "
                "unverändert zu verwenden." % "; ".join(self.egov_veraendert)))

    def _fuehre_zusammen(self):
        g, e = self.gever, self.egov
        nummern = sorted(set(g.tid_von_nummer) | set(e.tid_von_nummer), key=nummernschluessel)
        for nr in nummern:
            p = Pos(nr)
            if nr in g.tid_von_nummer:
                p.gever_tid = g.tid_von_nummer[nr]
                p.gever = g.zeile_von_tid[p.gever_tid]
                p.knoten_gever = bool(g.kinder[p.gever_tid])
            if nr in e.tid_von_nummer:
                p.egov_tid = e.tid_von_nummer[nr]
                p.egov = e.zeile_von_tid[p.egov_tid]
                p.knoten_egov = bool(e.kinder[p.egov_tid])
            self.pos[nr] = p
        for nr, p in self.pos.items():
            eltern_e = eltern_g = None
            if p.egov is not None:
                tid = e.eltern[p.egov_tid]
                eltern_e = e.nummer[tid] if tid is not None else None
            if p.gever is not None:
                tid = g.eltern[p.gever_tid]
                eltern_g = g.nummer[tid] if tid is not None else None
            if p.egov is not None and p.gever is not None and eltern_e != eltern_g:
                self.hinweis("Hierarchie abweichend", p, "",
                             "Übergeordnete Position in GEVER: «%s», in E-Gov: «%s». E-Gov bleibt unverändert – "
                             "bitte manuell klären (Position verschoben?)." % (eltern_g or "–", eltern_e or "–"))
            p.eltern = eltern_e if p.egov is not None else eltern_g
        for nr, p in self.pos.items():
            if p.eltern is not None:
                self.pos[p.eltern].kinder.append(nr)
        # Tiefe über die Elternkette (Eltern stehen lexikografisch immer vor den Kindern)
        for nr, p in self.pos.items():
            p.tiefe = 0 if p.eltern is None else self.pos[p.eltern].tiefe + 1
        self.von_oben = sorted(self.pos, key=lambda n: (self.pos[n].tiefe, nummernschluessel(n)))

    def _markierung(self, zeile):
        quellen = []
        bemerkung = zeile.get("Remark")
        if isinstance(bemerkung, str) and MUSTER_HINWEIS_FACHAPP.search(bemerkung):
            quellen.append(self.gever.spalte["Remark"].bezeichnung)
        for spalte in self.gever.spalten:
            if spalte.eigenschaft == "Remark":
                continue
            if MUSTER_SPALTE_FACHANWENDUNG.search(spalte.bezeichnung) or spalte.eigenschaft in ZUSATZ_MARKER_EIGENSCHAFTEN:
                wert = zeile.get(spalte.eigenschaft)
                if isinstance(wert, str) and wert != STERN and MUSTER_NAME_FACHAPP.search(wert):
                    quellen.append(spalte.bezeichnung)
        return quellen

    def _bestimme_fuehrung(self):
        for p in self.pos.values():
            if p.gever is None:
                p.fuehrung = F_NUR_EGOV
                continue
            p.markierung = self._markierung(p.gever)
            for quelle in p.markierung:
                self.markierungsquellen[quelle] += 1
            auswahl = p.gever.get("CanBeSelected") is True
            if p.knoten_gever:
                p.fuehrung = F_STRUKTUR
            elif p.gever.get("IsActive") is False:
                p.fuehrung = F_INAKTIV
            elif p.markierung and not auswahl:
                p.fuehrung = F_EGOV
            elif p.markierung and auswahl:
                p.fuehrung = F_UNKLAR
            elif auswahl:
                p.fuehrung = F_GEVER
            else:
                p.fuehrung = F_GESPERRT

    # -- Neue Positionen (in GEVER vorhanden, in E-Gov noch nicht) -------------
    def _neue_tid(self, p):
        tid = p.gever_tid
        treffer = re.match(r"^ActaNova-(.+)-%s$" % re.escape(self.gever.hier_kurz or "BAKOM"), tid)
        kandidat = treffer.group(1) if treffer else tid
        if kandidat in self.egov.zeile_von_tid or kandidat in self._vergebene_tids:
            besitzer = self.egov.nummer.get(kandidat)
            self.hinweis("TransportID-Kollision", p, "TransportID",
                         "Die für die neue Position vorgesehene TransportID «%s» ist in E-Gov bereits vergeben "
                         "(Position «%s»). Wurde die Position in GEVER verschoben oder umnummeriert? Die Position "
                         "wird NICHT angelegt – bitte manuell klären." % (kandidat, besitzer or "?"))
            return None
        self._vergebene_tids.add(kandidat)
        return kandidat

    def _standard_neu(self, eigenschaft):
        werte = [z.get(eigenschaft) for z in self.egov.positionen]
        if STERN in werte:
            return STERN
        return Counter(werte).most_common(1)[0][0] if werte else None

    def _lege_neue_positionen_an(self):
        self._vergebene_tids = set()
        self.nicht_angelegt = []
        hier_verweis = None
        for zeile in self.egov.positionen:
            hier_verweis = zeile.get("TopLevelSubjectArea")
            break
        for nr in self.von_oben:
            p = self.pos[nr]
            if not p.neu:
                continue
            if p.eltern is not None and self.pos[p.eltern].egov_tid is None:
                self.nicht_angelegt.append(nr)
                self.hinweis("Position nicht angelegt", p, "",
                             "Die übergeordnete Position «%s» konnte nicht angelegt werden." % p.eltern)
                continue
            tid = self._neue_tid(p)
            if tid is None:
                self.nicht_angelegt.append(nr)
                continue
            p.egov_tid = tid
            werte = {}
            for spalte in self.egov.spalten:
                eig = spalte.eigenschaft
                regel = self.regel_fuer(eig)
                if eig == "TransportID":
                    wert = tid
                elif eig == "TopLevelSubjectArea":
                    wert = hier_verweis
                elif eig == "ParentSubjectArea":
                    wert = hier_verweis if p.eltern is None else "%s:%s" % (self.pos[p.eltern].egov_tid,
                                                                             self.egov.alias_position)
                elif eig == "ShortName":
                    wert = anzeige(p.gever.get("ShortName"))   # immer als Text
                elif eig == "LeadingShortNameSeparator":
                    wert = self.gever.wirksam(p.gever_tid, eig)
                    wert = None if leer(wert) else wert
                elif regel in (UEBERNEHMEN, INVERTIEREN, BEMERKUNG, FEDERFUEHRUNG):
                    wert = None  # wird in den folgenden Schritten gesetzt
                elif regel == TECHNIK and eig in self.gever.spalte:
                    # Ausgangslage ist der in E-Gov übliche Wert (meist «*» = erben). Der wirksame GEVER-Wert wird
                    # danach nur dort ausdrücklich gesetzt, wo diese Ausgangslage nicht stimmt. Kann E-Gov den
                    # GEVER-Wert nicht aufnehmen, bleibt es beim Üblichen.
                    wert = self._standard_neu(eig)
                elif eig == "LeadingGroup":
                    wert = self.gever.wirksam(p.gever_tid, eig) if eig in self.gever.spalte else None
                    if not leer(wert) and not self._referenz_bekannt(eig, wert):
                        self.hinweis("Referenz nicht nachgewiesen", p, spalte.bezeichnung,
                                     "«%s» kommt in E-Gov nicht vor; die neue Position wird ohne federführende "
                                     "Organisationseinheit angelegt." % kurz(wert))
                        wert = None
                elif eig in ("ValidFrom", "ValidTo"):
                    wert = p.gever.get(eig) if eig in self.gever.spalte else None
                    wert = None if wert == STERN else wert
                else:
                    wert = self._standard_neu(eig)
                werte[eig] = wert
            p.neu_werte = werte
            for eig in werte:
                p.regel[eig] = "Neue Position (in GEVER vorhanden, in E-Gov noch nicht)"
        for nr in self.nicht_angelegt:
            del self.pos[nr]
        if self.nicht_angelegt:
            for p in self.pos.values():
                p.kinder = [k for k in p.kinder if k in self.pos]
            self.von_oben = [nr for nr in self.von_oben if nr in self.pos]

    # -- Aktiv / Auswahl möglich (Invertierung) -------------------------------
    def _berechne_status(self):
        unbenutzt = dict(self.entscheide)
        for nr in self.von_oben:
            p = self.pos[nr]
            aktiv_alt = bool(p.egov.get("IsActive")) if p.egov else False
            auswahl_alt = p.egov.get("CanBeSelected") if p.egov else (p.gever.get("CanBeSelected") if p.gever else None)
            p.auswahl_neu = auswahl_alt
            f = p.fuehrung
            konflikt = None
            if f == F_EGOV:
                p.eigen_aktiv, p.auswahl_neu = True, True
                p.grund = "GEVER: Auswahl möglich = Nein und Markierung «E-Gov» (%s)" % ", ".join(p.markierung)
            elif f == F_STRUKTUR:
                p.eigen_aktiv = False
                p.auswahl_neu = False
                p.grund = "Strukturknoten: aktiv, wenn mindestens eine Unterposition aktiv ist"
                if p.egov is not None and aktiv_alt and not p.knoten_egov:
                    konflikt = "K6"
            elif f == F_NUR_EGOV:
                p.eigen_aktiv = aktiv_alt
                p.grund = "Nur in E-Gov vorhanden (im GEVER-OS nicht enthalten)"
                if aktiv_alt and not p.kinder:
                    konflikt = "K4"
            else:
                p.eigen_aktiv = False
                p.grund = {
                    F_GEVER: "GEVER: Auswahl möglich = Ja, keine Markierung «E-Gov»",
                    F_GESPERRT: "GEVER: Auswahl möglich = Nein, keine Markierung «E-Gov»",
                    F_UNKLAR: "GEVER: Markierung «E-Gov», aber Auswahl möglich = Ja",
                    F_INAKTIV: "GEVER: Position ist inaktiv",
                }[f]
                if f == F_UNKLAR:
                    konflikt = "K3"
                elif aktiv_alt:
                    konflikt = {F_GEVER: "K1", F_GESPERRT: "K2", F_INAKTIV: "K5"}[f]
            if konflikt:
                p.konflikt = konflikt
                entscheid = self.entscheide.get(nr)
                unbenutzt.pop(nr, None)
                if entscheid:
                    p.entscheid, p.entscheid_bemerkung = entscheid
                if p.entscheid == E_EGOV:
                    p.eigen_aktiv, p.auswahl_neu = True, True
                    p.grund += " | Entscheid: E-Gov führt"
                    if p.gever is not None:
                        self.hinweis("Nacharbeit in GEVER", p, "",
                                     "Entscheid «E-Gov führt»: Die Position bleibt in E-Gov aktiv. Damit sie nicht in "
                                     "beiden Systemen nutzbar ist, in GEVER/StrucTool nachführen: Auswahl möglich = Nein "
                                     "und Markierung «E-Gov» setzen. Danach entfällt dieser Entscheid.")
                    else:
                        self.hinweis("Nacharbeit in GEVER", p, "",
                                     "Entscheid «E-Gov führt» für eine Position, die es im GEVER-OS nicht gibt: Bitte "
                                     "die Position über StrucTool ins OS aufnehmen (in GEVER: Auswahl möglich = Nein, "
                                     "Markierung «E-Gov»).")
                elif p.entscheid == E_GEVER:
                    p.eigen_aktiv = False
                    if f == F_STRUKTUR:
                        p.auswahl_neu = False
                    p.grund += " | Entscheid: GEVER führt"
                else:
                    p.eigen_aktiv = aktiv_alt
                    p.auswahl_neu = auswahl_alt
                    p.grund += " | Konflikt %s: bleibt vorerst unverändert" % konflikt
        for nr, (entscheid, _bem) in unbenutzt.items():
            if nr in self.pos:
                self.hinweis("Entscheid nicht verwendet", self.pos[nr], "",
                             "Für diese Position liegt der Entscheid «%s» vor, es besteht aber kein Konflikt (mehr). "
                             "Massgebend sind die Angaben in GEVER." % entscheid)
            else:
                self.hinweise.append(("Entscheid nicht verwendet", nr, "", "",
                                      "Entscheid «%s» für eine Position, die es in keinem Export gibt." % entscheid))
        # Knoten von unten nach oben: aktiv, wenn selbst aktiv oder eine Unterposition aktiv ist
        for nr in reversed(self.von_oben):
            p = self.pos[nr]
            p.aktiv_neu = bool(p.eigen_aktiv or any(self.pos[k].aktiv_neu for k in p.kinder))
        for p in self.pos.values():
            if p.neu:
                p.neu_werte["IsActive"] = p.aktiv_neu
                p.neu_werte["CanBeSelected"] = bool(p.auswahl_neu) if p.auswahl_neu is not None else True
                continue
            if p.fuehrung == F_NUR_EGOV and p.entscheid is None:
                # nie anfassen; Abweichung von der Regel nur melden
                if p.aktiv_neu != bool(p.egov.get("IsActive")):
                    self.hinweis("Nur in E-Gov", p, "Aktiv",
                                 "Diese nur in E-Gov vorhandene Position ist inaktiv, hat aber aktive "
                                 "Unterpositionen – bitte prüfen.")
                p.aktiv_neu = bool(p.egov.get("IsActive"))
                continue
            if not gleich(p.egov.get("IsActive"), p.aktiv_neu):
                p.neu_werte["IsActive"] = p.aktiv_neu
                if p.kinder and p.fuehrung in (F_STRUKTUR, F_NUR_EGOV) and p.entscheid is None:
                    p.regel["IsActive"] = ("Strukturknoten: wird aktiv, weil eine Unterposition aktiv ist"
                                           if p.aktiv_neu else
                                           "Strukturknoten: wird inaktiv, weil keine Unterposition mehr aktiv ist")
                else:
                    p.regel["IsActive"] = "Invertierung: " + p.grund
            if p.auswahl_neu is not None and not gleich(p.egov.get("CanBeSelected"), p.auswahl_neu):
                p.neu_werte["CanBeSelected"] = p.auswahl_neu
                p.regel["CanBeSelected"] = ("Strukturknoten sind nicht wählbar (wie in GEVER)"
                                            if p.fuehrung == F_STRUKTUR else "Invertierung: " + p.grund)

    # -- Bemerkung / Beschreibung Position -------------------------------------
    @staticmethod
    def ohne_fachapp_hinweis(text):
        if not isinstance(text, str):
            return text
        zeilen = [z for z in text.split("\n") if not MUSTER_HINWEIS_FACHAPP.search(z)]
        ergebnis = "\n".join(zeilen).strip()
        return ergebnis or None

    @staticmethod
    def ohne_gever_hinweis(text):
        if not isinstance(text, str):
            return text
        zeilen = [z for z in text.split("\n") if not (MUSTER_GEVER.search(z) and MUSTER_VERB_GEFUEHRT.search(z))]
        ergebnis = "\n".join(zeilen).strip()
        return ergebnis or None

    def _berechne_bemerkung(self):
        if "Remark" not in self.egov.spalte:
            return
        for p in self.pos.values():
            if p.gever is None and p.entscheid is None:
                continue   # nur in E-Gov: Zeile bleibt unangetastet
            alt = p.roh_alt("Remark")
            ziel = alt
            regel = None
            if p.gever is not None:
                aus_gever = self.ohne_fachapp_hinweis(p.gever.get("Remark"))
                if aus_gever == STERN:
                    aus_gever = None
                if not leer(aus_gever):
                    ziel = aus_gever
                    regel = "Beschreibung Position aus GEVER übernommen (ohne Hinweis auf die Fachapplikation)"
            egov_fuehrt = (p.fuehrung == F_EGOV or p.entscheid == E_EGOV) and bool(p.aktiv_neu)
            if egov_fuehrt and isinstance(ziel, str):
                bereinigt = self.ohne_gever_hinweis(ziel)
                if bereinigt != ziel:
                    ziel = bereinigt
                    regel = "Hinweis «wird in GEVER geführt» entfernt, weil die Position in E-Gov geführt wird"
            if isinstance(ziel, str):
                bereinigt = self.ohne_fachapp_hinweis(ziel)
                if bereinigt != ziel:
                    ziel = bereinigt
                    regel = "Hinweis auf die Fachapplikation E-Gov entfernt (in E-Gov selbst sinnlos)"
            if p.neu:
                p.neu_werte["Remark"] = ziel
            elif not gleich(alt, ziel):
                p.neu_werte["Remark"] = ziel
                p.regel["Remark"] = regel or "Bemerkung angepasst"

    # -- Bildung der Positionsnummer ---------------------------------------------
    def _erbt_trennzeichen_nur_egov(self, nr):
        """Erbt eine nur in E-Gov vorhandene Position das vorangestellte Trennzeichen von dieser Position?"""
        for kind_nr in self.pos[nr].kinder:
            kind = self.pos[kind_nr]
            if kind.egov is None or kind.roh("LeadingShortNameSeparator") != STERN:
                continue
            if kind.gever is None or self._erbt_trennzeichen_nur_egov(kind_nr):
                return True
        return False

    def _uebernehme_nummernbildung(self):
        """Kurzbezeichnung und vorangestelltes Trennzeichen bestehender Positionen aus GEVER.

        Beide bilden zusammen mit der Nummer der übergeordneten Position die Positionsnummer. Übernommen werden
        die Kurzbezeichnung und das wirksame Trennzeichen von GEVER. Weil die Positionen über die Nummer einander
        zugeordnet sind, bleibt jede Nummer gleich; ein Selbsttest prüft das an der fertigen Importdatei. Nicht
        angeglichen wird eine Position, wenn sich dadurch die Nummer einer nur in E-Gov vorhandenen Unterposition
        ändern würde (deren Zeile bleibt unangetastet).
        """
        kurz_eig, trenn_eig = "ShortName", "LeadingShortNameSeparator"
        self.nummer_nicht_angeglichen = []
        for eig in (kurz_eig, trenn_eig):
            if self.regel_fuer(eig) != NUMMER or eig not in self.gever.spalte or eig not in self.egov.spalte:
                return
        for nr in self.von_oben:   # Eltern vor Kindern
            p = self.pos[nr]
            if p.neu or p.gever is None:
                continue
            kurz_ziel = anzeige(p.gever.get(kurz_eig))
            trenn_ziel = self.gever.wirksam(p.gever_tid, trenn_eig)
            trenn_ziel = None if leer(trenn_ziel) else trenn_ziel
            kurz_ist, trenn_ist = anzeige(p.egov.get(kurz_eig)), self.wirksam_neu(nr, trenn_eig)
            if kurz_ist == kurz_ziel and gleich(trenn_ist, trenn_ziel):
                continue
            nummer_neu = kurz_ziel if p.eltern is None else p.eltern + (anzeige(trenn_ziel) if trenn_ziel else "") + kurz_ziel
            grund = None
            if nummer_neu != nr:
                grund = "die Positionsnummer würde «%s» statt «%s» lauten" % (nummer_neu, nr)
            elif not gleich(trenn_ist, trenn_ziel) and self._erbt_trennzeichen_nur_egov(nr):
                grund = "eine nur in E-Gov vorhandene Unterposition erbt das Trennzeichen; ihre Nummer würde sich ändern"
            if grund:
                self.nummer_nicht_angeglichen.append(nr)
                p.gesperrt[kurz_eig] = p.gesperrt[trenn_eig] = G_NUMMER
                self.hinweis("Positionsnummer nicht angeglichen", p, self.bezeichnung(kurz_eig),
                             "GEVER: Kurzbezeichnung «%s», Trennzeichen «%s»; E-Gov: Kurzbezeichnung «%s», Trennzeichen "
                             "«%s». Nicht angeglichen, denn %s. Bitte von Hand klären."
                             % (kurz_ziel, anzeige(trenn_ziel), kurz_ist, anzeige(trenn_ist), grund))
                continue
            if kurz_ist != kurz_ziel:
                p.neu_werte[kurz_eig] = kurz_ziel
                p.regel[kurz_eig] = "Kurzbezeichnung aus GEVER übernommen; die Positionsnummer bleibt %s" % nr
            if not gleich(trenn_ist, trenn_ziel):
                p.neu_werte[trenn_eig] = trenn_ziel
                p.regel[trenn_eig] = ("Vorangestelltes Trennzeichen aus GEVER übernommen; die Positionsnummer bleibt %s"
                                      % nr)

    # -- Positionen, die es nur in E-Gov gibt -----------------------------------------
    def _merke_geerbt(self, nr, p, eig):
        """Die Zeile einer nur in E-Gov vorhandenen Position bleibt unangetastet. Erbt sie einen Wert («*») und
        ändert sich die übergeordnete Position, ändert sich ihr wirksamer Wert mit – das wird hier festgehalten."""
        bisher, nachher = self.wirksam_alt(p, eig), self.wirksam_neu(nr, eig)
        self.ziel_wirksam[(nr, eig)] = nachher
        if not gleich(bisher, nachher):
            p.erbt_neu[eig] = (bisher, nachher)

    # -- Aktenführungs-Metadaten ----------------------------------------------
    def _referenz_bekannt(self, eigenschaft, wert):
        if eigenschaft not in self._bekannt:
            self._bekannt[eigenschaft] = self.egov.bekannte_werte(eigenschaft)
        return wert in self._bekannt[eigenschaft] or wert in self.erlaubte_referenzen

    def wirksam_neu(self, nr, eigenschaft):
        """Wirksamer Wert in E-Gov NACH den bisher beschlossenen Änderungen."""
        while True:
            p = self.pos[nr]
            wert = p.roh(eigenschaft)
            if wert != STERN:
                return wert
            if p.eltern is None:
                return self.egov.wirksam_oben(eigenschaft)
            nr = p.eltern

    def wirksam_alt(self, p, eigenschaft):
        if p.egov is None:
            return None
        return self.egov.wirksam(p.egov_tid, eigenschaft)

    def _einschraenkung(self, p, eig, bisher, wert):
        """Schutzregel: Text, wenn der GEVER-Wert eine in E-Gov aktive Position einschränken würde (sonst None)."""
        if eig not in EINSCHRAENKUNGEN or not p.aktiv_neu:
            return None
        if eig == "IsHidden":
            trifft = wert is True and bisher is not True
        elif p.neu or not isinstance(wert, dt.datetime):
            trifft = False   # eine neue Position hat noch keine Gültigkeit, die verkürzt werden könnte
        elif eig == "ValidFrom":
            trifft = not isinstance(bisher, dt.datetime) or wert > bisher
        else:
            trifft = not isinstance(bisher, dt.datetime) or wert < bisher
        return EINSCHRAENKUNGEN[eig] if trifft else None

    def _uebernehme_metadaten(self):
        """Überträgt die Aktenführungs-Metadaten und die technischen Einstellungen.

        Je Position und Spalte gilt als Ziel:
          * der wirksame GEVER-Wert, wenn er nicht leer ist, E-Gov ihn aufnehmen kann (Verweise und Listenwerte
            müssen in E-Gov nachgewiesen sein) und er keine in E-Gov aktive Position einschränkt (Schutzregel);
          * sonst der bisher in E-Gov wirksame Wert (nichts löschen, nichts verändern).
        Geschrieben wird nur, wenn der in E-Gov wirksame Wert sonst vom Ziel abweichen würde. Dabei wird von
        oben nach unten gearbeitet, damit Zellen mit '*' (geerbt) korrekt beurteilt werden: Ändert sich eine
        übergeordnete Position, wird bei erbenden Unterpositionen der richtige Wert ausdrücklich gesetzt.
        Neue Positionen: Ist der GEVER-Wert leer, bleibt die Zelle leer (wie in GEVER); kann E-Gov den
        GEVER-Wert nicht aufnehmen, gilt der in E-Gov übliche Wert (siehe _lege_neue_positionen_an).
        Spalten in AUCH_LEER: Auch ein leerer GEVER-Wert wird übernommen (der E-Gov-Wert wird gelöscht).
        Positionen, die es nur in E-Gov gibt, werden nicht angefasst (siehe _merke_geerbt).
        """
        self.eig_uebernehmen = [s.eigenschaft for s in self.egov.spalten
                                if self.regel_fuer(s.eigenschaft) in (UEBERNEHMEN, TECHNIK)
                                and s.eigenschaft in self.gever.spalte]
        self.egov_wert_bleibt = Counter()   # Eigenschaft -> Anzahl (GEVER leer, E-Gov hat Wert)
        gemeldet = set()
        for nr in self.von_oben:  # Eltern vor Kindern
            p = self.pos[nr]
            for eig in self.eig_uebernehmen:
                if p.gever is None:
                    self._merke_geerbt(nr, p, eig)
                    continue
                technik = self.regel_fuer(eig) == TECHNIK
                bisher = self.wirksam_neu(nr, eig) if p.neu else self.wirksam_alt(p, eig)
                ziel, aus_gever, geleert = bisher, False, False
                if p.gever is not None:
                    wert = self.gever.wirksam(p.gever_tid, eig)
                    if leer(wert):
                        if p.neu:
                            ziel = None
                        elif eig in AUCH_LEER:
                            ziel, geleert = None, not leer(bisher)
                        elif not leer(bisher):
                            self.egov_wert_bleibt[eig] += 1
                    elif (eig in REFERENZ_EIGENSCHAFTEN and not gleich(wert, bisher)
                          and not self._referenz_bekannt(eig, wert)):
                        p.gesperrt[eig] = G_VERWEIS
                        if (eig, wert) not in gemeldet:
                            gemeldet.add((eig, wert))
                            betroffen = [n for n in self.von_oben if self.pos[n].gever is not None
                                         and self.gever.wirksam(self.pos[n].gever_tid, eig) == wert]
                            self.hinweise.append((
                                "Referenz nicht nachgewiesen", "", "", self.bezeichnung(eig),
                                "Der GEVER-Wert «%s» kommt im E-Gov-Export nirgends vor und wird deshalb NICHT "
                                "übernommen (betroffen: %d Positionen, z. B. %s). Wenn der Wert in E-Gov existiert, "
                                "kann er mit --referenz-erlauben freigegeben werden. Technischer Wert: %s"
                                % (kurz(wert), len(betroffen), ", ".join(betroffen[:8]), wert)))
                    elif not gleich(wert, bisher) and self._einschraenkung(p, eig, bisher, wert):
                        p.gesperrt[eig] = G_SCHUTZ
                        self.hinweis("Schutzregel: Einschränkung nicht übernommen", p, self.bezeichnung(eig),
                                     "GEVER: «%s», E-Gov: «%s». Der GEVER-Wert wird nicht übernommen, denn %s, und die "
                                     "Position ist in E-Gov aktiv. Ist die Einschränkung gewollt, den Wert in E-Gov von "
                                     "Hand setzen." % (kurz(wert), kurz(bisher) or "(leer)",
                                                       self._einschraenkung(p, eig, bisher, wert)))
                    else:
                        ziel, aus_gever = wert, True
                self.ziel_wirksam[(nr, eig)] = ziel
                if gleich(self.wirksam_neu(nr, eig), ziel):
                    continue
                p.neu_werte[eig] = None if leer(ziel) else ziel
                if p.neu:
                    continue
                if geleert:
                    p.regel[eig] = "Wie in GEVER leer: Der E-Gov-Wert wird gelöscht (gilt für diese Spalte gemäss Vorgabe)"
                elif aus_gever and not gleich(bisher, ziel):
                    p.regel[eig] = "Wirksamer GEVER-Wert übernommen" + (" (technische Einstellung)" if technik else "")
                elif aus_gever:
                    p.regel[eig] = ("Wirksamer Wert bleibt gleich: Die Zelle erbte bisher («*») und wird fest gesetzt, "
                                    "weil sich die übergeordnete Position ändert")
                else:
                    p.regel[eig] = ("Bisheriger wirksamer E-Gov-Wert wird fest gesetzt, damit er sich durch die Änderung "
                                    "der übergeordneten Position nicht ungewollt ändert")

    # -- Federführende Organisationseinheit ---------------------------------------
    def _uebernehme_federfuehrung(self):
        """Federführende Organisationseinheit: GEVER-Wert, übersetzt in die Gruppen von E-Gov.

        Nur aktiv, wenn die Gruppen-Exporte beider Systeme vorliegen. Der E-Gov-Wert bleibt stehen, wenn
          * die GEVER-Gruppe in E-Gov keine Entsprechung hat oder die Entsprechung dort inaktiv ist;
          * E-Gov eine eigene, nur dort vorhandene Untergruppe der GEVER-Gruppe verwendet (Verfeinerung).
        """
        eig = "LeadingGroup"
        if self.regel_fuer(eig) != FEDERFUEHRUNG or eig not in self.egov.spalte or eig not in self.gever.spalte:
            return
        u = self.uebersetzung
        aliase = Counter(Export.verweis(z.get(eig))[1] for z in self.egov.positionen
                         if not leer(z.get(eig)) and z.get(eig) != STERN)
        alias = aliase.most_common(1)[0][0] if aliase else "TenantGroup"
        spaltenname = self.bezeichnung(eig)
        ohne, inaktiv = self.ohne_gruppe, self.gruppe_inaktiv
        abhilfe = ("Abhilfe: die Gruppe in E-Gov nachbilden (gleiche Kurzbezeichnung und gleiche Bezeichnung wie in GEVER, "
                   "aktiv) und die Gruppen neu aus E-Gov exportieren – oder im Blatt «Gruppen» von Hand eine E-Gov-Gruppe "
                   "zuordnen")
        for nr in self.von_oben:
            p = self.pos[nr]
            if p.gever is None:
                self._merke_geerbt(nr, p, eig)
                continue
            bisher = self.wirksam_alt(p, eig)
            bisher_tid = Export.verweis(bisher)[0] if not leer(bisher) else None
            ziel, art = bisher, None
            if p.gever is not None:
                wert = self.gever.wirksam(p.gever_tid, eig)
                if not leer(wert):
                    gever_tid = Export.verweis(wert)[0]
                    egov_tid = u.ziel(gever_tid)
                    bleibt = ("Die neue Position wird ohne federführende Organisationseinheit angelegt." if p.neu
                              else ("Die Position behält vorerst «%s»." % u.egov.kurz(bisher_tid) if bisher_tid
                                    else "Das Feld bleibt in E-Gov vorerst leer."))
                    if egov_tid is None:
                        ohne.setdefault(gever_tid, []).append(nr)
                        p.gesperrt[eig] = G_OHNE_GRUPPE
                        self.ffoe["nicht übernommen: Gruppe ohne Entsprechung in E-Gov"] += 1
                        vorschlag = (u.eintraege.get(gever_tid) or {}).get("vorschlag")
                        self.hinweis("Prüfvermerk: Gruppe ohne Entsprechung in E-Gov", p, spaltenname,
                                     "GEVER nennt «%s» (%s). Diese Gruppe gibt es in E-Gov nicht. %s %s%s."
                                     % (u.gever.kurz(gever_tid), u.gever.bezeichnung(gever_tid) or gever_tid, bleibt, abhilfe,
                                        " (Vorschlag: übergeordnete Gruppe «%s»)" % u.egov.kurz(vorschlag)
                                        if vorschlag else ""))
                    elif not u.egov.aktiv(egov_tid):
                        inaktiv.setdefault(egov_tid, []).append(nr)
                        p.gesperrt[eig] = G_GRUPPE_INAKTIV
                        self.ffoe["nicht übernommen: Gruppe in E-Gov inaktiv"] += 1
                        self.hinweis("Prüfvermerk: Gruppe in E-Gov inaktiv", p, spaltenname,
                                     "GEVER nennt «%s». Die entsprechende E-Gov-Gruppe «%s» ist inaktiv und wird deshalb "
                                     "nicht zugewiesen. %s Abhilfe: die Gruppe in E-Gov aktivieren oder im Blatt «Gruppen» "
                                     "von Hand eine andere E-Gov-Gruppe zuordnen."
                                     % (u.gever.kurz(gever_tid), u.egov.kurz(egov_tid), bleibt))
                    elif bisher_tid and bisher_tid != egov_tid and u.ist_egov_verfeinerung(bisher_tid, egov_tid):
                        p.gesperrt[eig] = G_UNTERGRUPPE
                        self.untergruppen.setdefault(bisher_tid, []).append((nr, gever_tid))
                        self.ffoe["nicht übernommen: E-Gov-eigene Untergruppe bleibt (Prüfvermerk)"] += 1
                        self.hinweis("Prüfvermerk: E-Gov-eigene Untergruppe bleibt", p, spaltenname,
                                     "GEVER nennt «%s». E-Gov verwendet «%s»%s – eine Untergruppe davon, die es nur in "
                                     "E-Gov gibt. Sie bleibt erhalten; die Position ist in E-Gov nach dem Abgleich %s. "
                                     "Bitte bei der Prüfung bestätigen, dass die Untergruppe richtig ist. Soll "
                                     "stattdessen die GEVER-Gruppe gelten: die federführende Organisationseinheit dieser "
                                     "Position in E-Gov von Hand auf «%s» setzen."
                                     % (u.gever.kurz(gever_tid), u.egov.kurz(bisher_tid),
                                        " (%s)" % u.egov.bezeichnung(bisher_tid)
                                        if u.egov.bezeichnung(bisher_tid) not in ("", None, u.egov.kurz(bisher_tid)) else "",
                                        "aktiv" if p.aktiv_neu else "inaktiv", u.egov.kurz(egov_tid)))
                    else:
                        ziel, art = "%s:%s" % (egov_tid, alias), u.eintraege[gever_tid]["art"]
            self.ziel_wirksam[(nr, eig)] = ziel
            if gleich(self.wirksam_neu(nr, eig), ziel):
                if art and gleich(bisher, ziel):
                    self.ffoe["bereits gleich"] += 1
                elif art:   # keine eigene Zelle nötig: Die Position erbt den neuen Wert der übergeordneten Position
                    self.ffoe["übernommen: in E-Gov bisher leer" if leer(bisher)
                              else "übernommen: in E-Gov bisher andere Gruppe"] += 1
                continue
            p.neu_werte[eig] = None if leer(ziel) else ziel
            if p.neu:
                self.ffoe["übernommen: neue Position"] += 1
                continue
            if art is None:
                p.regel[eig] = ("Bisheriger wirksamer E-Gov-Wert wird fest gesetzt, damit er sich durch die Änderung "
                                "der übergeordneten Position nicht ungewollt ändert")
                continue
            self.ffoe["übernommen: in E-Gov bisher leer" if leer(bisher) else "übernommen: in E-Gov bisher andere Gruppe"] += 1
            p.regel[eig] = "Federführende OE aus GEVER übernommen (Zuordnung der Gruppe: %s)" % art
            if not leer(bisher) and p.aktiv_neu and not p.kinder:
                self.hinweis("Federführung ändert an aktiver E-Gov-Position", p, spaltenname,
                             "Bisher in E-Gov: «%s» → neu aus GEVER: «%s». Bitte prüfen, welche Organisationseinheit "
                             "richtig ist (falls E-Gov: in GEVER/StrucTool korrigieren oder die Spalte ausnehmen)."
                             % (u.egov.kurz(bisher_tid), u.egov.kurz(Export.verweis(ziel)[0])))

    # -- Bilanz je Spalte: Stimmt E-Gov nach dem Abgleich mit GEVER überein? --------------------
    def _entspricht(self, eig, wert_gever, wert_egov):
        if gleich(wert_gever, wert_egov):
            return True
        if eig == "LeadingGroup" and self.uebersetzung is not None and not leer(wert_gever) and not leer(wert_egov):
            return self.uebersetzung.ziel(Export.verweis(wert_gever)[0]) == Export.verweis(wert_egov)[0]
        return False

    def _lesbar(self, eig, wert, aus_gever):
        """Kurzform eines Werts; Gruppen werden mit ihrer Kurzbezeichnung statt der TransportID genannt."""
        if eig == "LeadingGroup" and self.uebersetzung is not None and not leer(wert) and wert != STERN:
            gruppen = self.uebersetzung.gever if aus_gever else self.uebersetzung.egov
            return gruppen.kurz(Export.verweis(wert)[0])
        return kurz(wert)

    def _vergleiche_mit_gever(self):
        """Stellt je Spalte den wirksamen GEVER-Wert dem wirksamen Wert der Importdatei gegenüber und hält fest,
        weshalb eine Position (noch) abweicht. Es wird nichts geändert."""
        self.vergleich = []
        for spalte in self.egov.spalten:
            eig = spalte.eigenschaft
            regel = self.regel_fuer(eig)
            if regel in (INVERTIEREN, BEMERKUNG) or eig in ("TransportID", "TopLevelSubjectArea", "ParentSubjectArea"):
                continue
            eintrag = {"spalte": spalte, "regel": regel, "in_gever": eig in self.gever.spalte, "gleich": 0,
                       "abweichend": 0, "aktiv": 0, "gruende": Counter(), "paare": Counter(), "beispiele": {}}
            if eintrag["in_gever"]:
                for nr, p in self.pos.items():
                    if p.gever is None:
                        continue
                    wert_gever, wert_egov = self.gever.wirksam(p.gever_tid, eig), self.wirksam_neu(nr, eig)
                    if self._entspricht(eig, wert_gever, wert_egov):
                        eintrag["gleich"] += 1
                        continue
                    eintrag["abweichend"] += 1
                    if p.aktiv_neu:
                        eintrag["aktiv"] += 1
                    if eig in p.gesperrt:
                        grund = p.gesperrt[eig]
                    elif regel == IGNORIEREN:
                        grund = G_IGNORIERT
                    elif regel == NUR_NEU:
                        grund = G_NUR_NEU
                    elif regel in (BELASSEN, SCHLUESSEL):
                        grund = G_REGEL
                    elif leer(wert_gever):
                        grund = G_LEER
                    else:
                        grund = "ungeklärt"
                    eintrag["gruende"][grund] += 1
                    paar = (self._lesbar(eig, wert_gever, True) or "(leer)", self._lesbar(eig, wert_egov, False) or "(leer)")
                    eintrag["paare"][paar] += 1
                    eintrag["beispiele"].setdefault(paar, []).append(nr)
            self.vergleich.append(eintrag)

    def _melde_einstellungen(self):
        """Hinweise zu den technischen Einstellungen: Was ändert sich in E-Gov, weil der Wert neu aus GEVER
        kommt, und wo weicht die Aktenzeichenbildung (weiterhin) ab?"""
        for eintrag in self.vergleich:
            eig = eintrag["spalte"].eigenschaft
            spaltenname = eintrag["spalte"].bezeichnung
            aktenzeichen = eig in AKTENZEICHEN_EIGENSCHAFTEN
            if eintrag["regel"] == TECHNIK and eintrag["in_gever"]:
                muster, beispiele, aktiv = Counter(), {}, 0
                for nr, p in self.pos.items():
                    if p.neu:
                        continue
                    alt, neu = self.wirksam_alt(p, eig), self.wirksam_neu(nr, eig)
                    if gleich(alt, neu):
                        continue
                    paar = (kurz(alt) or "(leer)", kurz(neu) or "(leer)")
                    muster[paar] += 1
                    aktiv += 1 if p.aktiv_neu else 0
                    beispiele.setdefault(paar, ([], []))[0 if p.aktiv_neu else 1].append(nr)
                if muster:
                    paar, anzahl = muster.most_common(1)[0]
                    beispiele = dict((schluessel, erste + rest) for schluessel, (erste, rest) in beispiele.items())
                    zellen = sum(1 for p in self.pos.values() if not p.neu and eig in p.neu_werte)
                    self.hinweise.append((
                        "Aktenzeichenbildung ändert sich in E-Gov" if aktenzeichen else "Einstellung aus GEVER ändert E-Gov",
                        "", "", spaltenname,
                        "Der wirksame Wert ändert sich an %d bestehenden Positionen (%d davon in E-Gov aktiv), weil er neu "
                        "aus GEVER kommt; am häufigsten «%s» → «%s» (%d Positionen, z. B. %s). %s%sSoll E-Gov hier seine "
                        "eigenen Werte behalten: den Lauf mit --belassen %s wiederholen."
                        % (sum(muster.values()), aktiv, paar[0], paar[1], anzahl, ", ".join(beispiele[paar][:6]),
                           "Geschrieben werden dafür nur %d Zellen, die übrigen Positionen erben den Wert. " % zellen
                           if zellen != sum(muster.values()) else "",
                           "Vor dem Import prüfen, ob E-Gov bereits tiefer verschachtelte Dossiers hat. "
                           if eig == "MaxSubFileNestingLevelForFile" else "", eig)))
            if not aktenzeichen or not eintrag["in_gever"]:
                continue
            if eintrag["abweichend"]:
                paar, anzahl = eintrag["paare"].most_common(1)[0]
                self.hinweise.append((
                    "Aktenzeichenbildung weicht ab", "", "", spaltenname,
                    "Bei %d Positionen (%d davon in E-Gov aktiv) ist der wirksame Wert in GEVER ein anderer als in E-Gov, "
                    "am häufigsten GEVER «%s» gegenüber E-Gov «%s» (z. B. %s). Grund: %s. Die Spalte bestimmt die Bildung "
                    "des Aktenzeichens – bitte fachlich klären."
                    % (eintrag["abweichend"], eintrag["aktiv"], paar[0], paar[1],
                       ", ".join(eintrag["beispiele"][paar][:6]),
                       "; ".join("%s (%d)" % (grund, n) for grund, n in eintrag["gruende"].most_common()))))
            if eintrag["regel"] == TECHNIK:
                werte = Counter(anzeige(self.wirksam_neu(nr, eig)) for nr in self.pos)
                ueblich = werte.most_common(1)[0][0]
                auffaellig = [nr for nr, p in self.pos.items()
                              if p.neu and anzeige(self.wirksam_neu(nr, eig)) != ueblich]
                if auffaellig:
                    self.hinweise.append((
                        "Aktenzeichenbildung: neue Position mit abweichendem Wert", "", "", spaltenname,
                        "%d neue Positionen (%s) erhalten wie in GEVER den Wert «%s»; üblich ist in E-Gov «%s». Dossiers "
                        "an diesen Positionen bekämen ein anders gebildetes Aktenzeichen. Bitte in GEVER prüfen, ob der "
                        "Wert dort gewollt ist; eine Korrektur in GEVER wird beim nächsten Abgleich übernommen."
                        % (len(auffaellig), ", ".join(auffaellig[:8]) + (" …" if len(auffaellig) > 8 else ""),
                           anzeige(self.wirksam_neu(auffaellig[0], eig)) or "(leer)", ueblich or "(leer)")))

    # -- Hinweise ---------------------------------------------------------------
    def _sammle_hinweise(self):
        g = self.gever
        for p in self.pos.values():
            if p.gever is None:
                continue
            dossierbildung = p.gever.get("FileMappingDescription")
            if isinstance(dossierbildung, str) and MUSTER_MIGRIERT.search(dossierbildung) and not p.markierung:
                self.hinweis("GEVER-Stammdaten prüfen", p, self.gever.spalte["FileMappingDescription"].bezeichnung,
                             "Laut «%s» wurde die Position nach E-Gov migriert, sie ist in GEVER aber weder als "
                             "«E-Gov» markiert noch gesperrt (Auswahl möglich = %s). In E-Gov: %s."
                             % (self.gever.spalte["FileMappingDescription"].bezeichnung,
                                anzeige(p.gever.get("CanBeSelected")),
                                "aktiv" if (p.egov and p.egov.get("IsActive")) else "inaktiv"))
            if p.aktiv_neu and not p.neu:
                if "Name:de" in p.neu_werte:
                    self.hinweis("Titeländerung an aktiver E-Gov-Position", p, self.bezeichnung("Name:de"),
                                 "Titel bisher in E-Gov: «%s» → neu aus GEVER: «%s». Bitte prüfen, welcher "
                                 "Titel richtig ist (falls E-Gov: zuerst in GEVER/StrucTool korrigieren)."
                                 % (anzeige(p.roh_alt("Name:de")), anzeige(p.neu_werte["Name:de"])))
                if (self.regel_fuer("LeadingGroup") == BELASSEN and "LeadingGroup" in g.spalte
                        and "LeadingGroup" in self.egov.spalte):
                    ffoe_g = g.wirksam(p.gever_tid, "LeadingGroup")
                    ffoe_e = self.egov.wirksam(p.egov_tid, "LeadingGroup")
                    if not leer(ffoe_g) and not leer(ffoe_e) and not gleich(ffoe_g, ffoe_e) and not p.kinder:
                        self.hinweis("Abweichung (nicht übernommen)", p, self.bezeichnung("LeadingGroup"),
                                     "GEVER: «%s», E-Gov: «%s». Ohne Gruppen-Exporte wird die federführende "
                                     "Organisationseinheit nicht übernommen." % (kurz(ffoe_g), kurz(ffoe_e)))
        # Positionen, die es in GEVER so nicht gibt: anzeigen, nicht ändern. Positionen, bei denen sich genau
        # dasselbe ändert, stehen zusammen in einem Hinweis; Einzelheiten je Position im Blatt «Nur in E-Gov».
        gleiche = OrderedDict()
        for p in self.pos.values():
            if p.gever is None and p.erbt_neu:
                aenderung = "; ".join("%s «%s» → «%s»" % (self.bezeichnung(eig), self._lesbar(eig, alt, False) or "leer",
                                                          self._lesbar(eig, neu, False) or "leer")
                                      for eig, (alt, neu) in p.erbt_neu.items())
                gleiche.setdefault((aenderung, bool(p.aktiv_neu)), []).append(p)
        for (aenderung, aktiv), positionen in gleiche.items():
            zustand = "aktiv" if aktiv else "inaktiv"
            if len(positionen) == 1:
                p = positionen[0]
                self.hinweis("Nur in E-Gov: geerbte Werte ändern sich", p, "",
                             "Die Position gibt es nur in E-Gov; ihre Zeile bleibt unverändert. Sie erbt aber Werte von "
                             "der übergeordneten Position «%s», und die ändern sich: %s. Die Position ist in E-Gov %s. "
                             "Sollen die bisherigen Werte weiter gelten, sind sie an dieser Position in E-Gov ausdrücklich "
                             "einzutragen." % (p.eltern or "–", aenderung, zustand))
            else:
                self.hinweise.append((
                    "Nur in E-Gov: geerbte Werte ändern sich", "", "", "",
                    "%d Positionen gibt es nur in E-Gov (%s); ihre Zeilen bleiben unverändert. Sie erben aber von ihrer "
                    "übergeordneten Position, und dort ändert sich: %s. Alle sind in E-Gov %s. Sollen die bisherigen Werte "
                    "weiter gelten, sind sie an diesen Positionen in E-Gov ausdrücklich einzutragen."
                    % (len(positionen), ", ".join(q.nr for q in positionen), aenderung, zustand)))
        for p in self.pos.values():
            if p.gever is not None and p.egov is not None and p.knoten_gever != p.knoten_egov:
                kinder_g = [g.nummer[tid] for tid in g.kinder[p.gever_tid]]
                kinder_e = [self.egov.nummer[tid] for tid in self.egov.kinder[p.egov_tid]]
                if p.knoten_egov:
                    text = ("In GEVER ist das eine Endposition, in E-Gov ein Strukturknoten mit %d Unterpositionen (%s), "
                            "die es im GEVER-OS nicht gibt. Die Unterpositionen bleiben unverändert."
                            % (len(kinder_e), ", ".join(kinder_e)))
                else:
                    text = ("In GEVER ist das ein Strukturknoten, in E-Gov bisher eine Endposition. Die %d "
                            "Unterpositionen (%s) werden neu angelegt; damit wird die Position auch in E-Gov zum "
                            "Strukturknoten." % (len(kinder_g), ", ".join(kinder_g)))
                self.hinweis("Struktur verschieden", p, "", text)
        for spalte in self.egov.spalten:
            if spalte.eigenschaft not in SPALTENREGELN:
                self.hinweise.append((
                    "Spalte ohne Regel", "", "", spalte.bezeichnung,
                    "Für diese Spalte des E-Gov-Exports (%s) ist im Werkzeug noch keine Regel festgelegt. Sie bleibt in "
                    "E-Gov unverändert; neue Positionen erhalten den dort üblichen Wert. Bitte melden, damit die Regel "
                    "ergänzt wird." % spalte.technisch))
        # Informationen, die E-Gov nicht aufnehmen kann
        for spalte in g.spalten:
            if spalte.eigenschaft in self.egov.spalte:
                continue
            gefuellt = [z for z in g.positionen if not leer(z.get(spalte.eigenschaft)) and z.get(spalte.eigenschaft) != STERN]
            if gefuellt:
                werte = Counter(anzeige(z.get(spalte.eigenschaft)) for z in gefuellt)
                beispiel = ", ".join("«%s» (%d)" % (w if len(w) < 60 else w[:57] + "…", n) for w, n in werte.most_common(3))
                self.hinweise.append((
                    "Nicht übertragbar", "", "", spalte.bezeichnung,
                    "Diese GEVER-Spalte gibt es in E-Gov nicht (%s). %d Positionen haben einen eigenen Wert, "
                    "häufigste Werte: %s." % (spalte.technisch, len(gefuellt), beispiel)))
        if self.uebersetzung is None and "LeadingGroup" in g.spalte and "LeadingGroup" in self.egov.spalte:
            self.hinweise.append((
                "Federführung nicht übernommen", "", "", self.bezeichnung("LeadingGroup"),
                "Die federführende Organisationseinheit bleibt, wie sie in E-Gov ist, weil keine Gruppen-Exporte "
                "angegeben wurden. Mit den Gruppen-Exporten beider Systeme (--gruppen-gever, --gruppen-egov bzw. "
                "Ablage im Ordner «eingang») wird sie aus GEVER übernommen."))
        for eig, anzahl in self.egov_wert_bleibt.items():
            self.hinweise.append((
                "E-Gov-Wert bleibt erhalten", "", "", self.bezeichnung(eig),
                "Bei %d Positionen ist der GEVER-Wert leer, E-Gov hat aber einen Wert. Dieser wird NICHT gelöscht "
                "(Grundsatz: ein leerer GEVER-Wert überschreibt nichts)." % anzahl))

    # -- Zusammenstellung der Änderungen ----------------------------------------
    def _sammle_aenderungen(self):
        self.aenderungen = []   # dict je geänderter Zelle (nur bestehende Positionen)
        for nr, p in self.pos.items():
            if p.neu:
                continue
            for eig in list(p.neu_werte):
                if eig not in self.egov.spalte:
                    del p.neu_werte[eig]
                    continue
                alt, neu = p.roh_alt(eig), p.neu_werte[eig]
                if gleich(alt, neu):
                    del p.neu_werte[eig]
                    continue
                self.aenderungen.append({
                    "pos": p, "eig": eig, "alt": alt, "neu": neu,
                    "wirksam_alt": self.wirksam_alt(p, eig), "wirksam_neu": self.wirksam_neu(nr, eig),
                    "regel": p.regel.get(eig, ""),
                })
        self.neue = [p for p in self.pos.values() if p.neu]
        self.neue.sort(key=lambda p: (p.tiefe, nummernschluessel(p.nr)))
        self.konflikte = [p for p in self.pos.values() if p.konflikt]
        self.offene_konflikte = [p for p in self.konflikte if p.entscheid is None]
        self.nur_egov = [p for p in self.pos.values() if p.gever is None]
        self.statuswechsel = []
        for p in self.pos.values():
            aktiv_alt = p.egov.get("IsActive") if p.egov else None
            auswahl_alt = p.egov.get("CanBeSelected") if p.egov else None
            aktiv_neu = p.neu_werte.get("IsActive", aktiv_alt)
            auswahl_neu = p.neu_werte.get("CanBeSelected", auswahl_alt)
            if p.neu or not gleich(aktiv_alt, aktiv_neu) or not gleich(auswahl_alt, auswahl_neu):
                self.statuswechsel.append((p, aktiv_alt, aktiv_neu, auswahl_alt, auswahl_neu))

    # -- Kennzahlen -------------------------------------------------------------
    def aktion(self, p):
        if p.neu:
            return "neu anlegen (%s)" % ("aktiv" if p.aktiv_neu else "inaktiv")
        if "IsActive" in p.neu_werte:
            return "aktivieren" if p.neu_werte["IsActive"] else "deaktivieren"
        if p.konflikt and p.entscheid is None:
            return "Konflikt – Status unverändert"
        if p.gever is None:
            if len(p.erbt_neu) == 1:
                return "nur in E-Gov – Zeile unverändert, 1 geerbter Wert ändert sich"
            return ("nur in E-Gov – Zeile unverändert, %d geerbte Werte ändern sich" % len(p.erbt_neu) if p.erbt_neu
                    else "nur in E-Gov – unverändert")
        if p.neu_werte:
            return "Metadaten anpassen"
        return "unverändert"


# =============================================================================
# 7. Importdatei schreiben (gezielte Änderung des E-Gov-Exports auf Textebene)
# =============================================================================

class ImportdateiSchreiber:
    """Schreibt die E-Gov-Importdatei.

    Grundsatz: Der E-Gov-Export wird nicht neu erzeugt, sondern gezielt geändert.
    Nur die betroffenen Zellen im Blatt «Ordnungsposition» werden ersetzt, neue
    Zeilen angehängt und neue Texte an die Zeichenkettentabelle angefügt. Alle
    anderen Teile der Datei bleiben bytegenau wie von Acta Nova exportiert.
    """

    def __init__(self, export):
        self.export = export
        self.mappe = export.mappe
        self.blattname = export.blatt_positionen
        self.teil = self.mappe.teil_von_blatt(self.blattname)
        self.xml = self.mappe.teile[self.teil].decode("utf-8")
        self.p = self._praefix(self.xml, "worksheet")
        self.neue_strings = []
        self.neue_zeilen = 0
        self._zerlege()
        self._lese_sst()
        self._bestimme_stile()

    @staticmethod
    def _praefix(xml, wurzel):
        treffer = re.search(r"<((?:[A-Za-z_][\w.\-]*:)?)%s[\s>]" % wurzel, xml)
        if not treffer:
            raise Abbruch("Unerwarteter Aufbau der Excel-Datei (Element «%s» nicht gefunden)." % wurzel)
        return treffer.group(1)

    def _format_fehler(self, detail):
        return Abbruch(
            "Das Blatt «%s» im E-Gov-Export hat einen unerwarteten inneren Aufbau (%s). Bitte den Export "
            "unverändert verwenden, so wie er aus Acta Nova heruntergeladen wurde (nicht in Excel öffnen und "
            "speichern)." % (self.blattname, detail))

    def _zerlege(self):
        p = re.escape(self.p)
        treffer = re.search(r"<%ssheetData>(.*)</%ssheetData>" % (p, p), self.xml, re.S)
        if not treffer:
            raise self._format_fehler("sheetData fehlt")
        self.kopf, self.fuss, innen = self.xml[:treffer.start(1)], self.xml[treffer.end(1):], treffer.group(1)
        re_zeile = re.compile(r"<%srow\b([^>]*?)(/>|>(.*?)</%srow>)" % (p, p), re.S)
        re_zelle = re.compile(r"<%sc\b([^>]*?)(/>|>(.*?)</%sc>)" % (p, p), re.S)
        self.zeilen = OrderedDict()
        position = 0
        for zt in re_zeile.finditer(innen):
            if zt.start() != position:
                raise self._format_fehler("Text zwischen Zeilen")
            position = zt.end()
            attribute = zt.group(1)
            nummer = re.search(r'\br="(\d+)"', attribute)
            if not nummer:
                raise self._format_fehler("Zeile ohne Nummer")
            inhalt = zt.group(3) or ""
            zellen, zpos = [], 0
            for ct in re_zelle.finditer(inhalt):
                if ct.start() != zpos:
                    raise self._format_fehler("Text zwischen Zellen")
                zpos = ct.end()
                ref = re.search(r'\br="([A-Z]+)\d+"', ct.group(1))
                if not ref:
                    raise self._format_fehler("Zelle ohne Bezug")
                zellen.append([spalten_index(ref.group(1)), ct.group(0)])
            if zpos != len(inhalt):
                raise self._format_fehler("unbekannter Zellinhalt")
            self.zeilen[int(nummer.group(1))] = {"attr": attribute.rstrip(), "zellen": zellen,
                                                 "roh": zt.group(0), "geaendert": False}
        if position != len(innen):
            raise self._format_fehler("unbekannter Inhalt nach den Zeilen")
        if not self.zeilen:
            raise self._format_fehler("keine Zeilen")

    def _lese_sst(self):
        teil = self.mappe.sst_teil
        if not teil or teil not in self.mappe.teile:
            raise self._format_fehler("Zeichenkettentabelle fehlt")
        self.sst_xml = self.mappe.teile[teil].decode("utf-8")
        self.sp = self._praefix(self.sst_xml, "sst")
        sp = re.escape(self.sp)
        eintraege = re.findall(r"<%ssi>.*?</%ssi>|<%ssi\s*/>" % (sp, sp, sp), self.sst_xml, re.S)
        if len(eintraege) != len(self.mappe.sst):
            raise self._format_fehler("Zeichenkettentabelle nicht lesbar")
        einfach = re.compile(r"^<%ssi><%st(?: xml:space=\"preserve\")?>[^<]*</%st></%ssi>$" % (sp, sp, sp, sp), re.S)
        self.sst_index = {}
        for index, (roh, text) in enumerate(zip(eintraege, self.mappe.sst)):
            if einfach.match(roh) and text not in self.sst_index:
                self.sst_index[text] = index   # nur einfache Einträge wiederverwenden (keine Rich-Text-Kopfzeilen)

    def _bestimme_stile(self):
        p = re.escape(self.p)
        re_wert = re.compile(r"<%sv>(.*?)</%sv>" % (p, p), re.S)
        zaehler = {"normal": Counter(), "stern": Counter(), "umbruch": Counter(), "datum": Counter()}
        for nummer, zeile in self.zeilen.items():
            if nummer == 1:
                continue
            for _spalte, roh in zeile["zellen"]:
                kopf = roh[:roh.find(">")]
                stil = re.search(r'\bs="(\d+)"', kopf)
                stil = int(stil.group(1)) if stil else 0
                typ = re.search(r'\bt="(\w+)"', kopf)
                typ = typ.group(1) if typ else None
                wert = re_wert.search(roh)
                if wert is None:
                    continue
                if typ == "s":
                    text = self.mappe.sst[int(wert.group(1))]
                    art = "stern" if text == STERN else ("umbruch" if "\n" in text else "normal")
                elif typ in ("b", "n"):
                    art = "normal"
                elif typ is None:
                    art = "datum" if stil in self.mappe.datumsstile else "normal"
                else:
                    continue
                zaehler[art][stil] += 1

        def haeufigster(art, ersatz):
            return zaehler[art].most_common(1)[0][0] if zaehler[art] else ersatz

        self.s_normal = haeufigster("normal", 0)
        self.s_stern = haeufigster("stern", self.s_normal)
        self.s_umbruch = haeufigster("umbruch", self.s_normal)
        self.s_datum = haeufigster("datum", min(self.mappe.datumsstile) if self.mappe.datumsstile else None)

    # -- Zellen -------------------------------------------------------------------
    def _sst_nummer(self, text):
        if text not in self.sst_index:
            self.sst_index[text] = len(self.mappe.sst) + len(self.neue_strings)
            self.neue_strings.append(text)
        return self.sst_index[text]

    def _zelle(self, spalte, zeile, wert):
        p = self.p
        ref = "%s%d" % (spalten_buchstabe(spalte), zeile)
        if wert is None or (isinstance(wert, str) and wert == ""):
            return ""
        if isinstance(wert, bool):
            return '<%sc r="%s" s="%d" t="b"><%sv>%d</%sv></%sc>' % (p, ref, self.s_normal, p, 1 if wert else 0, p, p)
        if isinstance(wert, dt.datetime):
            if self.s_datum is None:
                raise Abbruch("Der E-Gov-Export enthält kein Datumsformat – Datumswert kann nicht geschrieben werden.")
            tage = (wert - EXCEL_NULLDATUM).total_seconds() / 86400.0
            if self.mappe.date1904:
                tage -= 1462
            text = str(int(tage)) if float(tage).is_integer() else repr(tage)
            return '<%sc r="%s" s="%d"><%sv>%s</%sv></%sc>' % (p, ref, self.s_datum, p, text, p, p)
        if isinstance(wert, (int, float)):
            text = str(int(wert)) if float(wert).is_integer() else repr(float(wert))
            return '<%sc r="%s" s="%d" t="n"><%sv>%s</%sv></%sc>' % (p, ref, self.s_normal, p, text, p, p)
        text = str(wert)
        stil = self.s_stern if text == STERN else (self.s_umbruch if "\n" in text else self.s_normal)
        return '<%sc r="%s" s="%d" t="s"><%sv>%d</%sv></%sc>' % (p, ref, stil, p, self._sst_nummer(text), p, p)

    def setze(self, zeile, spalte, wert):
        eintrag = self.zeilen[zeile]
        neu = self._zelle(spalte, zeile, wert)
        zellen = eintrag["zellen"]
        for index, (vorhandene_spalte, _roh) in enumerate(zellen):
            if vorhandene_spalte == spalte:
                if neu:
                    zellen[index][1] = neu
                else:
                    del zellen[index]
                break
            if vorhandene_spalte > spalte:
                if neu:
                    zellen.insert(index, [spalte, neu])
                break
        else:
            if neu:
                zellen.append([spalte, neu])
        eintrag["geaendert"] = True

    def neue_zeile(self, werte):
        """werte: dict Spaltenindex -> Wert. Liefert die neue Zeilennummer."""
        letzte = max(self.zeilen)
        nummer = letzte + 1
        attribute = re.sub(r'\br="\d+"', 'r="%d"' % nummer, self.zeilen[letzte]["attr"])
        zellen = []
        for spalte in sorted(werte):
            roh = self._zelle(spalte, nummer, werte[spalte])
            if roh:
                zellen.append([spalte, roh])
        self.zeilen[nummer] = {"attr": attribute, "zellen": zellen, "roh": None, "geaendert": True}
        self.neue_zeilen += 1
        return nummer

    # -- Ausgabe --------------------------------------------------------------------
    def _blatt_xml(self):
        p = self.p
        teile = []
        for nummer, zeile in self.zeilen.items():
            if not zeile["geaendert"]:
                teile.append(zeile["roh"])
            else:
                teile.append("<%srow%s>%s</%srow>" % (p, zeile["attr"], "".join(roh for _s, roh in zeile["zellen"]), p))
        kopf, fuss = self.kopf, self.fuss
        if self.neue_zeilen:
            letzte = str(max(self.zeilen))
            pe = re.escape(p)
            kopf = re.sub(r'(<%sdimension ref="[A-Z]+\d+:[A-Z]+)\d+(")' % pe, lambda m: m.group(1) + letzte + m.group(2), kopf, count=1)
            fuss = re.sub(r'(<%sautoFilter ref="[A-Z]+\d+:[A-Z]+)\d+(")' % pe, lambda m: m.group(1) + letzte + m.group(2), fuss, count=1)
        return kopf + "".join(teile) + fuss

    def _sst_neu(self):
        if not self.neue_strings:
            return self.sst_xml
        sp = self.sp
        eintraege = []
        for text in self.neue_strings:
            inhalt = xml_text(text).replace("\n", "\r\n")
            attribut = ' xml:space="preserve"' if (text != text.strip() or "  " in text) else ""
            eintraege.append("<%ssi><%st%s>%s</%st></%ssi>" % (sp, sp, attribut, inhalt, sp, sp))
        ende = self.sst_xml.rfind("</%ssst>" % sp)
        if ende < 0:
            raise self._format_fehler("Ende der Zeichenkettentabelle nicht gefunden")
        xml = self.sst_xml[:ende] + "".join(eintraege) + self.sst_xml[ende:]
        anzahl = len(self.neue_strings)
        kopf_ende = xml.find(">", xml.find("<%ssst" % sp))
        kopf = xml[:kopf_ende]
        kopf = re.sub(r'\b(count|uniqueCount)="(\d+)"', lambda m: '%s="%d"' % (m.group(1), int(m.group(2)) + anzahl), kopf)
        return kopf + xml[kopf_ende:]

    def _workbook_neu(self):
        xml = self.mappe.teile[self.mappe.wb_teil].decode("utf-8")
        if not self.neue_zeilen:
            return xml
        letzte = str(max(self.zeilen))
        name = re.escape(xml_text(self.blattname))
        muster = re.compile(r"(<[^>]*name=\"_xlnm\._FilterDatabase\"[^>]*>(?:'|&apos;)?%s(?:'|&apos;)?!\$[A-Z]+\$\d+:\$[A-Z]+\$)\d+(<)" % name)
        return muster.sub(lambda m: m.group(1) + letzte + m.group(2), xml, count=1)

    def schreibe(self, pfad):
        ersetzt = {
            self.teil: self._blatt_xml().encode("utf-8"),
            self.mappe.sst_teil: self._sst_neu().encode("utf-8"),
            self.mappe.wb_teil: self._workbook_neu().encode("utf-8"),
        }
        with zipfile.ZipFile(str(pfad), "w") as paket:
            for info in self.mappe.infos:
                daten = ersetzt.get(info.filename, self.mappe.teile[info.filename])
                neu = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                neu.compress_type = info.compress_type
                neu.external_attr = info.external_attr
                neu.create_system = info.create_system
                paket.writestr(neu, daten)
        return set(ersetzt)


def schreibe_importdatei(abgleich, pfad):
    """Wendet alle Änderungen des Abgleichs auf den E-Gov-Export an."""
    egov = abgleich.egov
    schreiber = ImportdateiSchreiber(egov)
    for p in abgleich.pos.values():
        if p.neu:
            continue
        p.zeile_neu = p.egov["_zeile"]
        for eig, wert in p.neu_werte.items():
            schreiber.setze(p.egov["_zeile"], egov.spalte[eig].index, wert)
    for p in abgleich.neue:
        p.zeile_neu = schreiber.neue_zeile(dict((egov.spalte[eig].index, wert) for eig, wert in p.neu_werte.items()))
    geaenderte_teile = schreiber.schreibe(pfad)
    return schreiber, geaenderte_teile


# =============================================================================
# 8. Selbsttests: die geschriebene Importdatei wird wieder eingelesen und geprüft
# =============================================================================

def selbsttests(abgleich, import_pfad, geaenderte_teile):
    """Liefert Liste (Name, bestanden, Detail)."""
    g, e = abgleich.gever, abgleich.egov
    ergebnisse = []

    def test(name, fehler):
        fehler = list(fehler)
        detail = "in Ordnung" if not fehler else "%d Abweichung(en): %s" % (len(fehler), "; ".join(fehler[:5]))
        ergebnisse.append((name, not fehler, detail))

    try:
        aus = Export(import_pfad)
    except Abbruch as fehler:
        return [("Importdatei lässt sich wieder einlesen", False, str(fehler))]
    ergebnisse.append(("Importdatei lässt sich wieder einlesen", True, "in Ordnung"))

    # T1 Paket: alle nicht betroffenen Teile bytegenau
    fehler = []
    if list(aus.mappe.teile) != list(e.mappe.teile):
        fehler.append("Liste der Paketteile weicht ab")
    for name, daten in e.mappe.teile.items():
        if name not in geaenderte_teile and aus.mappe.teile.get(name) != daten:
            fehler.append("Teil %s verändert" % name)
    test("Alle übrigen Bestandteile der Datei sind bytegenau wie im E-Gov-Export", fehler)

    # T2 Kopfzeilen und übrige Blätter
    fehler = []
    if aus.mappe.blattnamen() != e.mappe.blattnamen():
        fehler.append("Arbeitsblätter weichen ab")
    else:
        for blatt in e.mappe.blattnamen():
            alt, neu = e.mappe.zellen(blatt), aus.mappe.zellen(blatt)
            if blatt == e.blatt_positionen:
                if alt.get(1) != neu.get(1):
                    fehler.append("Kopfzeile «%s» verändert" % blatt)
            elif alt != neu:
                fehler.append("Blatt «%s» verändert" % blatt)
    test("Kopfzeilen und die Blätter Inhalt/Hierarchie/Standard sind unverändert", fehler)

    # T3 TransportIDs und Struktur der bestehenden Positionen
    fehler = []
    alt_liste, neu_liste = e.positionen, aus.positionen
    if len(neu_liste) != len(alt_liste) + len(abgleich.neue):
        fehler.append("Zeilenzahl %d statt %d" % (len(neu_liste), len(alt_liste) + len(abgleich.neue)))
    for alt, neu in zip(alt_liste, neu_liste):
        if alt["_zeile"] != neu["_zeile"]:
            fehler.append("Zeile %d verschoben" % alt["_zeile"])
            break
        for eig in ("TransportID", "TopLevelSubjectArea", "ParentSubjectArea"):
            if not gleich(alt.get(eig), neu.get(eig)):
                fehler.append("Zeile %d: %s verändert" % (alt["_zeile"], eig))
    for alt in alt_liste:   # Kurzbezeichnung und Trennzeichen dürfen sich ändern, die Positionsnummer nie
        tid = alt["TransportID"]
        if aus.nummer.get(tid) != e.nummer[tid]:
            fehler.append("Positionsnummer «%s» lautet neu «%s»" % (e.nummer[tid], aus.nummer.get(tid)))
    test("TransportID, übergeordnete Position und Positionsnummer aller bestehenden E-Gov-Positionen sind erhalten "
         "(gleiche Zeile)", fehler)

    # T4 Eltern vor Kindern, Nummern
    fehler = []
    gesehen = set()
    for zeile in aus.positionen:
        eltern = aus.eltern[zeile["TransportID"]]
        if eltern is not None and eltern not in gesehen:
            fehler.append("Zeile %d steht vor ihrer übergeordneten Position" % zeile["_zeile"])
        gesehen.add(zeile["TransportID"])
    for nr, p in abgleich.pos.items():
        if aus.tid_von_nummer.get(nr) != p.egov_tid:
            fehler.append("Position %s fehlt oder hat falsche TransportID" % nr)
    if len(aus.tid_von_nummer) != len(abgleich.pos):
        fehler.append("Anzahl Positionen %d statt %d" % (len(aus.tid_von_nummer), len(abgleich.pos)))
    test("Jede Position ist genau einmal vorhanden; übergeordnete Positionen stehen vor ihren Unterpositionen", fehler)

    # T5 Alle GEVER-Positionen vorhanden
    fehler = ["%s fehlt" % nr for nr in g.tid_von_nummer if nr not in aus.tid_von_nummer and nr not in abgleich.nicht_angelegt]
    test("Alle GEVER-Positionen sind in der Importdatei vorhanden", fehler)

    # T6 Metadaten und technische Einstellungen: wirksamer Wert = GEVER (bzw. unverändert, wo GEVER nichts vorgibt)
    fehler, fehler_bleibt = [], []
    for nr, p in abgleich.pos.items():
        for eig in abgleich.eig_uebernehmen:
            ist = aus.wirksam(p.egov_tid, eig)
            gever_wert = g.wirksam(p.gever_tid, eig) if p.gever is not None else None
            if p.gever is None:
                pass   # nur in E-Gov: Zeile unverändert (eigener Test); ein geerbter Wert folgt der übergeordneten Position
            elif not leer(gever_wert) and eig not in p.gesperrt:
                if not gleich(ist, gever_wert):
                    fehler.append("%s/%s: «%s» statt «%s»" % (nr, eig, kurz(ist), kurz(gever_wert)))
            elif leer(gever_wert) and (p.egov is None or eig in AUCH_LEER):
                if not leer(ist):
                    fehler_bleibt.append("%s/%s: in GEVER leer, in der Importdatei «%s»" % (nr, eig, kurz(ist)))
            elif p.egov is not None:
                bisher = e.wirksam(p.egov_tid, eig)
                if not gleich(ist, bisher):
                    fehler_bleibt.append("%s/%s: «%s» statt bisher «%s»" % (nr, eig, kurz(ist), kurz(bisher)))
            if not gleich(ist, abgleich.ziel_wirksam.get((nr, eig))):
                fehler.append("%s/%s: weicht vom berechneten Ziel ab" % (nr, eig))
    if abgleich.regel_fuer("LeadingGroup") == FEDERFUEHRUNG and "LeadingGroup" in e.spalte:
        u = abgleich.uebersetzung   # federführende Organisationseinheit über die Gruppen-Übersetzung
        for nr, p in abgleich.pos.items():
            ist = aus.wirksam(p.egov_tid, "LeadingGroup")
            ist_tid = Export.verweis(ist)[0] if not leer(ist) else None
            if not gleich(ist, abgleich.ziel_wirksam.get((nr, "LeadingGroup"))):
                fehler.append("%s/LeadingGroup: weicht vom berechneten Ziel ab" % nr)
            wert_gever = g.wirksam(p.gever_tid, "LeadingGroup") if p.gever is not None else None
            if p.gever is not None and not leer(wert_gever) and "LeadingGroup" not in p.gesperrt:
                if ist_tid != u.ziel(Export.verweis(wert_gever)[0]):
                    fehler.append("%s/LeadingGroup: «%s» statt Entsprechung von «%s»" % (nr, kurz(ist), kurz(wert_gever)))
            elif p.gever is not None:
                bisher = e.wirksam(p.egov_tid, "LeadingGroup") if p.egov is not None else None
                if not gleich(ist, bisher):
                    fehler_bleibt.append("%s/LeadingGroup: «%s» statt bisher «%s»" % (nr, kurz(ist), kurz(bisher)))
            geschrieben = aus.zeile_von_tid[p.egov_tid].get("LeadingGroup")
            if not leer(geschrieben) and geschrieben != STERN and "LeadingGroup" in p.neu_werte:
                if Export.verweis(geschrieben)[0] not in u.egov.gruppen or not u.egov.aktiv(Export.verweis(geschrieben)[0]):
                    fehler.append("%s/LeadingGroup: Gruppe «%s» gibt es in E-Gov nicht oder sie ist inaktiv" % (nr, kurz(geschrieben)))
    test("Metadaten und technische Einstellungen: wirksamer Wert in der Importdatei = wirksamer GEVER-Wert", fehler)
    test("Wo GEVER nichts vorgibt oder E-Gov den Wert nicht aufnehmen kann, bleibt der wirksame E-Gov-Wert gleich "
         "(«Gültig bis»: wie in GEVER leer)", fehler_bleibt)
    if abgleich.uebersetzung is not None:
        ergebnisse.append(("Federführende Organisationseinheit: nur Gruppen, die es in E-Gov gibt und die dort aktiv sind",
                           not any("LeadingGroup" in text for text in fehler + fehler_bleibt),
                           "in Ordnung" if not any("LeadingGroup" in text for text in fehler + fehler_bleibt)
                           else "siehe die beiden Tests oben"))

    # T7 Nicht zu übernehmende Spalten bestehender Positionen unverändert
    fehler = []
    for alt, neu in zip(alt_liste, neu_liste):
        for spalte in e.spalten:
            eig = spalte.eigenschaft
            if (abgleich.regel_fuer(eig) in (BELASSEN, SCHLUESSEL, NUR_NEU, IGNORIEREN)
                    and not gleich(alt.get(eig), neu.get(eig))):
                fehler.append("Zeile %d/%s" % (alt["_zeile"], eig))
    for nr, p in abgleich.pos.items():
        if p.egov is None:
            continue
        for spalte in e.spalten:
            eig = spalte.eigenschaft
            if (abgleich.regel_fuer(eig) in (BELASSEN, NUR_NEU, IGNORIEREN)
                    and not gleich(e.wirksam(p.egov_tid, eig), aus.wirksam(p.egov_tid, eig))):
                fehler.append("%s/%s wirksam verändert" % (nr, eig))
    test("Spalten, die in E-Gov bleiben (Identität, «Gültig von», Vorlagen, ausgenommene Spalten), sind unverändert", fehler)

    # T7a Positionen, die es nur in E-Gov gibt: ganze Zeile unverändert
    fehler = []
    for nr, p in abgleich.pos.items():
        if p.gever is not None or p.egov is None:
            continue
        alt, neu = e.zeile_von_tid[p.egov_tid], aus.zeile_von_tid[p.egov_tid]
        for spalte in e.spalten:
            eig = spalte.eigenschaft
            entschieden = p.entscheid is not None and eig in ("IsActive", "CanBeSelected", "Remark")
            if not gleich(alt.get(eig), neu.get(eig)) and not entschieden:
                fehler.append("%s/%s" % (nr, eig))
    test("Positionen, die es nur in E-Gov gibt, sind unverändert (ausser nach ausdrücklichem Entscheid)", fehler)

    # T7b Schutzregel: nichts aus GEVER schränkt eine in E-Gov aktive Position ein
    fehler = []
    for nr, p in abgleich.pos.items():
        zeile = aus.zeile_von_tid.get(p.egov_tid)
        if zeile is None or zeile.get("IsActive") is not True:
            continue
        if "IsHidden" in e.spalte:
            vorher = e.wirksam(p.egov_tid, "IsHidden") if p.egov is not None else None
            if aus.wirksam(p.egov_tid, "IsHidden") is True and vorher is not True:
                fehler.append("%s: aktiv, aber neu versteckt" % nr)
        if p.egov is None:
            continue
        for eig, spaeter in (("ValidFrom", True), ("ValidTo", False)):
            if eig not in e.spalte:
                continue
            vorher, nachher = e.wirksam(p.egov_tid, eig), aus.wirksam(p.egov_tid, eig)
            if gleich(vorher, nachher) or not isinstance(nachher, dt.datetime):
                continue
            if not isinstance(vorher, dt.datetime) or (nachher > vorher if spaeter else nachher < vorher):
                fehler.append("%s: «%s» verkürzt die Gültigkeit (%s statt %s)"
                              % (nr, e.spalte[eig].bezeichnung, anzeige(nachher), anzeige(vorher) or "leer"))
    test("Schutzregel: Keine in E-Gov aktive Position wird versteckt oder in ihrer Gültigkeit verkürzt", fehler)

    # T8 Genau die geplanten Zellen wurden geändert
    fehler = []
    geplant = set((a["pos"].egov["_zeile"], a["eig"]) for a in abgleich.aenderungen)
    tatsaechlich = set()
    for alt, neu in zip(alt_liste, neu_liste):
        for spalte in e.spalten:
            if not gleich(alt.get(spalte.eigenschaft), neu.get(spalte.eigenschaft)):
                tatsaechlich.add((alt["_zeile"], spalte.eigenschaft))
    for zeile, eig in sorted(geplant ^ tatsaechlich)[:20]:
        fehler.append("Zeile %d/%s" % (zeile, eig))
    for a in abgleich.aenderungen:
        neu = aus.zeile_von_tid[a["pos"].egov_tid].get(a["eig"])
        if not gleich(neu, a["neu"]):
            fehler.append("%s/%s: geschrieben «%s» statt «%s»" % (a["pos"].nr, a["eig"], anzeige(neu), anzeige(a["neu"])))
    test("Es wurden genau die im Prüfbericht aufgeführten Zellen geändert", fehler)

    # T9 Aktivierungsregeln
    fehler = []
    for nr, p in abgleich.pos.items():
        zeile = aus.zeile_von_tid.get(p.egov_tid)
        if zeile is None:
            continue
        aktiv, auswahl = zeile.get("IsActive"), zeile.get("CanBeSelected")
        if not isinstance(aktiv, bool) or not isinstance(auswahl, bool):
            fehler.append("%s: Aktiv/Auswahl nicht Ja/Nein" % nr)
            continue
        if aktiv and p.eltern is not None:
            eltern = abgleich.pos[p.eltern]
            oben = aus.zeile_von_tid[eltern.egov_tid]
            if not oben.get("IsActive") and not (eltern.fuehrung == F_NUR_EGOV and eltern.entscheid is None):
                fehler.append("%s aktiv, aber übergeordnete Position %s inaktiv" % (nr, p.eltern))
        if p.fuehrung == F_EGOV and not (aktiv and auswahl):
            fehler.append("%s: E-Gov führt, ist aber nicht aktiv und wählbar" % nr)
        if p.fuehrung in (F_GEVER, F_GESPERRT, F_INAKTIV) and aktiv and not p.konflikt and not p.kinder:
            fehler.append("%s: GEVER führt, ist aber aktiv" % nr)
        if p.fuehrung == F_STRUKTUR and auswahl and not p.konflikt:
            fehler.append("%s: Strukturknoten ist wählbar" % nr)
        if p.entscheid == E_GEVER and aktiv and not any(abgleich.pos[k].aktiv_neu for k in p.kinder):
            fehler.append("%s: Entscheid «GEVER führt», ist aber aktiv" % nr)
        if p.entscheid == E_EGOV and not (aktiv and auswahl):
            fehler.append("%s: Entscheid «E-Gov führt», ist aber nicht aktiv und wählbar" % nr)
    test("Invertierung: E-Gov-geführte Positionen aktiv und wählbar, GEVER-geführte inaktiv, Knoten folgerichtig", fehler)

    # T10 Kein Hinweis auf die Fachapplikation in den E-Gov-Bemerkungen
    fehler = []
    for zeile in aus.positionen:
        bemerkung = zeile.get("Remark")
        if isinstance(bemerkung, str) and MUSTER_HINWEIS_FACHAPP.search(bemerkung):
            fehler.append("Zeile %d" % zeile["_zeile"])
    test("Keine Bemerkung «… in der Fachapplikation E-Gov geführt» in der Importdatei", fehler)

    # T11 Datentypen je Spalte (massgebend ist E-Gov; hat E-Gov in einer Spalte noch nie einen Wert, dann GEVER)
    def echte_typen(export, eig):
        typen = set()
        for quelle in (export.positionen, [export.hierarchie], [export.standard]):
            for zeile in quelle:
                wert = zeile.get(eig) if zeile else None
                if wert is not None and wert != STERN:
                    typen.add(type(wert))
        return typen

    fehler = []
    for spalte in e.spalten:
        eig = spalte.eigenschaft
        erlaubt = echte_typen(e, eig) or (echte_typen(g, eig) if eig in g.spalte else set())
        if int in erlaubt or float in erlaubt:
            erlaubt |= set([int, float])
        for zeile in neu_liste:
            wert = zeile.get(eig)
            if wert is None or wert == STERN:
                continue
            if type(wert) not in erlaubt:
                fehler.append("Zeile %d/%s: Typ %s" % (zeile["_zeile"], eig, type(wert).__name__))
                break
    test("Datentypen je Spalte entsprechen dem Export (Ja/Nein, Zahl, Datum, Text)", fehler)

    return ergebnisse


# =============================================================================
# 9. Prüfbericht (einfache Excel-Datei, nur Standardbibliothek)
# =============================================================================

# Zellstile des Prüfberichts
S_NORMAL, S_KOPF, S_TITEL, S_FETT, S_GUT, S_WARNUNG, S_FEHLER, S_EINGABE, S_TEXT, S_GRAU, S_INFO, S_PROZENT = range(12)


class Z:
    """Zelle mit ausdrücklichem Stil."""

    def __init__(self, wert, stil=S_NORMAL):
        self.wert, self.stil = wert, stil


class Formel:
    """Zelle mit Excel-Formel. Das Ergebnis wird mitgeschrieben, damit die Datei auch ohne Neuberechnung stimmt."""

    def __init__(self, formel, ergebnis, stil=S_NORMAL):
        self.formel, self.ergebnis, self.stil = formel, ergebnis, stil


class Berichtsmappe:
    """Minimaler Excel-Schreiber für den Prüfbericht (Text als Inline-Zeichenketten)."""

    def __init__(self):
        self.blaetter = []

    def blatt(self, name, zeilen, breiten, kopfzeile=True, filter=True, auswahl=None, textspalten=()):
        """auswahl: (Spaltenindex, [Werte]) für eine Auswahlliste."""
        self.blaetter.append({"name": name[:31], "zeilen": zeilen, "breiten": breiten, "kopfzeile": kopfzeile,
                              "filter": filter and kopfzeile, "auswahl": auswahl, "textspalten": set(textspalten)})

    @staticmethod
    def _zelle(ref, wert, stil):
        if isinstance(wert, Formel):
            ergebnis = repr(wert.ergebnis) if isinstance(wert.ergebnis, float) else wert.ergebnis
            return '<c r="%s" s="%d"><f>%s</f><v>%s</v></c>' % (ref, wert.stil, xml_text(wert.formel), ergebnis)
        if isinstance(wert, Z):
            wert, stil = wert.wert, wert.stil
        if wert is None or wert == "":
            return '<c r="%s" s="%d"/>' % (ref, stil) if stil != S_NORMAL else ""
        if isinstance(wert, bool):
            wert = "Ja" if wert else "Nein"
        if isinstance(wert, (int, float)):
            return '<c r="%s" s="%d"><v>%s</v></c>' % (ref, stil, repr(wert) if isinstance(wert, float) else wert)
        text = anzeige(wert)
        if len(text) > 32000:
            text = text[:32000] + " …"
        return '<c r="%s" s="%d" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, stil, xml_text(text))

    def _blatt_xml(self, blatt):
        zeilen = blatt["zeilen"]
        breite = max([len(z) for z in zeilen] + [len(blatt["breiten"]), 1])
        teile = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n',
                 '<worksheet xmlns="%s">' % NS_MAIN, '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>']
        letzte = "%s%d" % (spalten_buchstabe(breite - 1), max(len(zeilen), 1))
        teile.append('<dimension ref="A1:%s"/>' % letzte)
        if blatt["kopfzeile"]:
            teile.append('<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
                         'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>')
        else:
            teile.append('<sheetViews><sheetView workbookViewId="0"/></sheetViews>')
        teile.append('<sheetFormatPr defaultRowHeight="15"/>')
        teile.append("<cols>")
        for index in range(breite):
            weite = blatt["breiten"][index] if index < len(blatt["breiten"]) else 20
            teile.append('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (index + 1, index + 1, weite))
        teile.append("</cols><sheetData>")
        for nummer, zeile in enumerate(zeilen, start=1):
            zellen = []
            for index, wert in enumerate(zeile):
                standard = S_NORMAL
                if blatt["kopfzeile"] and nummer == 1:
                    standard = S_KOPF
                elif index in blatt["textspalten"]:
                    standard = S_TEXT
                zellen.append(self._zelle("%s%d" % (spalten_buchstabe(index), nummer), wert, standard))
            teile.append('<row r="%d">%s</row>' % (nummer, "".join(zellen)))
        teile.append("</sheetData>")
        if blatt["filter"] and len(zeilen) >= 1:
            teile.append('<autoFilter ref="A1:%s"/>' % letzte)
        if blatt["auswahl"]:
            spalte, werte = blatt["auswahl"]
            bereich = "%s2:%s%d" % (spalten_buchstabe(spalte), spalten_buchstabe(spalte), max(len(zeilen), 2) + 200)
            teile.append('<dataValidations count="1"><dataValidation type="list" allowBlank="1" showInputMessage="1" '
                         'showErrorMessage="1" errorTitle="Ungültiger Entscheid" error="Bitte einen Wert aus der Liste '
                         'wählen." sqref="%s"><formula1>&quot;%s&quot;</formula1></dataValidation></dataValidations>'
                         % (bereich, xml_attr(",".join(werte))))
        teile.append('<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/>')
        teile.append('<pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/>')
        teile.append("</worksheet>")
        return "".join(teile)

    @staticmethod
    def _stile_xml():
        def schrift(fett=False, groesse=10, farbe=None):
            return "<font>%s<sz val=\"%d\"/>%s<name val=\"Arial\"/><family val=\"2\"/></font>" % (
                "<b/>" if fett else "", groesse, '<color rgb="%s"/>' % farbe if farbe else "")

        def fuellung(farbe):
            return ('<fill><patternFill patternType="solid"><fgColor rgb="%s"/><bgColor indexed="64"/>'
                    "</patternFill></fill>" % farbe)

        schriften = [schrift(), schrift(True, 10, "FFFFFFFF"), schrift(True, 14), schrift(True), schrift(False, 10, "FF7F7F7F")]
        fuellungen = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>',
                      fuellung("FF1F4E78"), fuellung("FFE2EFDA"), fuellung("FFFFF2CC"), fuellung("FFF8CBAD"),
                      fuellung("FFFFFF00"), fuellung("FFDDEBF7")]
        rahmen = ('<border><left style="thin"><color rgb="FFBFBFBF"/></left><right style="thin"><color rgb="FFBFBFBF"/>'
                  '</right><top style="thin"><color rgb="FFBFBFBF"/></top><bottom style="thin"><color rgb="FFBFBFBF"/>'
                  "</bottom><diagonal/></border>")

        def xf(schrift_id, fuell_id, numfmt=0, rahmen_id=1, mitte=False):
            return ('<xf numFmtId="%d" fontId="%d" fillId="%d" borderId="%d" xfId="0" applyNumberFormat="1" applyFont="1" '
                    'applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="%s" wrapText="1"/></xf>'
                    % (numfmt, schrift_id, fuell_id, rahmen_id, "center" if mitte else "top"))

        xfs = [xf(0, 0),                 # S_NORMAL
               xf(1, 2, mitte=True),     # S_KOPF
               xf(2, 0, rahmen_id=0),    # S_TITEL
               xf(3, 0),                 # S_FETT
               xf(0, 3),                 # S_GUT
               xf(0, 4),                 # S_WARNUNG
               xf(0, 5),                 # S_FEHLER
               xf(0, 6, numfmt=49),      # S_EINGABE (gelb = hier ausfüllen)
               xf(0, 0, numfmt=49),      # S_TEXT
               xf(4, 0),                 # S_GRAU
               xf(0, 7),                 # S_INFO
               xf(0, 0, numfmt=10)]      # S_PROZENT (0.00%)
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="%s">'
                '<fonts count="%d">%s</fonts><fills count="%d">%s</fills>'
                '<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>%s</borders>'
                '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                '<cellXfs count="%d">%s</cellXfs>'
                '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'
                % (NS_MAIN, len(schriften), "".join(schriften), len(fuellungen), "".join(fuellungen), rahmen,
                   len(xfs), "".join(xfs)))

    def speichern(self, pfad):
        inhalt = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                  '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                  '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                  '<Default Extension="xml" ContentType="application/xml"/>'
                  '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.'
                  'spreadsheetml.sheet.main+xml"/>'
                  '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
                  'spreadsheetml.styles+xml"/>']
        blaetter_xml, rels, namen = [], [], []
        for index, blatt in enumerate(self.blaetter, start=1):
            inhalt.append('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-'
                          'officedocument.spreadsheetml.worksheet+xml"/>' % index)
            blaetter_xml.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (xml_attr(blatt["name"]), index, index))
            rels.append('<Relationship Id="rId%d" Type="%s/worksheet" Target="worksheets/sheet%d.xml"/>' % (index, NS_REL, index))
            if blatt["filter"] and blatt["zeilen"]:
                breite = max(len(z) for z in blatt["zeilen"])
                namen.append('<definedName name="_xlnm._FilterDatabase" localSheetId="%d" hidden="1">\'%s\'!$A$1:$%s$%d'
                             "</definedName>" % (index - 1, xml_text(blatt["name"].replace("'", "''")),
                                                 spalten_buchstabe(breite - 1), len(blatt["zeilen"])))
        inhalt.append("</Types>")
        rels.append('<Relationship Id="rId%d" Type="%s/styles" Target="styles.xml"/>' % (len(self.blaetter) + 1, NS_REL))
        workbook = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="%s" xmlns:r="%s">'
                    '<bookViews><workbookView xWindow="0" yWindow="0" windowWidth="28800" windowHeight="12300"/></bookViews>'
                    "<sheets>%s</sheets>%s</workbook>"
                    % (NS_MAIN, NS_REL, "".join(blaetter_xml),
                       "<definedNames>%s</definedNames>" % "".join(namen) if namen else ""))
        with zipfile.ZipFile(str(pfad), "w", zipfile.ZIP_DEFLATED) as paket:
            paket.writestr("[Content_Types].xml", "".join(inhalt))
            paket.writestr("_rels/.rels",
                           '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.'
                           'openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="%s/officeDocument" '
                           'Target="xl/workbook.xml"/></Relationships>' % NS_REL)
            paket.writestr("xl/workbook.xml", workbook)
            paket.writestr("xl/_rels/workbook.xml.rels",
                           '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.'
                           'openxmlformats.org/package/2006/relationships">%s</Relationships>' % "".join(rels))
            paket.writestr("xl/styles.xml", self._stile_xml())
            for index, blatt in enumerate(self.blaetter, start=1):
                paket.writestr("xl/worksheets/sheet%d.xml" % index, self._blatt_xml(blatt))


def ja_nein(wert):
    return "" if wert is None else ("Ja" if wert else "Nein")


def schreibe_pruefbericht(abgleich, pfad, tests, import_name, zeitpunkt):
    a = abgleich
    g, e = a.gever, a.egov
    mappe = Berichtsmappe()
    alle_tests_ok = all(ok for _n, ok, _d in tests)
    aktiv_vorher = sum(1 for z in e.positionen if z.get("IsActive"))
    aktiv_nachher = sum(1 for p in a.pos.values() if p.aktiv_neu)
    aktivieren = [s for s in a.statuswechsel if not s[0].neu and s[1] is False and s[2] is True]
    deaktivieren = [s for s in a.statuswechsel if not s[0].neu and s[1] is True and s[2] is False]
    egov_gefuehrt = [p for p in a.pos.values() if p.fuehrung == F_EGOV or p.entscheid == E_EGOV]

    # ---- Übersicht -------------------------------------------------------------
    u = []
    u.append([Z("Prüfbericht OS-Abgleich Acta Nova GEVER → Acta Nova E-Gov", S_TITEL)])
    u.append([])
    if not alle_tests_ok:
        u.append([Z("ACHTUNG", S_FEHLER), Z("Mindestens ein Selbsttest ist fehlgeschlagen. Es wurde KEINE Importdatei "
                                            "erzeugt. Bitte das Ergebnis nicht verwenden und den Fehler melden.", S_FEHLER)])
    elif a.offene_konflikte:
        u.append([Z("Ergebnis", S_WARNUNG), Z("Importdatei erzeugt. Es gibt %d offene Entscheide (Blatt «Entscheide»). "
                                              "Diese Positionen bleiben in E-Gov vorerst unverändert." % len(a.offene_konflikte), S_WARNUNG)])
    else:
        u.append([Z("Ergebnis", S_GUT), Z("Importdatei erzeugt, alle Selbsttests bestanden, keine offenen Entscheide.", S_GUT)])
    if getattr(a, "egov_veraendert", None):
        u.append([Z("Hinweis", S_WARNUNG), Z("Der E-Gov-Export wurde offenbar nach dem Herunterladen in einer Office-Anwendung "
                                             "gespeichert (%s). Empfehlung: Export neu herunterladen und unverändert verwenden."
                                             % "; ".join(a.egov_veraendert), S_WARNUNG)])
    u.append([])
    u.append([Z("Eingaben", S_FETT)])
    u.append(["GEVER-Export (Quelle)", "%s – %s, exportiert %s" % (g.name, g.app_titel, g.export_zeit)])
    u.append(["E-Gov-Export (Ziel/Gerüst)", "%s – %s, exportiert %s" % (e.name, e.app_titel, e.export_zeit)])
    ueb = a.uebersetzung
    if ueb is not None:
        arten = Counter(eintrag["art"] for eintrag in ueb.eintraege.values())
        u.append(["Gruppen-Exporte (für die federführende OE)", "GEVER: %s (exportiert %s) | E-Gov: %s (exportiert %s)"
                  % (ueb.gever.name, ueb.gever.export_zeit, ueb.egov.name, ueb.egov.export_zeit)])
        u.append(["Gruppen-Übersetzung GEVER → E-Gov", "%d GEVER-Gruppen – %s"
                  % (len(ueb.eintraege), "; ".join("%s: %d" % (art, n) for art, n in arten.most_common()))])
    else:
        u.append(["Gruppen-Exporte (für die federführende OE)",
                  "nicht angegeben – die federführende Organisationseinheit bleibt, wie sie in E-Gov ist"])
    u.append(["Grundsatz", "Alles kommt aus GEVER, wo E-Gov den Wert aufnehmen kann. In E-Gov bleiben TransportID, "
                           "übergeordnete Position, «Gültig von» bestehender Positionen und die Vorlagen. Positionen, die es "
                           "nur in E-Gov gibt, bleiben unverändert. «Aktiv» und «Auswahl möglich» werden invertiert."])
    u.append(["Beim Start ausgenommene Spalten (--belassen)",
              ", ".join(a.bezeichnung(eig) for eig in sorted(a.belassen)) or "keine"])
    u.append(["Berücksichtigte Entscheide", "%d" % len([p for p in a.konflikte if p.entscheid])])
    u.append(["Erzeugt am", zeitpunkt.strftime("%d.%m.%Y %H:%M")])
    u.append(["Importdatei", import_name if alle_tests_ok else "– (nicht erzeugt)"])
    u.append(["Werkzeug", "os_abgleich.py Version %s" % VERSION])
    u.append([])
    u.append([Z("Kennzahlen", S_FETT)])
    gemeinsam = sum(1 for p in a.pos.values() if p.gever is not None and p.egov is not None)
    u.append(["Positionen in GEVER", len(g.positionen)])
    u.append(["Positionen in E-Gov (vorher)", len(e.positionen)])
    u.append(["davon in beiden Systemen (Abgleich über Positionsnummer)", gemeinsam])
    u.append(["Neue Positionen (in GEVER, noch nicht in E-Gov) → werden angelegt", len(a.neue)])
    u.append(["Positionen nur in E-Gov → bleiben unverändert", len(a.nur_egov)])
    u.append(["Von E-Gov geführte Positionen laut GEVER (inkl. Entscheide)", len(egov_gefuehrt)])
    u.append(["Erkennung der Markierung «E-Gov» in GEVER über",
              ", ".join("%s (%d)" % (q, n) for q, n in a.markierungsquellen.most_common()) or "– keine gefunden –"])
    u.append(["Aktive Positionen in E-Gov vorher → nachher", "%d → %d" % (aktiv_vorher, aktiv_nachher)])
    u.append(["Bestehende Positionen, die aktiviert werden", len(aktivieren)])
    u.append(["Bestehende Positionen, die deaktiviert werden", len(deaktivieren)])
    u.append(["Geänderte Zellen in bestehenden Positionen", len(a.aenderungen)])
    u.append(["Bestehende Positionen mit mindestens einer Änderung", len(set(x["pos"].nr for x in a.aenderungen))])
    if a.ffoe:
        # Jede GEVER-Position mit federführender OE steht in genau einer dieser Zeilen.
        for schluessel, text in FFOE_ZEILEN:
            if a.ffoe.get(schluessel):
                u.append(["Federführende OE – " + text, a.ffoe[schluessel]])
        u.append(["Federführende OE – Summe der Zeilen oben (= GEVER-Positionen mit federführender OE)",
                  sum(a.ffoe.values())])
    u.append(["Offene Entscheide (Konflikte)", Z(len(a.offene_konflikte), S_WARNUNG if a.offene_konflikte else S_GUT)])
    zu_pruefen = sum(1 for h in a.hinweise if h[0] in PRUEF_ARTEN)
    u.append(["Hinweise", len(a.hinweise)])
    u.append(["davon «Bitte prüfen» (Blatt «Hinweise», zuoberst)", Z(zu_pruefen, S_WARNUNG if zu_pruefen else S_GUT)])
    u.append([])
    u.append([Z("Selbsttests der erzeugten Importdatei", S_FETT)])
    for name, ok, detail in tests:
        u.append([name, Z(("bestanden – " if ok else "FEHLER – ") + detail, S_GUT if ok else S_FEHLER)])
    u.append([])
    u.append([Z("So lesen Sie diesen Bericht", S_FETT)])
    for titel, text in [
        ("Entscheide", "Konfliktfälle, die das Werkzeug nicht selbst entscheiden darf. In der gelben Spalte «Entscheid» "
                       "auswählen, speichern und das Werkzeug mit diesem Bericht erneut starten."),
        ("Gruppen", "Übersetzung der Organisationseinheiten GEVER → E-Gov (nur mit Gruppen-Exporten). Fehlt eine "
                    "Entsprechung: die Gruppe in E-Gov nachbilden oder in der gelben Spalte von Hand zuordnen. Gruppen "
                    "ohne Entsprechung und E-Gov-eigene Untergruppen, die erhalten bleiben, tragen einen Prüfvermerk."),
        ("Statusänderungen", "Alle Positionen, bei denen sich «Aktiv» oder «Auswahl möglich» in E-Gov ändert, sowie neue Positionen."),
        ("Positionen", "Alle Positionen mit GEVER-Zustand, E-Gov-Zustand vorher/nachher und Begründung."),
        ("Änderungsmuster", "Verdichtete Sicht: welche Wertänderung kommt wie oft vor (zum schnellen Plausibilisieren)."),
        ("Zelländerungen", "Jede einzelne Zelle, die sich gegenüber dem E-Gov-Export ändert (vorher → nachher)."),
        ("Neue Positionen", "Zeilen, die in E-Gov neu angelegt werden."),
        ("Nur in E-Gov", "Positionen, die es im GEVER-OS nicht gibt. Ihre Zeilen bleiben unverändert. Erben sie Werte, "
                         "die sich an der übergeordneten Position ändern, steht das in der letzten Spalte."),
        ("Hinweise", "Auffälligkeiten. Zeilen mit «Bitte prüfen» soll ein Mensch ausdrücklich beurteilen (z. B. die "
                     "Prüfvermerke zur federführenden Organisationseinheit); die übrigen dienen der Kenntnisnahme."),
        ("Vergleich mit GEVER", "Je Spalte: An wie vielen Positionen stimmt E-Gov nach dem Abgleich mit GEVER überein – "
                                "und weshalb an den übrigen nicht?"),
        ("Spaltenregeln", "Welche Spalte wie behandelt wird."),
    ]:
        u.append([titel, text])
    mappe.blatt("Übersicht", u, [52, 110], kopfzeile=False, filter=False)

    # ---- Entscheide -------------------------------------------------------------
    zeilen = [["Position", "Titel", "Konflikt", "Beschreibung", "GEVER heute", "E-Gov heute",
               "Ohne Entscheid geschieht", "Entscheid", "Bemerkung"]]
    for p in sorted(a.konflikte, key=lambda p: nummernschluessel(p.nr)):
        gever_heute = "–" if p.gever is None else "Aktiv: %s | Auswahl möglich: %s | Markierung E-Gov: %s" % (
            ja_nein(p.gever.get("IsActive")), ja_nein(p.gever.get("CanBeSelected")), "Ja" if p.markierung else "Nein")
        egov_heute = "–" if p.egov is None else "Aktiv: %s | Auswahl möglich: %s" % (
            ja_nein(p.egov.get("IsActive")), ja_nein(p.egov.get("CanBeSelected")))
        zeilen.append([p.nr, p.titel, p.konflikt, KONFLIKT_TEXT[p.konflikt], gever_heute, egov_heute,
                       "Position bleibt in E-Gov unverändert", Z(p.entscheid or "", S_EINGABE),
                       Z(p.entscheid_bemerkung or "", S_EINGABE)])
    mappe.blatt("Entscheide", zeilen, [11, 42, 9, 52, 44, 30, 30, 18, 40], auswahl=(7, ENTSCHEID_WERTE), textspalten=(0,))

    # ---- Gruppen (Übersetzungsbibliothek) ----------------------------------------
    if ueb is not None:
        im_os_gever = Counter(Export.verweis(g.wirksam(tid, "LeadingGroup"))[0] for tid in g.zeile_von_tid
                              if not leer(g.wirksam(tid, "LeadingGroup")))
        im_os_egov = Counter(Export.verweis(e.wirksam(tid, "LeadingGroup"))[0] for tid in e.zeile_von_tid
                             if not leer(e.wirksam(tid, "LeadingGroup")))
        zeilen = [["Kurzbezeichnung GEVER", "Bezeichnung GEVER", "TransportID GEVER", "In GEVER aktiv",
                   "Im GEVER-OS federführend (Positionen)", "Zuordnung", "Kurzbezeichnung E-Gov", "Bezeichnung E-Gov",
                   "TransportID E-Gov", "In E-Gov aktiv", "Vorschlag (übergeordnete Gruppe)", "E-Gov-Gruppe von Hand",
                   "Bemerkung"]]

        def reihenfolge(tid):
            eintrag = ueb.eintraege[tid]
            return (0 if eintrag["ziel"] is None and im_os_gever.get(tid) else 1, ueb.gever.kurz(tid).lower())

        for tid in sorted(ueb.eintraege, key=reihenfolge):
            eintrag = ueb.eintraege[tid]
            ziel = eintrag["ziel"]
            if ziel is None:
                stil = S_WARNUNG if im_os_gever.get(tid) else S_NORMAL
            elif eintrag["art"] == ueb.GLEICHE_ID:
                stil = S_NORMAL
            else:
                stil = S_INFO
            bemerkung = ""
            if ziel is None and im_os_gever.get(tid):
                bemerkung = ("Prüfvermerk: Wird im OS verwendet (%s), hat in E-Gov aber keine Entsprechung. In E-Gov "
                             "nachbilden (gleiche Kurzbezeichnung und gleiche Bezeichnung, aktiv) oder in der gelben Spalte "
                             "von Hand zuordnen." % ", ".join(a.ohne_gruppe.get(tid, [])))
            elif ziel is not None and not ueb.egov.aktiv(ziel):
                bemerkung = "Die E-Gov-Gruppe ist inaktiv und wird nicht zugewiesen."
                if a.gruppe_inaktiv.get(ziel):
                    bemerkung = "Prüfvermerk: %s Betroffen: %s." % (bemerkung, ", ".join(a.gruppe_inaktiv[ziel]))
            zeilen.append([ueb.gever.kurz(tid), ueb.gever.bezeichnung(tid), tid, ja_nein(ueb.gever.aktiv(tid)),
                           im_os_gever.get(tid, 0), Z(eintrag["art"], stil),
                           ueb.egov.kurz(ziel) if ziel else "", ueb.egov.bezeichnung(ziel) if ziel else "", ziel or "",
                           ja_nein(ueb.egov.aktiv(ziel)) if ziel else "",
                           ueb.egov.kurz(eintrag["vorschlag"]) if eintrag["vorschlag"] else "",
                           Z(eintrag["eingabe"], S_EINGABE), bemerkung])
        for tid in sorted(ueb.egov.gruppen, key=lambda t: ueb.egov.kurz(t).lower()):
            if tid in ueb.ziele:
                continue
            bemerkung = "Im E-Gov-OS federführend an %d Positionen." % im_os_egov[tid] if im_os_egov.get(tid) else ""
            art = Z("nur in E-Gov", S_GRAU)
            if tid in a.untergruppen:
                faelle = a.untergruppen[tid]
                art = Z("nur in E-Gov – Prüfvermerk", S_WARNUNG)
                bemerkung = ("Prüfvermerk: Diese E-Gov-eigene Untergruppe bleibt an %d Position(en) federführend (%s), "
                             "obwohl GEVER dort «%s» nennt. Bitte bestätigen (Einzelheiten im Blatt «Hinweise»)."
                             % (len(faelle), ", ".join(nr for nr, _g in faelle),
                                ", ".join(sorted(set(ueb.gever.kurz(g_tid) for _nr, g_tid in faelle)))))
            zeilen.append(["", "", "", "", "", art, ueb.egov.kurz(tid), ueb.egov.bezeichnung(tid), tid,
                           ja_nein(ueb.egov.aktiv(tid)), "", "", bemerkung])
        mappe.blatt("Gruppen", zeilen, [24, 44, 40, 10, 14, 34, 24, 44, 40, 10, 22, 24, 60], textspalten=(2, 8, 11))

    # ---- Statusänderungen -------------------------------------------------------
    zeilen = [["Position", "Titel", "Art", "Führung laut GEVER", "Aktiv vorher", "Aktiv nachher",
               "Auswahl möglich vorher", "Auswahl möglich nachher", "Begründung"]]
    for p, aktiv_alt, aktiv_neu, auswahl_alt, auswahl_neu in sorted(a.statuswechsel, key=lambda s: nummernschluessel(s[0].nr)):
        if p.neu:
            art, stil = "neu anlegen", S_INFO
        elif aktiv_alt is False and aktiv_neu is True:
            art, stil = "aktivieren", S_GUT
        elif aktiv_alt is True and aktiv_neu is False:
            art, stil = "deaktivieren", S_WARNUNG
        else:
            art, stil = "Auswahl möglich ändern", S_NORMAL
        grund = p.regel.get("IsActive") or p.regel.get("CanBeSelected") or p.grund
        zeilen.append([p.nr, p.titel, Z(art, stil), p.fuehrung, ja_nein(aktiv_alt), ja_nein(aktiv_neu),
                       ja_nein(auswahl_alt), ja_nein(auswahl_neu), grund if not p.neu else p.grund])
    mappe.blatt("Statusänderungen", zeilen, [11, 44, 22, 20, 10, 10, 12, 12, 70], textspalten=(0,))

    # ---- Positionen -------------------------------------------------------------
    zeilen = [["Position", "Ebene", "Titel", "Typ", "in GEVER", "in E-Gov", "TransportID GEVER", "TransportID E-Gov",
               "GEVER: Auswahl möglich", "GEVER: Markierung E-Gov", "Führung laut GEVER", "E-Gov: Aktiv vorher",
               "E-Gov: Aktiv nachher", "E-Gov: Auswahl vorher", "E-Gov: Auswahl nachher", "Aktion",
               "Geänderte Zellen", "Konflikt", "Entscheid", "Begründung"]]
    anzahl_je_pos = Counter(x["pos"].nr for x in a.aenderungen)
    for nr, p in a.pos.items():
        aktiv_alt = p.egov.get("IsActive") if p.egov else None
        auswahl_alt = p.egov.get("CanBeSelected") if p.egov else None
        aktiv_neu = p.neu_werte.get("IsActive", aktiv_alt)
        auswahl_neu = p.neu_werte.get("CanBeSelected", auswahl_alt)
        aktion = a.aktion(p)
        stil = {"aktivieren": S_GUT, "deaktivieren": S_WARNUNG, "Konflikt – Status unverändert": S_WARNUNG}.get(aktion)
        if p.neu:
            stil = S_INFO
        zeilen.append([nr, p.tiefe + 1, p.titel, "Knoten" if p.kinder else "Blatt",
                       ja_nein(p.gever is not None), ja_nein(p.egov is not None), p.gever_tid or "", p.egov_tid or "",
                       ja_nein(p.gever.get("CanBeSelected")) if p.gever else "", ", ".join(p.markierung),
                       p.fuehrung, ja_nein(aktiv_alt), ja_nein(aktiv_neu), ja_nein(auswahl_alt), ja_nein(auswahl_neu),
                       Z(aktion, stil) if stil is not None else aktion,
                       len(p.neu_werte) if p.neu else anzahl_je_pos.get(nr, 0), p.konflikt or "", p.entscheid or "", p.grund])
    mappe.blatt("Positionen", zeilen, [11, 7, 44, 8, 9, 9, 38, 38, 11, 22, 18, 10, 10, 10, 10, 24, 10, 9, 14, 70],
                textspalten=(0, 6, 7))

    # ---- Änderungsmuster (verdichtet) --------------------------------------------
    freitext = set(["Name:de", "Name:en", "Name:fr", "Name:it", "Remark"])
    muster = OrderedDict()
    for x in sorted(a.aenderungen, key=lambda x: (e.spalte[x["eig"]].index, nummernschluessel(x["pos"].nr))):
        if x["eig"] in freitext:
            schluessel = (x["eig"], "(Text)", "(Text aus GEVER)")
        elif gleich(x["wirksam_alt"], x["wirksam_neu"]):
            schluessel = (x["eig"], "%s – bisher geerbt («*»)" % (kurz(x["wirksam_alt"]) or "(leer)"),
                          "%s – fest gesetzt (wirksamer Wert bleibt gleich)" % (kurz(x["wirksam_neu"]) or "(leer)"))
        else:
            schluessel = (x["eig"], kurz(x["wirksam_alt"]) or "(leer)", kurz(x["wirksam_neu"]) or "(leer)")
        eintrag = muster.setdefault(schluessel, {"anzahl": 0, "aktiv": 0, "beispiele": [], "inaktive": []})
        eintrag["anzahl"] += 1
        if x["pos"].aktiv_neu:
            eintrag["aktiv"] += 1
            eintrag["beispiele"].append(x["pos"].nr)
        else:
            eintrag["inaktive"].append(x["pos"].nr)
    zeilen = [["Spalte", "Spaltenname (E-Gov)", "Wert vorher (wirksam)", "Wert nachher (wirksam)", "Anzahl Zellen",
               "davon an in E-Gov aktiven Positionen", "Beispiele (aktive zuerst)"]]
    for (eig, alt, neu), eintrag in muster.items():
        eintrag["beispiele"] += eintrag["inaktive"]
        zeilen.append([e.spalte[eig].buchstabe, e.spalte[eig].bezeichnung, alt, neu, eintrag["anzahl"],
                       Z(eintrag["aktiv"], S_WARNUNG if eintrag["aktiv"] else S_NORMAL),
                       ", ".join(eintrag["beispiele"][:12]) + (" …" if len(eintrag["beispiele"]) > 12 else "")])
    mappe.blatt("Änderungsmuster", zeilen, [8, 34, 36, 36, 12, 16, 80])

    # ---- Zelländerungen ---------------------------------------------------------
    zeilen = [["Position", "Titel", "Zeile", "Spalte", "Spaltenname (E-Gov)", "Wert vorher (wirksam)",
               "Wert nachher (wirksam)", "Rohwert vorher", "Rohwert nachher", "Position in E-Gov nachher aktiv", "Regel"]]
    for x in sorted(a.aenderungen, key=lambda x: (nummernschluessel(x["pos"].nr), e.spalte[x["eig"]].index)):
        p, spalte = x["pos"], e.spalte[x["eig"]]
        zeilen.append([p.nr, p.titel, p.egov["_zeile"], spalte.buchstabe, spalte.bezeichnung,
                       kurz(x["wirksam_alt"]), kurz(x["wirksam_neu"]), anzeige(x["alt"]), anzeige(x["neu"]),
                       ja_nein(p.aktiv_neu), x["regel"]])
    mappe.blatt("Zelländerungen", zeilen, [11, 38, 7, 7, 30, 36, 36, 44, 44, 12, 60], textspalten=(0, 7, 8))

    # ---- Neue Positionen --------------------------------------------------------
    kopf = ["Position", "Zeile in Importdatei"] + [s.bezeichnung for s in e.spalten]
    zeilen = [kopf]
    for p in a.neue:
        zeilen.append([p.nr, p.zeile_neu or ""] + [anzeige(p.neu_werte.get(s.eigenschaft)) for s in e.spalten])
    mappe.blatt("Neue Positionen", zeilen, [11, 10] + [24] * len(e.spalten), textspalten=tuple(range(0, len(kopf))))

    # ---- Nur in E-Gov -----------------------------------------------------------
    zeilen = [["Position", "Titel", "TransportID E-Gov", "Aktiv", "Auswahl möglich", "Typ", "Übergeordnete Position",
               "Was geschieht", "Geerbte Werte, die sich über die übergeordnete Position ändern"]]
    for p in sorted(a.nur_egov, key=lambda p: nummernschluessel(p.nr)):
        aktiv = p.neu_werte.get("IsActive", p.egov.get("IsActive"))
        geerbt = "\n".join("%s: %s → %s" % (a.bezeichnung(eig), a._lesbar(eig, alt, False) or "(leer)",
                                            a._lesbar(eig, neu, False) or "(leer)") for eig, (alt, neu) in p.erbt_neu.items())
        zeilen.append([p.nr, p.titel, p.egov_tid, Z(ja_nein(p.egov.get("IsActive")), S_WARNUNG if p.egov.get("IsActive") else S_NORMAL),
                       ja_nein(p.egov.get("CanBeSelected")), "Knoten" if p.kinder else "Blatt", p.eltern or "–",
                       "Zeile bleibt unverändert" if gleich(aktiv, p.egov.get("IsActive")) else "wird gemäss Entscheid deaktiviert",
                       Z(geerbt, S_WARNUNG) if geerbt else "–"])
    mappe.blatt("Nur in E-Gov", zeilen, [11, 50, 40, 9, 12, 9, 14, 30, 80], textspalten=(0, 2, 6))

    # ---- Hinweise ---------------------------------------------------------------
    zeilen = [["Prüfung", "Art", "Position", "Titel", "Spalte", "Hinweis"]]
    for art, nr, titel, spalte, text in sorted(a.hinweise, key=lambda h: (h[0] not in PRUEF_ARTEN, h[0],
                                                                         nummernschluessel(h[1]))):
        zeilen.append([Z("Bitte prüfen", S_WARNUNG) if art in PRUEF_ARTEN else Z("zur Kenntnis", S_GRAU),
                       art, nr, titel, spalte, text])
    mappe.blatt("Hinweise", zeilen, [14, 36, 11, 40, 28, 120], textspalten=(2,))

    # ---- Vergleich mit GEVER (Bilanz je Spalte nach dem Abgleich) ------------------
    zeilen = [["Spalte", "Bezeichnung in E-Gov", "Bezeichnung in GEVER", "Regel", "Bestimmt das Aktenzeichen",
               "Positionen wirksam gleich wie GEVER", "Positionen wirksam abweichend", "davon in E-Gov aktiv",
               "Grund der Abweichung (Anzahl)", "Häufigste Abweichungen (GEVER → E-Gov: Anzahl)", "Beispiele"]]
    for eintrag in a.vergleich:
        spalte = eintrag["spalte"]
        eig = spalte.eigenschaft
        if not eintrag["in_gever"]:
            zeilen.append([spalte.buchstabe, spalte.bezeichnung, "– (in GEVER nicht vorhanden)", eintrag["regel"], "", "", "",
                           "", "", "", ""])
            continue
        paare = eintrag["paare"].most_common(4)
        zeilen.append([spalte.buchstabe, spalte.bezeichnung, g.spalte[eig].bezeichnung, eintrag["regel"],
                       "Ja" if eig in AKTENZEICHEN_EIGENSCHAFTEN else "", eintrag["gleich"],
                       Z(eintrag["abweichend"], S_WARNUNG if eintrag["abweichend"] else S_GUT), eintrag["aktiv"],
                       "\n".join("%s: %d" % (grund, n) for grund, n in eintrag["gruende"].most_common()),
                       "\n".join("%s → %s: %d" % (paar[0], paar[1], n) for paar, n in paare)
                       + ("\n…" if len(eintrag["paare"]) > 4 else ""),
                       ", ".join(eintrag["beispiele"][paare[0][0]][:8]) if paare else ""])
    mappe.blatt("Vergleich mit GEVER", zeilen, [8, 40, 40, 20, 12, 12, 12, 10, 52, 60, 50])

    # ---- Spaltenregeln ----------------------------------------------------------
    erklaerung = {
        SCHLUESSEL: "Identität/Struktur: bei bestehenden Positionen bleibt der E-Gov-Wert (TransportID erhalten); bei neuen Positionen aus GEVER abgeleitet.",
        NUMMER: "Bildung der Positionsnummer: Kurzbezeichnung und wirksames vorangestelltes Trennzeichen aus GEVER. Die "
                "Positionsnummer selbst bleibt gleich (wird an der fertigen Importdatei geprüft).",
        NUR_NEU: "Bestehende Positionen behalten den E-Gov-Wert; neue Positionen erhalten den GEVER-Wert.",
        IGNORIEREN: "Wird nicht transportiert: Der E-Gov-Wert bleibt, GEVER wird nicht verglichen und nichts gemeldet.",
        INVERTIEREN: "Wird berechnet (Invertierung des aktenführenden Systems).",
        BEMERKUNG: "«Beschreibung Position» aus GEVER, ohne den Hinweis auf die Fachapplikation E-Gov.",
        UEBERNEHMEN: "Aktenführungs-Metadatum: wirksamer GEVER-Wert wird übernommen (leerer GEVER-Wert löscht nichts).",
        TECHNIK: "Technische Einstellung: wirksamer GEVER-Wert wird übernommen (leerer GEVER-Wert löscht nichts; Verweise "
                 "und Listenwerte nur, wenn sie in E-Gov nachgewiesen sind; nichts, was eine in E-Gov aktive Position "
                 "einschränkt).",
        BELASSEN: "E-Gov-Wert bleibt unverändert; neue Positionen erhalten den in E-Gov üblichen Wert.",
        FEDERFUEHRUNG: "Aus GEVER, übersetzt über das Blatt «Gruppen». Der E-Gov-Wert bleibt, wenn die Gruppe in E-Gov "
                       "fehlt oder inaktiv ist oder wenn E-Gov eine eigene Untergruppe verwendet (dann mit Prüfvermerk).",
    }
    je_spalte = Counter(x["eig"] for x in a.aenderungen)
    zeilen = [["Spalte", "Bezeichnung in E-Gov", "Bezeichnung in GEVER", "Technischer Name (E-Gov)", "Regel", "Erklärung",
               "Geänderte Zellen"]]
    for s in e.spalten:
        regel = a.regel_fuer(s.eigenschaft)
        erkl = erklaerung[regel]
        if regel == TECHNIK and s.eigenschaft in AUCH_LEER:
            erkl = ("Wie in GEVER, auch wenn GEVER leer ist: Ein Wert, den nur E-Gov hat, wird gelöscht. Ein GEVER-Wert, der "
                    "eine in E-Gov aktive Position einschränken würde, wird nicht übernommen.")
        if regel in (UEBERNEHMEN, TECHNIK) and s.eigenschaft not in g.spalte:
            regel, erkl = BELASSEN, "In GEVER nicht vorhanden – E-Gov-Wert bleibt."
        elif regel == BELASSEN and s.eigenschaft in a.belassen:
            erkl = "Beim Start ausgenommen (--belassen): E-Gov-Wert bleibt unverändert."
        elif regel == BELASSEN and s.eigenschaft == "LeadingGroup":
            erkl = ("Ohne Gruppen-Exporte lässt sich die Gruppe nicht prüfen: E-Gov-Wert bleibt. Mit den Gruppen-Exporten "
                    "beider Systeme kommt der Wert aus GEVER.")
        elif regel == BELASSEN and s.eigenschaft not in SPALTENREGELN:
            erkl = "Für diese Spalte ist noch keine Regel festgelegt: E-Gov-Wert bleibt unverändert (siehe Hinweise)."
        zeilen.append([s.buchstabe, s.bezeichnung, g.spalte[s.eigenschaft].bezeichnung if s.eigenschaft in g.spalte else "–",
                       s.technisch, regel, erkl, je_spalte.get(s.eigenschaft, 0)])
    for s in g.spalten:
        if s.eigenschaft not in e.spalte:
            zeilen.append(["–", "– (in E-Gov nicht vorhanden)", s.bezeichnung, s.technisch, "Entfällt",
                           "Diese GEVER-Spalte gibt es in E-Gov nicht; sie wird nicht übertragen.", 0])
    mappe.blatt("Spaltenregeln", zeilen, [8, 34, 34, 70, 18, 80, 10])

    mappe.speichern(pfad)


# =============================================================================
# 10. Programmablauf
# =============================================================================

def finde_eingaben(ordner):
    """Sucht im Ordner die Eingabedateien und erkennt selbst, welche Datei was ist.

    Pflicht: je ein Export des Ordnungssystems aus GEVER und aus E-Gov.
    Freiwillig: je ein Export der Gruppen aus beiden Systemen (für die federführende Organisationseinheit) und
    ein Prüfbericht eines früheren Laufs (Entscheide, von Hand zugeordnete Gruppen).
    Liefert ein dict mit den Schlüsseln gever, egov, bericht, gruppen_gever, gruppen_egov.
    """
    gefunden = {"gever": [], "egov": [], "gruppen_gever": [], "gruppen_egov": []}
    berichte = []
    for pfad in sorted(Path(ordner).glob("*.xlsx")):
        if pfad.name.startswith("~$"):
            continue
        try:
            mappe = Arbeitsmappe(pfad)
            if "Entscheide" in mappe.blattnamen():
                berichte.append(pfad)
                continue
            bezeichner = lese_inhalt(mappe)[2]
            if bezeichner == "GroupTransportChannel":
                gefunden["gruppen_egov" if Gruppenexport(pfad).ist_egov else "gruppen_gever"].append(pfad)
            else:
                gefunden["egov" if Export(pfad).ist_egov else "gever"].append(pfad)
        except Abbruch:
            continue
    if len(gefunden["gever"]) != 1 or len(gefunden["egov"]) != 1:
        raise Abbruch(
            "Im Ordner «%s» müssen genau ein GEVER-Export und genau ein E-Gov-Export liegen "
            "(gefunden: %d GEVER, %d E-Gov). Bitte alte Dateien entfernen oder die Dateien mit --gever und --egov angeben."
            % (ordner, len(gefunden["gever"]), len(gefunden["egov"])))
    if len(gefunden["gruppen_gever"]) > 1 or len(gefunden["gruppen_egov"]) > 1:
        raise Abbruch("Im Ordner «%s» liegen mehrere Gruppen-Exporte desselben Systems (GEVER: %d, E-Gov: %d). "
                      "Bitte alte Dateien entfernen." % (ordner, len(gefunden["gruppen_gever"]), len(gefunden["gruppen_egov"])))
    if len(gefunden["gruppen_gever"]) != len(gefunden["gruppen_egov"]):
        raise Abbruch("Im Ordner «%s» liegt nur ein Gruppen-Export (%s). Für die Übernahme der federführenden "
                      "Organisationseinheit braucht es die Gruppen-Exporte beider Systeme – oder keinen."
                      % (ordner, "GEVER" if gefunden["gruppen_gever"] else "E-Gov"))
    return {
        "gever": gefunden["gever"][0], "egov": gefunden["egov"][0],
        "bericht": max(berichte, key=lambda p: p.stat().st_mtime) if berichte else None,
        "gruppen_gever": gefunden["gruppen_gever"][0] if gefunden["gruppen_gever"] else None,
        "gruppen_egov": gefunden["gruppen_egov"][0] if gefunden["gruppen_egov"] else None,
    }


def lauf(gever_pfad, egov_pfad, ausgabe, entscheide_pfad=None, erlaubte_referenzen=(), zeitpunkt=None, melde=print,
         belassen=(), gruppen_gever_pfad=None, gruppen_egov_pfad=None):
    zeitpunkt = zeitpunkt or dt.datetime.now()
    ausgabe = Path(ausgabe)
    ausgabe.mkdir(parents=True, exist_ok=True)
    melde("Lese GEVER-Export:  %s" % gever_pfad)
    gever = Export(gever_pfad)
    melde("Lese E-Gov-Export:  %s" % egov_pfad)
    egov = Export(egov_pfad)
    entscheide = {}
    if entscheide_pfad:
        melde("Lese Entscheide:    %s" % entscheide_pfad)
        entscheide = lese_entscheide(entscheide_pfad)
    gruppen_gever = gruppen_egov = None
    gruppen_von_hand = {}
    if gruppen_gever_pfad or gruppen_egov_pfad:
        if not (gruppen_gever_pfad and gruppen_egov_pfad):
            raise Abbruch("Bitte die Gruppen-Exporte beider Systeme angeben (--gruppen-gever und --gruppen-egov) oder keinen.")
        melde("Lese Gruppen GEVER: %s" % gruppen_gever_pfad)
        gruppen_gever = Gruppenexport(gruppen_gever_pfad)
        melde("Lese Gruppen E-Gov: %s" % gruppen_egov_pfad)
        gruppen_egov = Gruppenexport(gruppen_egov_pfad)
        if entscheide_pfad:
            gruppen_von_hand = lese_gruppenzuordnung(entscheide_pfad)
    melde("Gleiche ab ...")
    abgleich = Abgleich(gever, egov, entscheide, erlaubte_referenzen, belassen,
                        gruppen_gever, gruppen_egov, gruppen_von_hand)
    stempel = zeitpunkt.strftime("%Y%m%d_%H%M%S")
    import_pfad = ausgabe / ("AN_EGOV_IMPORT_%s.xlsx" % stempel)
    bericht_pfad = ausgabe / ("Pruefbericht_%s.xlsx" % stempel)
    _schreiber, geaenderte_teile = schreibe_importdatei(abgleich, import_pfad)
    melde("Prüfe die erzeugte Importdatei ...")
    tests = selbsttests(abgleich, import_pfad, geaenderte_teile)
    alle_ok = all(ok for _name, ok, _detail in tests)
    if not alle_ok:
        import_pfad.unlink()
    schreibe_pruefbericht(abgleich, bericht_pfad, tests, import_pfad.name, zeitpunkt)
    return {"abgleich": abgleich, "tests": tests, "ok": alle_ok,
            "import": import_pfad if alle_ok else None, "bericht": bericht_pfad}


def _warte_auf_enter():
    """Hält das Fenster nach einem Start per Doppelklick offen. Ohne Tastatur (Eingabe umgeleitet) wird nicht gewartet."""
    try:
        if sys.stdin is not None and sys.stdin.isatty():
            input("\nEnter-Taste drücken zum Beenden ...")
    except (EOFError, OSError, ValueError):
        pass


def hauptprogramm(argumente=None):
    parser = argparse.ArgumentParser(
        description="OS-Abgleich: erzeugt aus einem GEVER-Export und einem E-Gov-Export eine Importdatei für "
                    "Acta Nova E-Gov sowie einen Prüfbericht.")
    parser.add_argument("--gever", help="Excel-Export des Ordnungssystems aus Acta Nova GEVER (Quelle)")
    parser.add_argument("--egov", help="Excel-Export des Ordnungssystems aus Acta Nova E-Gov (Ziel/Gerüst)")
    parser.add_argument("--entscheide", help="Prüfbericht eines früheren Laufs mit ausgefülltem Blatt «Entscheide» "
                                             "(und gegebenenfalls von Hand zugeordneten Gruppen im Blatt «Gruppen»)")
    parser.add_argument("--gruppen-gever", help="Export der Gruppen aus Acta Nova GEVER (freiwillig; zusammen mit "
                                                "--gruppen-egov wird die federführende Organisationseinheit übernommen)")
    parser.add_argument("--gruppen-egov", help="Export der Gruppen aus Acta Nova E-Gov (freiwillig)")
    parser.add_argument("--ausgabe", help="Ordner für Importdatei und Prüfbericht (Standard: Unterordner «ausgabe»)")
    parser.add_argument("--referenz-erlauben", action="append", default=[], metavar="WERT",
                        help="Technischen GEVER-Wert freigeben, der im E-Gov-Export nicht vorkommt (mehrfach möglich)")
    parser.add_argument("--belassen", action="append", default=[], metavar="EIGENSCHAFT",
                        help="Eigenschaft ausnahmsweise NICHT aus GEVER übernehmen, z. B. PublicDisclosureIntention, "
                             "MaxSubFileNestingLevelForFile, ValidTo oder LeadingGroup (mehrfach möglich)")
    parser.add_argument("--version", action="version", version="os_abgleich.py " + VERSION)
    args = parser.parse_args(argumente)
    for strom in (sys.stdout, sys.stderr):   # Umlaute/Sonderzeichen dürfen die Ausgabe nie abbrechen lassen
        try:
            strom.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    basis = Path(__file__).resolve().parent
    interaktiv = argumente is None and len(sys.argv) == 1
    try:
        if args.gever and args.egov:
            gever_pfad, egov_pfad, entscheide_pfad = args.gever, args.egov, args.entscheide
            gruppen_gever_pfad, gruppen_egov_pfad = args.gruppen_gever, args.gruppen_egov
        elif args.gever or args.egov:
            raise Abbruch("Bitte entweder beide Dateien (--gever und --egov) angeben oder keine.")
        else:
            gefunden = finde_eingaben(basis / "eingang")
            gever_pfad, egov_pfad = gefunden["gever"], gefunden["egov"]
            entscheide_pfad = args.entscheide or gefunden["bericht"]
            gruppen_gever_pfad = args.gruppen_gever or gefunden["gruppen_gever"]
            gruppen_egov_pfad = args.gruppen_egov or gefunden["gruppen_egov"]
        ergebnis = lauf(gever_pfad, egov_pfad, args.ausgabe or (basis / "ausgabe"), entscheide_pfad,
                        args.referenz_erlauben, belassen=args.belassen,
                        gruppen_gever_pfad=gruppen_gever_pfad, gruppen_egov_pfad=gruppen_egov_pfad)
    except Abbruch as fehler:
        print("\nABBRUCH: %s" % fehler, file=sys.stderr)
        if interaktiv:
            _warte_auf_enter()
        return 1
    a = ergebnis["abgleich"]
    print()
    print("Positionen GEVER / E-Gov:        %d / %d" % (len(a.gever.positionen), len(a.egov.positionen)))
    print("Neue Positionen für E-Gov:       %d" % len(a.neue))
    print("Geänderte Zellen:                %d" % len(a.aenderungen))
    print("Offene Entscheide (Konflikte):   %d" % len(a.offene_konflikte))
    if a.uebersetzung is None:
        print("Federführende OE:                bleibt wie in E-Gov (keine Gruppen-Exporte angegeben)")
    else:
        offen = sum(1 for eintrag in a.uebersetzung.eintraege.values() if eintrag["ziel"] is None)
        print("Federführende OE:                aus GEVER; %d von %d GEVER-Gruppen in E-Gov zugeordnet"
              % (len(a.uebersetzung.eintraege) - offen, len(a.uebersetzung.eintraege)))
    print("Hinweise:                        %d (davon «Bitte prüfen»: %d)"
          % (len(a.hinweise), sum(1 for h in a.hinweise if h[0] in PRUEF_ARTEN)))
    print()
    for name, ok, detail in ergebnis["tests"]:
        print("  [%s] %s%s" % ("OK" if ok else "FEHLER", name, "" if ok else " – " + detail))
    print()
    print("Prüfbericht: %s" % ergebnis["bericht"])
    if ergebnis["ok"]:
        print("Importdatei: %s" % ergebnis["import"])
        print("\nNächster Schritt: Prüfbericht öffnen und kontrollieren. Erst danach die Importdatei verwenden.")
    else:
        print("\nACHTUNG: Selbsttests fehlgeschlagen – es wurde KEINE Importdatei erzeugt.")
    if interaktiv:
        _warte_auf_enter()
    return 0 if ergebnis["ok"] else 2


if __name__ == "__main__":
    sys.exit(hauptprogramm())
