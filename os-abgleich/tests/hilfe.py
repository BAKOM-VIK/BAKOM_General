# -*- coding: utf-8 -*-
"""Testhilfe: erzeugt kleine, künstliche Acta-Nova-Exporte des Ordnungssystems.

Die Dateien ahmen den inneren Aufbau echter Exporte des Transportkanals
«SubjectAreaTransportChannel» nach (XML-Präfix «x:», Rich-Text-Kopfzeilen,
Zeilenumbrüche als CRLF, Zellstile 0/5/6/7), enthalten aber nur erfundene
Positionen. So können die Tests ohne echte Geschäftsdaten laufen.
"""

import datetime as dt
import json
import zipfile

NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
KANAL_ID = "a4181fde-d3a1-4ce0-b879-f169f87cf6aa"
STERN = "*"
BOM = chr(0xFEFF)  # Acta Nova schreibt die XML-Teile mit Byte-Reihenfolge-Marke

HIER_GEVER = "E60B7998-0000-0000-0000-00000000AAAA"
HIER_EGOV = "6C2F5DAC-0000-0000-0000-00000000BBBB"
STANDARD = "!SubjectArea!Default"

DEL_G = "Rubicon.Gever.Bund.Domain.Mixins.SubjectAreaDeletionMixin."
DEL_E = "Rubicon.Gever.Bund.Deletion.Domain.Mixins.SubjectAreaDeletionMixin."
SA = "ActaNova.Domain.Classifications.SubjectArea."
BC = "ActaNova.Domain.Classifications.BaseClassificationType."
DP = "Rubicon.Gever.Bund.DocumentEncryption.Core.DataProtectionSubjectAreaMixin."

# (Bezeichnung, technischer Name) – Reihenfolge und Namensräume unterscheiden sich wie in echt
SPALTEN_GEVER = [
    ("TransportID", None),
    ("Auswahl möglich", SA + "CanBeSelected"),
    ("Ordnungspositionshierarchie", SA + "TopLevelSubjectArea"),
    ("Vorangestelltes Trennzeichen", SA + "LeadingShortNameSeparator"),
    ("Trennzeichen nach Ordnungsposition", SA + "DelimiterPrefixForFile"),
    ("Federführende Organisationseinheit", SA + "LeadingGroup"),
    ("Zusatzkomponentenart", SA + "ReferenceNumberCreationModeFile"),
    ("Beschreibung Position", SA + "Remark"),
    ("Übergeordnete Ordnungsposition", SA + "ParentSubjectArea"),
    ("Datenschutz", DP + "DataProtection"),
    ("Öffentlichkeitsstatus Zugangsgesuch", DEL_G + "PublicDisclosureIntention"),
    ("Aufbewahrungsfrist (Jahre)", DEL_G + "DefaultDeletionBackupYears"),
    ("Methode Sampling / Selektion", DEL_G + "DeletionModeMethod"),
    ("Beschreibung Dossierbildung", "Rubicon.Gever.Bund.Domain.Mixins.GeverSubjectAreaMixin.FileMappingDescription"),
    ("Kurzbezeichnung", "ActaNova.Domain.Classifications.HierarchicalClassificationType.ShortName"),
    ("Aktiv", BC + "IsActive"),
    ("Gültig von", BC + "ValidFrom"),
    ("Bezeichnung:de", BC + "Name:de"),
    ("Bezeichnung:fr", BC + "Name:fr"),
    ("Versteckt", BC + "IsHidden"),
    ("Archivwürdigkeit", DEL_G + "DefaultDeletionModeCH"),
    ("Beschreibung Methode", DEL_G + "ArchivalValueReasonOptional"),
]
SPALTEN_EGOV = [
    ("TransportID", None),
    ("Auswahl möglich", SA + "CanBeSelected"),
    ("Ordnungspositionshierarchie", SA + "TopLevelSubjectArea"),
    ("Vorangestelltes Trennzeichen", SA + "LeadingShortNameSeparator"),
    ("Trennzeichen nach Ordnungsposition", SA + "DelimiterPrefixForFile"),
    ("Federführende Organisationseinheit", SA + "LeadingGroup"),
    ("Geschäftszeichenbildung Dossier", SA + "ReferenceNumberCreationModeFile"),
    ("Bemerkung", SA + "Remark"),
    ("Übergeordnete Ordnungsposition", SA + "ParentSubjectArea"),
    ("Öffentlichkeitsstatus Zugangsgesuch", DEL_E + "PublicDisclosureIntention"),
    ("Aufbewahrungsfrist (Jahre)", DEL_E + "DefaultDeletionBackupYears"),
    ("Datenschutz", DP + "DataProtection"),
    ("Kurzbezeichnung", "ActaNova.Domain.Classifications.HierarchicalClassificationType.ShortName"),
    ("Aktiv", BC + "IsActive"),
    ("Gültig von", BC + "ValidFrom"),
    ("Bezeichnung:de", BC + "Name:de"),
    ("Bezeichnung:fr", BC + "Name:fr"),
    ("Versteckt", BC + "IsHidden"),
    ("Archivwürdigkeit", DEL_E + "DefaultDeletionModeCH"),
    ("Archivwürdigkeit Begründung", DEL_E + "ArchivalValueReasonOptional"),
]

A = "#DeletionModeClassificationType#Archivwuerdig#GEV:DeletionModeClassificationType"
N = "#DeletionModeClassificationType#Nichtarchivwuerdig#GEV:DeletionModeClassificationType"
S = "#DeletionModeClassificationType#Sampling/Selektion#GEV:DeletionModeClassificationType"
OFFEN = "#DeletionModeClassificationType#Nochnichtbewertet#GEV:DeletionModeClassificationType"
ZUPRUEFEN = "#PublicDisclosureClassificationType#Zupruefen#GEV:PublicDisclosureClassificationType"
ZUGAENGLICH = "#PublicDisclosureClassificationType#Zugaenglich#GEV:PublicDisclosureClassificationType"
DS_OFFEN = "!DataProtectionClassificationTypes!UnclassifiedMinimum:DataProtectionClassificationType"
DS_VERTRAULICH = "!DataProtectionClassificationType!ConfidentialMinimum:DataProtectionClassificationType"
HINWEIS_EGOV = ("Dossiers werden in der Fachapplikation E-Gov geführt.\nLes dossiers sont gérés dans l'application E-Gov.\n"
                "I dossier vengono gestiti nell'applicazione E-Gov.")
HINWEIS_GEVER = "Dossiers werden in GEVER geführt.\nLes dossiers sont gérés dans GEVER.\nI dossier vengono gestiti in GEVER."
DATUM = dt.datetime(2012, 5, 11)


def eigenschaft(technisch, bezeichnung):
    return (technisch or bezeichnung).rsplit(".", 1)[-1]


def _b(index):
    text, n = "", index + 1
    while n:
        n, rest = divmod(n - 1, 26)
        text = chr(65 + rest) + text
    return text


def _x(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class _Zeichenketten:
    def __init__(self):
        self.eintraege, self.index = [], {}

    def einfach(self, text):
        if text not in self.index:
            self.index[text] = len(self.eintraege)
            self.eintraege.append("<x:si><x:t>%s</x:t></x:si>" % _x(text).replace("\n", "\r\n"))
        return self.index[text]

    def kopf(self, bezeichnung, technisch):
        if technisch is None:
            return self.einfach(bezeichnung)
        self.eintraege.append(
            '<x:si><x:r><x:rPr><x:b /><x:vertAlign val="baseline" /><x:sz val="11" /><x:color rgb="FF000000" />'
            '<x:rFont val="Calibri" /><x:family val="2" /></x:rPr><x:t>%s</x:t></x:r><x:r><x:rPr>'
            '<x:vertAlign val="baseline" /><x:sz val="1" /><x:color rgb="FF0000FF" /><x:rFont val="Calibri" />'
            '<x:family val="2" /></x:rPr><x:t xml:space="preserve">\r\n%s</x:t></x:r></x:si>' % (_x(bezeichnung), _x(technisch)))
        return len(self.eintraege) - 1

    def xml(self):
        return (BOM + '<?xml version="1.0" encoding="utf-8"?><x:sst count="%d" uniqueCount="%d" xmlns:x="%s">%s</x:sst>'
                % (len(self.eintraege), len(self.eintraege), NS, "".join(self.eintraege)))


def _zelle(ref, wert, sst):
    if wert is None:
        return ""
    if isinstance(wert, bool):
        return '<x:c r="%s" s="0" t="b"><x:v>%d</x:v></x:c>' % (ref, 1 if wert else 0)
    if isinstance(wert, dt.datetime):
        return '<x:c r="%s" s="6"><x:v>%d</x:v></x:c>' % (ref, (wert - dt.datetime(1899, 12, 30)).days)
    if isinstance(wert, (int, float)):
        return '<x:c r="%s" s="0" t="n"><x:v>%s</x:v></x:c>' % (ref, wert)
    stil = 5 if wert == STERN else (7 if "\n" in wert else 0)
    return '<x:c r="%s" s="%d" t="s"><x:v>%d</x:v></x:c>' % (ref, stil, sst.einfach(wert))


def _tabellenblatt(spalten, zeilen, sst):
    breite = len(spalten)
    teile = ['<x:row r="1" spans="1:%d" customFormat="1" ht="14.4" customHeight="1">' % breite]
    for index, (bezeichnung, technisch) in enumerate(spalten):
        teile.append('<x:c r="%s1" s="%d" t="s"><x:v>%d</x:v></x:c>' % (_b(index), 3 if index == 0 else 4,
                                                                         sst.kopf(bezeichnung, technisch)))
    teile.append("</x:row>")
    for nr, zeile in enumerate(zeilen, start=2):
        teile.append('<x:row r="%d" spans="1:%d">' % (nr, breite))
        for index, (bezeichnung, technisch) in enumerate(spalten):
            teile.append(_zelle("%s%d" % (_b(index), nr), zeile.get(eigenschaft(technisch, bezeichnung)), sst))
        teile.append("</x:row>")
    bereich = "A1:%s%d" % (_b(breite - 1), len(zeilen) + 1)
    return (BOM + '<?xml version="1.0" encoding="utf-8"?><x:worksheet xmlns:r="%s" xmlns:x="%s"><x:sheetPr>'
            '<x:outlinePr summaryBelow="1" summaryRight="1" /></x:sheetPr><x:dimension ref="%s" /><x:sheetViews>'
            '<x:sheetView workbookViewId="0"><x:pane xSplit="0" ySplit="1" topLeftCell="A2" state="frozenSplit" />'
            '</x:sheetView></x:sheetViews><x:sheetFormatPr defaultRowHeight="15" /><x:cols><x:col min="1" max="%d" '
            'width="30" style="0" customWidth="1" /></x:cols><x:sheetData>%s</x:sheetData><x:autoFilter ref="%s" />'
            '<x:pageMargins left="0.75" right="0.75" top="0.75" bottom="0.5" header="0.5" footer="0.75" />'
            '<x:headerFooter /><x:tableParts count="0" /></x:worksheet>'
            % (NS_R, NS, bereich, breite, "".join(teile), bereich)), "$%s$%d" % (_b(breite - 1), len(zeilen) + 1)


def _inhaltsblatt(eigenschaften, sst):
    zeilen = [
        (1, [("A", "Transportkanal", 1)]),
        (2, [("A", "ID", 2), ("B", KANAL_ID, 0)]),
        (3, [("A", "Technischer Bezeichner des Transportkanals", 2), ("B", "SubjectAreaTransportChannel", 0)]),
        (4, [("A", "Transportkanal-Eigenschaften", 2), ("B", json.dumps(eigenschaften, ensure_ascii=False), 0)]),
        (7, [("A", "Arbeitsblatt-Zuordnungen", 1)]),
        (8, [("A", "Alias", 2), ("B", "Objekttyp-ID", 2), ("C", "Arbeitsblattname", 2)]),
        (9, [("A", "SubjectArea", 0), ("B", "a2c1a347-4b37-40f0-a4b8-775dfa8850bb", 0), ("C", "Ordnungsposition", 0)]),
        (10, [("A", "TopLevelSubjectArea", 0), ("B", "e9935f42-d085-4cbd-84fd-552c73d83b60", 0),
              ("C", "Ordnungspositionshierarchie", 0)]),
        (11, [("A", "DefaultSubjectArea", 0), ("B", "e3d04aac-f00b-4f1f-b514-7622d4a3b721", 0),
              ("C", "Ordnungssystem (Standardeinstel", 0)]),
        (12, [("A", "TenantGroup", 0), ("B", "0b4f2d10-7458-4e37-94dd-2dcb9936766f", 0)]),
        (13, [("A", "DeletionModeClassificationType", 0), ("B", "a3d4603b-7d18-4e73-ae79-83ea1d9f6d5c", 0)]),
    ]
    teile = []
    for nr, zellen in zeilen:
        teile.append('<x:row r="%d" spans="1:3">' % nr)
        for spalte, text, stil in zellen:
            teile.append('<x:c r="%s%d" s="%d" t="s"><x:v>%d</x:v></x:c>' % (spalte, nr, stil, sst.einfach(text)))
        teile.append("</x:row>")
    return (BOM + '<?xml version="1.0" encoding="utf-8"?><x:worksheet xmlns:r="%s" xmlns:x="%s"><x:dimension ref="A1:C13" />'
            '<x:sheetViews><x:sheetView workbookViewId="0" /></x:sheetViews><x:sheetFormatPr defaultRowHeight="15" />'
            '<x:sheetData>%s</x:sheetData><x:mergeCells count="2"><x:mergeCell ref="A1:B1" /><x:mergeCell ref="A7:C7" />'
            '</x:mergeCells></x:worksheet>' % (NS_R, NS, "".join(teile)))


def _stile():
    def xf(numfmt, schrift, umbruch):
        return ('<x:xf numFmtId="%d" fontId="%d" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyAlignment="1">'
                '<x:alignment horizontal="general" vertical="bottom" wrapText="%d" /></x:xf>' % (numfmt, schrift, umbruch))
    xfs = [xf(0, 0, 0), xf(0, 1, 0), xf(0, 2, 0), xf(0, 2, 0), xf(0, 2, 1), xf(0, 3, 0), xf(14, 0, 0), xf(0, 0, 1)]
    return (BOM + '<?xml version="1.0" encoding="utf-8"?><x:styleSheet xmlns:x="%s"><x:numFmts count="1"><x:numFmt numFmtId="0" '
            'formatCode="" /></x:numFmts><x:fonts count="4"><x:font><x:sz val="11" /><x:name val="Calibri" /></x:font>'
            '<x:font><x:b /><x:sz val="14" /><x:name val="Calibri" /></x:font><x:font><x:b /><x:sz val="11" />'
            '<x:name val="Calibri" /></x:font><x:font><x:u val="single" /><x:sz val="11" /><x:name val="Calibri" /></x:font>'
            '</x:fonts><x:fills count="2"><x:fill><x:patternFill patternType="none" /></x:fill><x:fill><x:patternFill '
            'patternType="gray125" /></x:fill></x:fills><x:borders count="1"><x:border><x:left /><x:right /><x:top />'
            '<x:bottom /><x:diagonal /></x:border></x:borders><x:cellStyleXfs count="1"><x:xf numFmtId="0" fontId="0" '
            'fillId="0" borderId="0" /></x:cellStyleXfs><x:cellXfs count="8">%s</x:cellXfs><x:cellStyles count="1">'
            '<x:cellStyle name="Normal" xfId="0" builtinId="0" /></x:cellStyles></x:styleSheet>' % (NS, "".join(xfs)))


def schreibe_export(pfad, app_titel, spalten, zeilen, hier_zeile, std_zeile, name="AN_TEST"):
    """Schreibt einen künstlichen Export. zeilen/hier_zeile/std_zeile: dict Eigenschaft -> Wert."""
    sst = _Zeichenketten()
    eigenschaften = {"AppVersion": "4.8.0.0 Test", "AppTitle": app_titel, "SubSubjectAreasTransportMode": 1,
                     "Name": name, "ExportDateTime": "2026-11-30T13:20:54.2227303+01:00",
                     "ExportingUserDisplayName": "Muster Hans (TEST)", "CultureString": "de-CH"}
    blatt1 = _inhaltsblatt(eigenschaften, sst)
    blatt2, ende2 = _tabellenblatt(spalten, zeilen, sst)
    hier_spalten = [("TransportID", None), ("Verfahrensbereich", "ActaNova.Domain.Classifications.TopLevelSubjectArea."
                                                               "ApplicationContext")] + [s for s in spalten[1:]
                                                                                         if not s[1].endswith("TopLevelSubjectArea")]
    blatt3, ende3 = _tabellenblatt(hier_spalten, [hier_zeile], sst)
    std_spalten = [s for s in spalten if not (s[1] or "").endswith("ShortName")]
    blatt4, ende4 = _tabellenblatt(std_spalten, [std_zeile], sst)
    workbook = (BOM + '<?xml version="1.0" encoding="utf-8"?><x:workbook xmlns:r="%s" xmlns:x="%s"><x:workbookPr '
                'codeName="ThisWorkbook" /><x:bookViews><x:workbookView firstSheet="0" activeTab="0" /></x:bookViews>'
                '<x:sheets><x:sheet name="Inhalt" sheetId="2" r:id="rId2" /><x:sheet name="Ordnungsposition" sheetId="3" '
                'r:id="rId3" /><x:sheet name="Ordnungspositionshierarchie" sheetId="4" r:id="rId4" /><x:sheet '
                'name="Ordnungssystem (Standardeinstel" sheetId="5" r:id="rId5" /></x:sheets><x:definedNames>'
                '<x:definedName name="_xlnm._FilterDatabase" localSheetId="1" hidden="1">\'Ordnungsposition\'!$A$1:%s'
                '</x:definedName><x:definedName name="_xlnm._FilterDatabase" localSheetId="2" hidden="1">'
                '\'Ordnungspositionshierarchie\'!$A$1:%s</x:definedName><x:definedName name="_xlnm._FilterDatabase" '
                'localSheetId="3" hidden="1">\'Ordnungssystem (Standardeinstel\'!$A$1:%s</x:definedName></x:definedNames>'
                '<x:calcPr calcId="125725" /></x:workbook>'
                % (NS_R, NS, ende2, ende3, ende4))
    rels = (BOM + '<?xml version="1.0" encoding="utf-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            'relationships"><Relationship Type="%s/sharedStrings" Target="/xl/sharedStrings.xml" Id="rId6" /><Relationship '
            'Type="%s/styles" Target="/xl/styles.xml" Id="rId7" /><Relationship Type="%s/worksheet" Target="/xl/worksheets/'
            'sheet1.xml" Id="rId2" /><Relationship Type="%s/worksheet" Target="/xl/worksheets/sheet2.xml" Id="rId3" />'
            '<Relationship Type="%s/worksheet" Target="/xl/worksheets/sheet3.xml" Id="rId4" /><Relationship Type="%s/worksheet" '
            'Target="/xl/worksheets/sheet4.xml" Id="rId5" /></Relationships>' % ((NS_R,) * 6))
    typen = (BOM + '<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml" />'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />'
             '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.'
             'sharedStrings+xml" /><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
             'spreadsheetml.styles+xml" />%s</Types>'
             % "".join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-'
                       'officedocument.spreadsheetml.worksheet+xml" />' % n for n in (1, 2, 3, 4)))
    wurzel = (BOM + '<?xml version="1.0" encoding="utf-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
              'relationships"><Relationship Type="%s/officeDocument" Target="/xl/workbook.xml" Id="R1" /></Relationships>' % NS_R)
    with zipfile.ZipFile(str(pfad), "w", zipfile.ZIP_DEFLATED) as paket:
        paket.writestr("xl/workbook.xml", workbook.encode("utf-8"))
        paket.writestr("_rels/.rels", wurzel.encode("utf-8"))
        paket.writestr("xl/sharedStrings.xml", sst.xml().encode("utf-8"))
        paket.writestr("xl/_rels/workbook.xml.rels", rels.encode("utf-8"))
        paket.writestr("xl/styles.xml", _stile().encode("utf-8"))
        paket.writestr("xl/worksheets/sheet1.xml", blatt1.encode("utf-8"))
        paket.writestr("xl/worksheets/sheet2.xml", blatt2.encode("utf-8"))
        paket.writestr("xl/worksheets/sheet3.xml", blatt3.encode("utf-8"))
        paket.writestr("xl/worksheets/sheet4.xml", blatt4.encode("utf-8"))
        paket.writestr("[Content_Types].xml", typen.encode("utf-8"))
    return pfad


# -----------------------------------------------------------------------------
# Beispiel-Ordnungssystem
# -----------------------------------------------------------------------------

def g(tid, eltern, kurz, titel, auswahl=True, trenner=None, **weitere):
    """Eine GEVER-Zeile; nicht genannte Eigenschaften werden geerbt ('*')."""
    zeile = {
        "TransportID": tid, "CanBeSelected": auswahl, "TopLevelSubjectArea": HIER_GEVER + ":TopLevelSubjectArea",
        "LeadingShortNameSeparator": trenner, "DelimiterPrefixForFile": STERN, "LeadingGroup": STERN,
        "ReferenceNumberCreationModeFile": STERN, "Remark": None,
        "ParentSubjectArea": (HIER_GEVER + ":TopLevelSubjectArea") if eltern is None else eltern + ":SubjectArea",
        "DataProtection": STERN, "PublicDisclosureIntention": STERN, "DefaultDeletionBackupYears": STERN,
        "DeletionModeMethod": None, "FileMappingDescription": STERN, "ShortName": kurz, "IsActive": True,
        "ValidFrom": DATUM, "Name:de": titel, "Name:fr": titel + " (fr)", "IsHidden": False,
        "DefaultDeletionModeCH": STERN, "ArchivalValueReasonOptional": None,
    }
    zeile.update(weitere)
    return zeile


def e(tid, eltern, kurz, titel, aktiv=False, auswahl=True, trenner=None, **weitere):
    """Eine E-Gov-Zeile; E-Gov führt die Werte (wie in echt) meist ausdrücklich."""
    zeile = {
        "TransportID": tid, "CanBeSelected": auswahl, "TopLevelSubjectArea": HIER_EGOV + ":TopLevelSubjectArea",
        "LeadingShortNameSeparator": trenner, "DelimiterPrefixForFile": "-", "LeadingGroup": "BAKOM-DIR:TenantGroup",
        "ReferenceNumberCreationModeFile": "Numerator", "Remark": None,
        "ParentSubjectArea": (HIER_EGOV + ":TopLevelSubjectArea") if eltern is None else eltern + ":SubjectArea",
        "PublicDisclosureIntention": ZUPRUEFEN, "DefaultDeletionBackupYears": 10, "DataProtection": DS_OFFEN,
        "ShortName": kurz, "IsActive": aktiv, "ValidFrom": DATUM, "Name:de": titel, "Name:fr": titel + " (fr)",
        "IsHidden": False, "DefaultDeletionModeCH": N, "ArchivalValueReasonOptional": None,
    }
    zeile.update(weitere)
    return zeile


def beispiel_gever():
    """Positionen des Beispiel-OS in GEVER (Liste von Zeilen)."""
    return [
        g("ActaNova-0-BAKOM", None, "0", "Führung", auswahl=False, trenner="-", LeadingGroup="BAKOM-DIR:TenantGroup",
          DefaultDeletionModeCH=A, DefaultDeletionBackupYears=10),
        g("ActaNova-4-BAKOM", None, "4", "Fernmeldedienste", auswahl=False, trenner="-", LeadingGroup="BAKOM-TP:TenantGroup",
          DefaultDeletionModeCH=N, DefaultDeletionBackupYears=5),
        g("ActaNova-9-BAKOM", None, "9", "Verschiedenes", auswahl=False, trenner="-", DefaultDeletionModeCH=N,
          DefaultDeletionBackupYears=0),
        g("ActaNova-01-BAKOM", "ActaNova-0-BAKOM", "1", "Leitung", auswahl=False),
        g("ActaNova-02-BAKOM", "ActaNova-0-BAKOM", "2", "Recht"),
        g("ActaNova-45-BAKOM", "ActaNova-4-BAKOM", "5", "Nummerierung", auswahl=False),
        g("ActaNova-91-BAKOM", "ActaNova-9-BAKOM", "1", "Test"),
        g("ActaNova-011-BAKOM", "ActaNova-01-BAKOM", "1", "Sitzungen", trenner=STERN, Remark="Protokolle und Einladungen",
          FileMappingDescription="Dossierbildung nach Sitzung"),
        g("ActaNova-012-BAKOM", "ActaNova-01-BAKOM", "2", "Planung", trenner=STERN, DataProtection=DS_VERTRAULICH),
        g("ActaNova-451-BAKOM", "ActaNova-45-BAKOM", "1", "Grundlagen E.164", auswahl=False, trenner=STERN),
        g("11111111-2222-3333-4444-555555555555", "ActaNova-45-BAKOM", "2", "Neue Rubrik", trenner=STERN,
          DefaultDeletionModeCH=A, ValidFrom=dt.datetime(2026, 3, 1)),
        g("ActaNova-451.0-BAKOM", "ActaNova-451-BAKOM", "0", "Allgemeines", auswahl=False, trenner=".", Remark=HINWEIS_EGOV,
          PublicDisclosureIntention=ZUGAENGLICH),
        g("AAAAAAAA-0000-0000-0000-000000000001", "ActaNova-451-BAKOM", "1", "Vorwahlnummer", auswahl=False, trenner=".",
          Remark=HINWEIS_EGOV, DefaultDeletionModeCH=S, DeletionModeMethod="Sampling",
          ArchivalValueReasonOptional="jedes 100. Dossier"),
        g("ActaNova-451.2-BAKOM", "ActaNova-451-BAKOM", "2", "Block von 1000 Nummern", auswahl=False, trenner=".",
          Remark="wird nicht mehr angeboten"),
        g("ActaNova-451.9-BAKOM", "ActaNova-451-BAKOM", "9", "Verschiedenes", trenner=".",
          FileMappingDescription="Position in eGov-BAKOM migriert und in GEVER deaktiviert"),
    ]


def beispiel_egov():
    """Positionen des Beispiel-OS in E-Gov (andere TransportIDs, teils andere Werte)."""
    return [
        e("0", None, "0", "Führung", auswahl=False, trenner="-", DefaultDeletionModeCH=OFFEN,
          DefaultDeletionBackupYears=STERN),
        e("4", None, "4", "Fernmeldedienste", aktiv=True, auswahl=False, trenner="-"),
        e("9", None, "9", "Verschiedenes", aktiv=True, auswahl=False, trenner="-", DefaultDeletionBackupYears=STERN),
        e("01", "0", "1", "Leitung", aktiv=True, auswahl=False, DefaultDeletionBackupYears=STERN),
        e("02", "0", "2", "Recht", DefaultDeletionModeCH=A),   # stimmt bereits vollständig mit GEVER überein
        e("45", "4", "5", "Nummerierung", aktiv=True, auswahl=False),
        e("91", "9", "1", "Test", DefaultDeletionModeCH=A),
        e("BBBBBBBB-0000-0000-0000-000000000092", "9", "2", "Support", aktiv=True, DefaultDeletionBackupYears=STERN,
          DefaultDeletionModeCH=STERN, PublicDisclosureIntention=STERN),
        e("011", "01", "1", "Sitzungen (alt)", DefaultDeletionBackupYears=STERN, ArchivalValueReasonOptional="Rechtliche Relevanz"),
        e("012", "01", "2", "Planung", aktiv=True, DefaultDeletionBackupYears=STERN),
        e("451", "45", "1", "Grundlagen E.164", aktiv=True, auswahl=False),
        e("451.0", "451", "0", "Allgemeines", aktiv=True, trenner="."),
        e("CCCCCCCC-0000-0000-0000-000000000002", "451", ".1", "Vorwahlnummer", Remark=HINWEIS_GEVER,
          ArchivalValueReasonOptional="Nachweis der Geschäftspraxis"),
        e("451.2", "451", "2", "Block von 1000 Nummern", aktiv=True, auswahl=False, trenner="."),
        e("451.9", "451", "9", "Verschiedenes", trenner=".", DefaultDeletionModeCH=S, PublicDisclosureIntention=ZUGAENGLICH),
    ]


def hierarchie(gever):
    hid = HIER_GEVER if gever else HIER_EGOV
    zeile = {"TransportID": hid, "ApplicationContext": "D218C573-0000-0000-0000-000000000000:ApplicationContext",
             "CanBeSelected": False, "ShortName": "BAKOM", "IsActive": True, "Name:de": "BAKOM", "IsHidden": False,
             "ParentSubjectArea": STANDARD + ":DefaultSubjectArea"}
    for name in ("LeadingShortNameSeparator", "DelimiterPrefixForFile", "LeadingGroup", "ReferenceNumberCreationModeFile",
                 "DataProtection", "PublicDisclosureIntention", "DefaultDeletionBackupYears", "DefaultDeletionModeCH",
                 "ArchivalValueReasonOptional", "FileMappingDescription"):
        zeile[name] = STERN
    return zeile


def standard(gever):
    zeile = {"TransportID": STANDARD, "CanBeSelected": False, "IsActive": True, "Name:de": "Standardordnungsposition",
             "IsHidden": True, "ReferenceNumberCreationModeFile": "Numerator", "DataProtection": DS_OFFEN}
    if gever:
        zeile.update({"DelimiterPrefixForFile": "-", "PublicDisclosureIntention": ZUPRUEFEN,
                      "DefaultDeletionBackupYears": 10, "DefaultDeletionModeCH": OFFEN})
    return zeile


def schreibe_beispiel(ordner, gever_zeilen=None, egov_zeilen=None,
                      gever_titel="Acta Nova UVEK TEST 4.8", egov_titel="EGov 4.8 Test"):
    """Schreibt beide Beispiel-Exporte in den Ordner und liefert (GEVER-Pfad, E-Gov-Pfad)."""
    gever_pfad = schreibe_export(ordner / "AN_GEVER_test.xlsx", gever_titel, SPALTEN_GEVER,
                                 beispiel_gever() if gever_zeilen is None else gever_zeilen,
                                 hierarchie(True), standard(True), name="AN_GEVER_test")
    egov_pfad = schreibe_export(ordner / "AN_EGOV_test.xlsx", egov_titel, SPALTEN_EGOV,
                                beispiel_egov() if egov_zeilen is None else egov_zeilen,
                                hierarchie(False), standard(False), name="AN_EGOV_test")
    return gever_pfad, egov_pfad
