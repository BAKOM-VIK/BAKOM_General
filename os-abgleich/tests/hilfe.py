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
    ("Maximale Dossier-Verschachtelungstiefe", SA + "MaxSubFileNestingLevelForFile"),
    ("Vorlage für Anlage \"Kopieempfänger\"", SA + "CopyRecipientsAttachmentTemplate"),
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
    ("Gültig bis", BC + "ValidTo"),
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
    ("Maximale Dossier-Verschachtelungstiefe", SA + "MaxSubFileNestingLevelForFile"),
    ("Vorlage für Anlage \"Kopieempfänger\"", SA + "CopyRecipientsAttachmentTemplate"),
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
    ("Gültig bis", BC + "ValidTo"),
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
VORLAGE = "B79B3ED9-0000-0000-0000-00000000CCCC:AuxiliaryTemplate"   # Vorlage, die es nur in GEVER gibt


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


ALIASE_OS = [("SubjectArea", "a2c1a347-4b37-40f0-a4b8-775dfa8850bb", "Ordnungsposition"),
             ("TopLevelSubjectArea", "e9935f42-d085-4cbd-84fd-552c73d83b60", "Ordnungspositionshierarchie"),
             ("DefaultSubjectArea", "e3d04aac-f00b-4f1f-b514-7622d4a3b721", "Ordnungssystem (Standardeinstel"),
             ("TenantGroup", "0b4f2d10-7458-4e37-94dd-2dcb9936766f", None),
             ("DeletionModeClassificationType", "a3d4603b-7d18-4e73-ae79-83ea1d9f6d5c", None)]
ALIASE_GRUPPEN = [("Group", "aa1761a4-226c-4ebe-91f0-8fff4974b175", "Gruppe (System)"),
                  ("Role", "23c68c62-5b0f-4857-8df2-c161c0077745", "Rolle"),
                  ("GroupType", "bdbb9696-177b-4b73-98cf-321b2fbead0c", None),
                  ("Position", "5bbe6c4d-dc88-4a27-8bff-0ac62ee34333", None),
                  ("User", "759da370-e2c4-4221-b878-be378c916042", None)]


def _inhaltsblatt(eigenschaften, sst, bezeichner="SubjectAreaTransportChannel", kanal_id=KANAL_ID, aliase=ALIASE_OS):
    zeilen = [
        (1, [("A", "Transportkanal", 1)]),
        (2, [("A", "ID", 2), ("B", kanal_id, 0)]),
        (3, [("A", "Technischer Bezeichner des Transportkanals", 2), ("B", bezeichner, 0)]),
        (4, [("A", "Transportkanal-Eigenschaften", 2), ("B", json.dumps(eigenschaften, ensure_ascii=False), 0)]),
        (7, [("A", "Arbeitsblatt-Zuordnungen", 1)]),
        (8, [("A", "Alias", 2), ("B", "Objekttyp-ID", 2), ("C", "Arbeitsblattname", 2)]),
    ]
    for nr, (alias, objekttyp, blatt) in enumerate(aliase, start=9):
        zeilen.append((nr, [("A", alias, 0), ("B", objekttyp, 0)] + ([("C", blatt, 0)] if blatt else [])))
    teile = []
    for nr, zellen in zeilen:
        teile.append('<x:row r="%d" spans="1:3">' % nr)
        for spalte, text, stil in zellen:
            teile.append('<x:c r="%s%d" s="%d" t="s"><x:v>%d</x:v></x:c>' % (spalte, nr, stil, sst.einfach(text)))
        teile.append("</x:row>")
    return (BOM + '<?xml version="1.0" encoding="utf-8"?><x:worksheet xmlns:r="%s" xmlns:x="%s"><x:dimension ref="A1:C%d" />'
            '<x:sheetViews><x:sheetView workbookViewId="0" /></x:sheetViews><x:sheetFormatPr defaultRowHeight="15" />'
            '<x:sheetData>%s</x:sheetData><x:mergeCells count="2"><x:mergeCell ref="A1:B1" /><x:mergeCell ref="A7:C7" />'
            '</x:mergeCells></x:worksheet>' % (NS_R, NS, zeilen[-1][0], "".join(teile)))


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


def _paket(pfad, blaetter, sst):
    """Schreibt die Arbeitsmappe. blaetter: Liste (Name, XML, Ende des Filterbereichs oder None)."""
    namen, verweise, typen_blatt, definierte = [], [], [], []
    for index, (name, _xml, ende) in enumerate(blaetter):
        namen.append('<x:sheet name="%s" sheetId="%d" r:id="rId%d" />' % (name, index + 2, index + 2))
        verweise.append('<Relationship Type="%s/worksheet" Target="/xl/worksheets/sheet%d.xml" Id="rId%d" />'
                        % (NS_R, index + 1, index + 2))
        typen_blatt.append('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-'
                           'officedocument.spreadsheetml.worksheet+xml" />' % (index + 1))
        if ende:
            definierte.append('<x:definedName name="_xlnm._FilterDatabase" localSheetId="%d" hidden="1">\'%s\'!$A$1:%s'
                              '</x:definedName>' % (index, name, ende))
    workbook = (BOM + '<?xml version="1.0" encoding="utf-8"?><x:workbook xmlns:r="%s" xmlns:x="%s"><x:workbookPr '
                'codeName="ThisWorkbook" /><x:bookViews><x:workbookView firstSheet="0" activeTab="0" /></x:bookViews>'
                '<x:sheets>%s</x:sheets><x:definedNames>%s</x:definedNames><x:calcPr calcId="125725" /></x:workbook>'
                % (NS_R, NS, "".join(namen), "".join(definierte)))
    rels = (BOM + '<?xml version="1.0" encoding="utf-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            'relationships"><Relationship Type="%s/sharedStrings" Target="/xl/sharedStrings.xml" Id="rId90" /><Relationship '
            'Type="%s/styles" Target="/xl/styles.xml" Id="rId91" />%s</Relationships>' % (NS_R, NS_R, "".join(verweise)))
    typen = (BOM + '<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml" />'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml" />'
             '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.'
             'sharedStrings+xml" /><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.'
             'spreadsheetml.styles+xml" />%s</Types>' % "".join(typen_blatt))
    wurzel = (BOM + '<?xml version="1.0" encoding="utf-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
              'relationships"><Relationship Type="%s/officeDocument" Target="/xl/workbook.xml" Id="R1" /></Relationships>' % NS_R)
    with zipfile.ZipFile(str(pfad), "w", zipfile.ZIP_DEFLATED) as paket:
        paket.writestr("xl/workbook.xml", workbook.encode("utf-8"))
        paket.writestr("_rels/.rels", wurzel.encode("utf-8"))
        paket.writestr("xl/sharedStrings.xml", sst.xml().encode("utf-8"))
        paket.writestr("xl/_rels/workbook.xml.rels", rels.encode("utf-8"))
        paket.writestr("xl/styles.xml", _stile().encode("utf-8"))
        for index, (_name, xml, _ende) in enumerate(blaetter):
            paket.writestr("xl/worksheets/sheet%d.xml" % (index + 1), xml.encode("utf-8"))
        paket.writestr("[Content_Types].xml", typen.encode("utf-8"))
    return pfad


def schreibe_export(pfad, app_titel, spalten, zeilen, hier_zeile, std_zeile, name="AN_TEST"):
    """Schreibt einen künstlichen Export des Ordnungssystems. zeilen/hier_zeile/std_zeile: dict Eigenschaft -> Wert."""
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
    return _paket(pfad, [("Inhalt", blatt1, None), ("Ordnungsposition", blatt2, ende2),
                         ("Ordnungspositionshierarchie", blatt3, ende3),
                         ("Ordnungssystem (Standardeinstel", blatt4, ende4)], sst)


# -----------------------------------------------------------------------------
# Gruppen-Exporte (Transportkanal GroupTransportChannel)
# -----------------------------------------------------------------------------

SPALTEN_GRUPPEN = [
    ("TransportID", None),
    ("Übergeordnete Gruppe", "Remotion.SecurityManager.Domain.OrganizationalStructure.Group.Parent"),
    ("E-Mail-Adresse", "ActaNova.Domain.OrganizationalStructureInheritablePropertiesMixinBase.EMailAddress"),
    ("Aktiv", "Rubicon.Domain.TenantBoundOrganizationalStructure.TenantGroupAwareGroupMixin.IsActive"),
    ("Name:de", "Rubicon.Domain.MultilingualProperties.MultilingualGroupMixin.MultilingualName:de"),
    ("Kurzbezeichnung:de", "Rubicon.Domain.MultilingualProperties.MultilingualGroupMixin.MultilingualShortName:de"),
]
SPALTEN_ROLLEN = [
    ("TransportID", None),
    ("Gruppe", "Remotion.SecurityManager.Domain.OrganizationalStructure.Role.Group"),
    ("Stelle", "Remotion.SecurityManager.Domain.OrganizationalStructure.Role.Position"),
    ("Benutzer", "Remotion.SecurityManager.Domain.OrganizationalStructure.Role.User"),
]
TESTBENUTZER = "LDAPSynced_p-0000001"   # erfundene Kennung; darf in keiner Ausgabe des Werkzeugs erscheinen

# erfundene TransportIDs für Gruppen, die in den beiden Systemen verschieden heissen
G_SND = "44444444-0000-0000-0000-00000000aaaa"   # GEVER: Sektion Sicherheit
E_SND = "55555555-0000-0000-0000-00000000bbbb"   # E-Gov: dieselbe Sektion, andere TransportID
G_DO = "66666666-0000-0000-0000-00000000aaaa"    # GEVER: Digital Office (in E-Gov nicht vorhanden)
E_NUM = "77777777-0000-0000-0000-00000000bbbb"   # E-Gov: eigene Untergruppe «Numbering»


def gruppe(tid, kurz, name, eltern=None, aktiv=True):
    return {"TransportID": tid, "Parent": eltern + ":Group" if eltern else None, "EMailAddress": STERN,
            "IsActive": aktiv, "MultilingualName:de": name, "MultilingualShortName:de": kurz}


def beispiel_gruppen_gever():
    return [
        gruppe("BAKOM-DIR", "BAKOM-DIR", "Direktion"),
        gruppe("BAKOM-TP", "BAKOM-TP", "Abteilung Telecomdienste", "BAKOM-DIR"),
        gruppe("BAKOM-TP-NA", "BAKOM-TP-NA", "Sektion Nummerierung", "BAKOM-TP"),
        gruppe(G_SND, "BAKOM-TP-SND", "Sektion Sicherheit", "BAKOM-TP"),
        gruppe(G_DO, "BAKOM-DIR-DO", "Digital Office", "BAKOM-DIR"),
        gruppe("BAKOM-ALT", "BAKOM-ALT", "Aufgelöste Sektion", "BAKOM-DIR"),
    ]


def beispiel_gruppen_egov():
    return [
        gruppe("BAKOM-DIR", "BAKOM-DIR", "Direktion"),
        gruppe("BAKOM-TP", "BAKOM-TP", "Abteilung Telecomdienste", "BAKOM-DIR"),
        gruppe("BAKOM-TP-NA", "BAKOM-TP-NA", "Sektion Nummerierung", "BAKOM-TP"),
        gruppe(E_SND, "BAKOM-TP-SND", "Sektion Sicherheit", "BAKOM-TP"),
        gruppe(E_NUM, "TP-NA-Numbering", "TP-NA Numbering", "BAKOM-TP-NA"),
        gruppe("BAKOM-GDS", "BAKOM-GDS", "Geschäftsstelle Digitale Schweiz", "BAKOM-DIR"),
        gruppe("BAKOM-ALT", "BAKOM-ALT", "Aufgelöste Sektion", "BAKOM-DIR", aktiv=False),
    ]


def schreibe_gruppenexport(pfad, app_titel, gruppen):
    sst = _Zeichenketten()
    eigenschaften = {"AppVersion": "4.8.0.0 Test", "AppTitle": app_titel, "IncludeSubGroups": 1, "IncludeRoles": 1,
                     "Name": "Gruppen Test", "ExportDateTime": "2026-12-02T16:15:30.3424322+01:00",
                     "ExportingUserDisplayName": "Muster Hans (TEST)", "CultureString": "de-CH"}
    blatt1 = _inhaltsblatt(eigenschaften, sst, "GroupTransportChannel", "3ba4301b-8084-48c6-9f4a-3f8d1c4ea8b5", ALIASE_GRUPPEN)
    blatt2, ende2 = _tabellenblatt(SPALTEN_GRUPPEN, gruppen, sst)
    rollen = [{"TransportID": "R-%04d" % nr, "Group": eintrag["TransportID"] + ":Group",
               "Position": "21036A54-0000-0000-0000-000000000000:Position", "User": TESTBENUTZER + ":User"}
              for nr, eintrag in enumerate(gruppen)]
    blatt3, ende3 = _tabellenblatt(SPALTEN_ROLLEN, rollen, sst)
    return _paket(pfad, [("Inhalt", blatt1, None), ("Gruppe (System)", blatt2, ende2), ("Rolle", blatt3, ende3)], sst)


def schreibe_gruppen(ordner, gever_gruppen=None, egov_gruppen=None,
                     gever_titel="Acta Nova UVEK TEST 4.8", egov_titel="EGov 4.8 Test"):
    """Schreibt beide Gruppen-Exporte und liefert (GEVER-Pfad, E-Gov-Pfad)."""
    gever = schreibe_gruppenexport(ordner / "AN_GEVER_Gruppen_test.xlsx", gever_titel,
                                   beispiel_gruppen_gever() if gever_gruppen is None else gever_gruppen)
    egov = schreibe_gruppenexport(ordner / "AN_EGOV_Gruppen_test.xlsx", egov_titel,
                                  beispiel_gruppen_egov() if egov_gruppen is None else egov_gruppen)
    return gever, egov


def beispiel_mit_gruppen():
    """Beispiel-OS, in dem die federführenden Organisationseinheiten alle Fälle der Übersetzung abdecken.

    GEVER                                   E-Gov heute            erwartet in der Importdatei
    0, 01, 02  BAKOM-DIR (geerbt)           DIR / DIR / leer       02: DIR (bisher leer)
    011        Digital Office (nur GEVER)   DIR                    bleibt DIR (keine Entsprechung) + Hinweis
    012        BAKOM-ALT                    DIR                    bleibt DIR (in E-Gov inaktiv) + Hinweis
    4          BAKOM-TP                     DIR                    TP (andere Gruppe)
    45, 452    Sektion Sicherheit (GUID)    DIR / –                E-Gov-GUID der Sektion (gleiche Bezeichnung)
    451, 451.x BAKOM-TP                     DIR; 451.0: Numbering  TP; 451.0 bleibt (E-Gov-eigene Untergruppe)
    9, 91      leer                         DIR                    bleibt DIR (GEVER leer)
    """
    gever = beispiel_gever()
    for zeile in gever:
        tid = zeile["TransportID"]
        if tid == "ActaNova-011-BAKOM":
            zeile["LeadingGroup"] = G_DO + ":TenantGroup"
        elif tid == "ActaNova-012-BAKOM":
            zeile["LeadingGroup"] = "BAKOM-ALT:TenantGroup"
        elif tid == "ActaNova-45-BAKOM":
            zeile["LeadingGroup"] = G_SND + ":TenantGroup"
        elif tid == "ActaNova-451-BAKOM":
            zeile["LeadingGroup"] = "BAKOM-TP:TenantGroup"
    egov = beispiel_egov()
    for zeile in egov:
        if zeile["TransportID"] == "02":
            zeile["LeadingGroup"] = None
        elif zeile["TransportID"] == "451.0":
            zeile["LeadingGroup"] = E_NUM + ":TenantGroup"
    return gever, egov


# -----------------------------------------------------------------------------
# Beispiel-Ordnungssystem
# -----------------------------------------------------------------------------

def g(tid, eltern, kurz, titel, auswahl=True, trenner=None, **weitere):
    """Eine GEVER-Zeile; nicht genannte Eigenschaften werden geerbt ('*')."""
    zeile = {
        "TransportID": tid, "CanBeSelected": auswahl, "TopLevelSubjectArea": HIER_GEVER + ":TopLevelSubjectArea",
        "LeadingShortNameSeparator": trenner, "DelimiterPrefixForFile": STERN, "LeadingGroup": STERN,
        "MaxSubFileNestingLevelForFile": STERN, "CopyRecipientsAttachmentTemplate": STERN, "ValidTo": None,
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
        "MaxSubFileNestingLevelForFile": STERN, "CopyRecipientsAttachmentTemplate": STERN, "ValidTo": None,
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


def hierarchie(gever, **weitere):
    hid = HIER_GEVER if gever else HIER_EGOV
    zeile = {"TransportID": hid, "ApplicationContext": "D218C573-0000-0000-0000-000000000000:ApplicationContext",
             "CanBeSelected": False, "ShortName": "BAKOM", "IsActive": True, "Name:de": "BAKOM", "IsHidden": False,
             "ParentSubjectArea": STANDARD + ":DefaultSubjectArea"}
    for name in ("LeadingShortNameSeparator", "DelimiterPrefixForFile", "LeadingGroup", "ReferenceNumberCreationModeFile",
                 "DataProtection", "PublicDisclosureIntention", "DefaultDeletionBackupYears", "DefaultDeletionModeCH",
                 "ArchivalValueReasonOptional", "FileMappingDescription", "MaxSubFileNestingLevelForFile",
                 "CopyRecipientsAttachmentTemplate"):
        zeile[name] = STERN
    zeile.update(weitere)
    return zeile


def standard(gever, **weitere):
    zeile = {"TransportID": STANDARD, "CanBeSelected": False, "IsActive": True, "Name:de": "Standardordnungsposition",
             "IsHidden": True, "ReferenceNumberCreationModeFile": "Numerator", "DataProtection": DS_OFFEN}
    if gever:
        zeile.update({"DelimiterPrefixForFile": "-", "PublicDisclosureIntention": ZUPRUEFEN,
                      "DefaultDeletionBackupYears": 10, "DefaultDeletionModeCH": OFFEN})
    zeile.update(weitere)
    return zeile


def schreibe_beispiel(ordner, gever_zeilen=None, egov_zeilen=None,
                      gever_titel="Acta Nova UVEK TEST 4.8", egov_titel="EGov 4.8 Test",
                      gever_hierarchie=None, gever_standard=None, egov_hierarchie=None, egov_standard=None):
    """Schreibt beide Beispiel-Exporte in den Ordner und liefert (GEVER-Pfad, E-Gov-Pfad).

    Mit gever_hierarchie/gever_standard/egov_hierarchie/egov_standard (dict Eigenschaft -> Wert) lassen sich
    einzelne Werte des Ordnungssystems bzw. der Standardeinstellung abweichend setzen."""
    gever_pfad = schreibe_export(ordner / "AN_GEVER_test.xlsx", gever_titel, SPALTEN_GEVER,
                                 beispiel_gever() if gever_zeilen is None else gever_zeilen,
                                 hierarchie(True, **(gever_hierarchie or {})), standard(True, **(gever_standard or {})),
                                 name="AN_GEVER_test")
    egov_pfad = schreibe_export(ordner / "AN_EGOV_test.xlsx", egov_titel, SPALTEN_EGOV,
                                beispiel_egov() if egov_zeilen is None else egov_zeilen,
                                hierarchie(False, **(egov_hierarchie or {})), standard(False, **(egov_standard or {})),
                                name="AN_EGOV_test")
    return gever_pfad, egov_pfad


def aendere(zeilen, tid, **werte):
    """Setzt in der Zeile mit dieser TransportID einzelne Werte und liefert die Liste zurück."""
    treffer = [zeile for zeile in zeilen if zeile["TransportID"] == tid]
    assert len(treffer) == 1, tid
    treffer[0].update(werte)
    return zeilen
