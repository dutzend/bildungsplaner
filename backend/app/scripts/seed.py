# backend/app/scripts/seed.py

"""
Erstellt realistische Testdaten für die Bildungsplaner-App.
Wird beim Start automatisch ausgeführt (nur wenn DB leer).
"""

import sys
from datetime import date, time, timedelta
from passlib.context import CryptContext

from ..database import SessionLocal, engine
from ..models.base import Base
from ..models.benutzer import Benutzer, Rolle
from ..models.fachabteilung import Fachabteilung
from ..models.ausbilder import (
    Ausbilder, AusbilderModulBerechtigung,
)
from ..models.beruf import Beruf
from ..models.lehrgang import Lehrgang, ModulAbhaengigkeit
from ..models.klasse import Klasse
from ..models.raum import (
    Raum, RaumTyp, Ausstattung, AusstattungKategorie,
    RaumAusstattung, RaumModulZuordnung, EignungsStatus,
)
from ..models.firma import Firma
from ..models.berufsschule import Berufsschule, Berufsschulblock
from ..models.kalender import Zeitraster, Feiertag
from ..models.urlaub import AusbilderAbwesenheit, Urlaubskontingent

pwd = CryptContext(schemes=["bcrypt"])


def seed():
    db = SessionLocal()

    # Prüfen ob schon Daten da sind
    if db.query(Benutzer).count() > 0:
        print("✅ Datenbank enthält bereits Daten — Seed übersprungen.")
        db.close()
        return

    print("🌱 Erstelle Testdaten...")

    # ════════════════════════════════════════════
    # ZEITRASTER
    # ════════════════════════════════════════════
    raster = [
        (1,  "07:30", "08:15", False, "1. Stunde"),
        (2,  "08:15", "09:00", False, "2. Stunde"),
        (3,  "09:15", "10:00", False, "3. Stunde"),
        (4,  "10:00", "10:45", False, "4. Stunde"),
        (5,  "11:00", "11:45", False, "5. Stunde"),
        (6,  "11:45", "12:30", False, "6. Stunde"),
        (7,  "13:15", "14:00", False, "7. Stunde"),
        (8,  "14:00", "14:45", False, "8. Stunde"),
        (9,  "15:00", "15:45", False, "9. Stunde"),
        (10, "15:45", "16:30", False, "10. Stunde"),
    ]
    for nr, von, bis, pause, bez in raster:
        h1, m1 = map(int, von.split(":"))
        h2, m2 = map(int, bis.split(":"))
        db.add(Zeitraster(
            stunde_nr=nr, von_zeit=time(h1, m1),
            bis_zeit=time(h2, m2), ist_pause=pause,
            bezeichnung=bez,
        ))

    # ════════════════════════════════════════════
    # FEIERTAGE 2025 (NRW)
    # ════════════════════════════════════════════
    from workalendar.europe import NorthRhineWestphalia
    cal = NorthRhineWestphalia()
    for datum, name in cal.holidays(2025):
        db.add(Feiertag(
            datum=datum, name=name, bundesland="NW", jahr=2025,
        ))

    # ════════════════════════════════════════════
    # FACHABTEILUNGEN
    # ════════════════════════════════════════════
    abt_met = Fachabteilung(name="Metalltechnik", kuerzel="MET")
    abt_ele = Fachabteilung(name="Elektrotechnik", kuerzel="ELE")
    abt_kfz = Fachabteilung(name="Kfz-Technik", kuerzel="KFZ")
    abt_it  = Fachabteilung(name="Informationstechnik", kuerzel="IT")
    db.add_all([abt_met, abt_ele, abt_kfz, abt_it])
    db.flush()

    # ════════════════════════════════════════════
    # AUSSTATTUNG
    # ════════════════════════════════════════════
    beamer = Ausstattung(name="Beamer", kategorie=AusstattungKategorie.MEDIEN, ist_ortsfest=True)
    dreh = Ausstattung(name="Konventionelle Drehmaschine", kategorie=AusstattungKategorie.MASCHINE, ist_ortsfest=True)
    cnc = Ausstattung(name="CNC-Fräsmaschine", kategorie=AusstattungKategorie.MASCHINE, ist_ortsfest=True)
    hebebuehne = Ausstattung(name="2-Säulen-Hebebühne", kategorie=AusstattungKategorie.MASCHINE, ist_ortsfest=True)
    druckluft = Ausstattung(name="Druckluft 8 bar", kategorie=AusstattungKategorie.INFRASTRUKTUR, ist_ortsfest=True)
    pc = Ausstattung(name="PC-Arbeitsplatz", kategorie=AusstattungKategorie.IT, ist_ortsfest=True)
    sps = Ausstattung(name="SPS-Trainingsstand", kategorie=AusstattungKategorie.MASCHINE, ist_ortsfest=True)
    roboter = Ausstattung(name="Industrieroboter (Trainingsmodell)", kategorie=AusstattungKategorie.MASCHINE, ist_ortsfest=True)
    multimeter = Ausstattung(name="Digital-Multimeter", kategorie=AusstattungKategorie.WERKZEUG, ist_ortsfest=False)
    loetstation = Ausstattung(name="Lötstation", kategorie=AusstattungKategorie.WERKZEUG, ist_ortsfest=True)
    db.add_all([beamer, dreh, cnc, hebebuehne, druckluft, pc, sps, roboter, multimeter, loetstation])
    db.flush()

    # ════════════════════════════════════════════
    # RÄUME
    # ════════════════════════════════════════════
    raeume = {
        # Metalltechnik
        "w204": Raum(raumnummer="W-204", bezeichnung="Drehwerkstatt", raum_typ=RaumTyp.WERKSTATT, kapazitaet=16, fachabteilung_id=abt_met.id, gebaeude="Werkstatt", etage=2),
        "w206": Raum(raumnummer="W-206", bezeichnung="Fräswerkstatt", raum_typ=RaumTyp.WERKSTATT, kapazitaet=12, fachabteilung_id=abt_met.id, gebaeude="Werkstatt", etage=2),
        "w210": Raum(raumnummer="W-210", bezeichnung="CNC-Werkstatt", raum_typ=RaumTyp.CNC_WERKSTATT, kapazitaet=8, fachabteilung_id=abt_met.id, gebaeude="Werkstatt", etage=2),
        # Elektrotechnik
        "e205": Raum(raumnummer="E-205", bezeichnung="Robotik-Labor", raum_typ=RaumTyp.LABOR, kapazitaet=12, fachabteilung_id=abt_ele.id, gebaeude="Elektro", etage=2),
        "e208": Raum(raumnummer="E-208", bezeichnung="SPS-Labor", raum_typ=RaumTyp.LABOR, kapazitaet=16, fachabteilung_id=abt_ele.id, gebaeude="Elektro", etage=2),
        "e210": Raum(raumnummer="E-210", bezeichnung="Elektro-Werkstatt", raum_typ=RaumTyp.ELEKTROWERKSTATT, kapazitaet=16, fachabteilung_id=abt_ele.id, gebaeude="Elektro", etage=2),
        # Kfz
        "k301": Raum(raumnummer="K-301", bezeichnung="Kfz-Halle", raum_typ=RaumTyp.WERKSTATT, kapazitaet=12, fachabteilung_id=abt_kfz.id, gebaeude="Kfz", etage=0),
        # Allgemeine Räume
        "t101": Raum(raumnummer="T-101", bezeichnung="Theorieraum 1", raum_typ=RaumTyp.THEORIE, kapazitaet=30, fachabteilung_id=None, gebaeude="Haupt", etage=1),
        "t102": Raum(raumnummer="T-102", bezeichnung="Theorieraum 2", raum_typ=RaumTyp.THEORIE, kapazitaet=30, fachabteilung_id=None, gebaeude="Haupt", etage=1),
        "t103": Raum(raumnummer="T-103", bezeichnung="Theorieraum 3", raum_typ=RaumTyp.THEORIE, kapazitaet=24, fachabteilung_id=None, gebaeude="Haupt", etage=1),
        "pc1": Raum(raumnummer="PC-01", bezeichnung="PC-Raum 1", raum_typ=RaumTyp.PC_RAUM, kapazitaet=20, fachabteilung_id=None, gebaeude="Haupt", etage=2),
    }
    db.add_all(raeume.values())
    db.flush()

    # Raumausstattung
    ausstattungen = [
        (raeume["w204"], dreh, 8), (raeume["w204"], druckluft, 1), (raeume["w204"], beamer, 1),
        (raeume["w206"], druckluft, 1), (raeume["w206"], beamer, 1),
        (raeume["w210"], cnc, 4), (raeume["w210"], druckluft, 1), (raeume["w210"], pc, 4),
        (raeume["e205"], roboter, 4), (raeume["e205"], pc, 8), (raeume["e205"], beamer, 1),
        (raeume["e208"], sps, 8), (raeume["e208"], pc, 8), (raeume["e208"], beamer, 1),
        (raeume["e210"], loetstation, 16), (raeume["e210"], multimeter, 16), (raeume["e210"], beamer, 1),
        (raeume["k301"], hebebuehne, 4), (raeume["k301"], druckluft, 1),
        (raeume["t101"], beamer, 1), (raeume["t102"], beamer, 1), (raeume["t103"], beamer, 1),
        (raeume["pc1"], pc, 20), (raeume["pc1"], beamer, 1),
    ]
    for raum, ausst, anz in ausstattungen:
        db.add(RaumAusstattung(raum_id=raum.id, ausstattung_id=ausst.id, anzahl=anz))

    # ════════════════════════════════════════════
    # BERUFE
    # ════════════════════════════════════════════
    berufe = {
        "im": Beruf(name="Industriemechaniker/in", kuerzel="IM", fachabteilung_id=abt_met.id, ausbildungsdauer_monate=42),
        "eat": Beruf(name="Elektroniker/in für Automatisierungstechnik", kuerzel="EAT", fachabteilung_id=abt_ele.id, ausbildungsdauer_monate=42),
        "kfz": Beruf(name="Kfz-Mechatroniker/in", kuerzel="KFZ", fachabteilung_id=abt_kfz.id, ausbildungsdauer_monate=42),
        "fisi": Beruf(name="Fachinformatiker/in Systemintegration", kuerzel="FISI", fachabteilung_id=abt_it.id, ausbildungsdauer_monate=36),
    }
    db.add_all(berufe.values())
    db.flush()

    # ════════════════════════════════════════════
    # LEHRGÄNGE MIT ABHÄNGIGKEITEN
    # ════════════════════════════════════════════
    lehrgaenge = {}

    # Elektrotechnik-Lehrgänge
    eat_lg = [
        ("GL-E",   "Grundlagen Elektrotechnik",  1, 1, 10, 1),
        ("GL-INF", "Grundlagen Informatik",       1, 1, 5,  2),
        ("LOET",   "Löttechnik",                  1, 1, 5,  3),
        ("MESS",   "Messtechnik Grundlagen",      1, 1, 5,  4),
        ("SPS-G",  "SPS Grundlagen",              2, 2, 10, 5),
        ("SPS-A",  "SPS Aufbau",                  2, 3, 10, 6),
        ("ROB-1",  "Robotik 1",                   2, 2, 5,  7),
        ("ROB-2",  "Robotik 2",                   3, 3, 10, 8),
        ("MESS-A", "Messtechnik Aufbau",          2, 2, 5,  9),
    ]
    for kuerzel, name, lj_von, lj_bis, tage, reihe in eat_lg:
        lg = Lehrgang(
            name=name, kuerzel=kuerzel, beruf_id=berufe["eat"].id,
            lehrjahr_von=lj_von, lehrjahr_bis=lj_bis,
            dauer_tage=tage, reihenfolge=reihe,
        )
        db.add(lg)
        lehrgaenge[kuerzel] = lg

    db.flush()

    # Abhängigkeiten
    abhaengigkeiten = [
        ("SPS-G",  "GL-E"),     # SPS GL braucht GL Elektro
        ("SPS-G",  "GL-INF"),   # SPS GL braucht GL Informatik
        ("SPS-A",  "SPS-G"),    # SPS Aufbau braucht SPS GL
        ("ROB-1",  "GL-INF"),   # Robotik 1 braucht GL Informatik
        ("ROB-2",  "ROB-1"),    # Robotik 2 braucht Robotik 1
        ("ROB-2",  "SPS-G"),    # Robotik 2 braucht SPS GL
        ("MESS",   "GL-E"),     # Messtechnik braucht GL Elektro
        ("MESS-A", "MESS"),     # Messtechnik Aufbau braucht GL
    ]
    for lg_kuerzel, voraus_kuerzel in abhaengigkeiten:
        db.add(ModulAbhaengigkeit(
            lehrgang_id=lehrgaenge[lg_kuerzel].id,
            voraussetzung_id=lehrgaenge[voraus_kuerzel].id,
            ist_zwingend=True,
        ))

    # ════════════════════════════════════════════
    # AUSBILDER
    # ════════════════════════════════════════════
    ausbilder_daten = [
        # Elektro
        ("Weber",    "Sandra",  "P-001", abt_ele.id, True),
        ("Yilmaz",   "Mehmet",  "P-002", abt_ele.id, True),
        ("Schmidt",  "Thomas",  "P-003", abt_ele.id, True),
        ("König",    "Petra",   "P-004", abt_ele.id, True),
        # Metall
        ("Koch",     "Andreas", "P-010", abt_met.id, True),
        ("Lang",     "Michael", "P-011", abt_met.id, True),
        ("Fischer",  "Sabine",  "P-012", abt_met.id, True),
        # Kfz
        ("Braun",    "Jürgen",  "P-020", abt_kfz.id, True),
        ("Müller",   "Frank",   "P-021", abt_kfz.id, True),
        # IT
        ("Meier",    "Lisa",    "P-030", abt_it.id,  True),
    ]
    ausbilder = {}
    for nn, vn, pnr, abt, aktiv in ausbilder_daten:
        a = Ausbilder(
            nachname=nn, vorname=vn, personalnummer=pnr,
            fachabteilung_id=abt, aktiv=aktiv,
            email=f"{vn.lower()}.{nn.lower()}@bildungszentrum.de",
        )
        db.add(a)
        ausbilder[pnr] = a
    db.flush()

    # Modul-Berechtigungen (binär: kann oder kann nicht)
    berechtigungen = {
        "P-001": ["GL-E", "GL-INF", "LOET", "MESS", "SPS-G", "SPS-A", "ROB-1", "ROB-2", "MESS-A"],  # Weber: kann alles
        "P-002": ["GL-E", "GL-INF", "SPS-G", "ROB-1"],          # Yilmaz
        "P-003": ["GL-E", "LOET", "MESS", "MESS-A"],            # Schmidt: KEIN Robotik!
        "P-004": ["GL-E", "GL-INF", "SPS-G", "SPS-A"],          # König
    }
    for pnr, module in berechtigungen.items():
        for kuerzel in module:
            if kuerzel in lehrgaenge:
                db.add(AusbilderModulBerechtigung(
                    ausbilder_id=ausbilder[pnr].id,
                    lehrgang_id=lehrgaenge[kuerzel].id,
                    aktiv=True,
                ))

    # Raum-Modul-Zuordnungen
    raum_zuordnungen = [
        (raeume["e205"], lehrgaenge["ROB-1"], EignungsStatus.BEVORZUGT, 10, 8),
        (raeume["e205"], lehrgaenge["ROB-2"], EignungsStatus.BEVORZUGT, 10, 8),
        (raeume["e208"], lehrgaenge["SPS-G"], EignungsStatus.BEVORZUGT, 10, None),
        (raeume["e208"], lehrgaenge["SPS-A"], EignungsStatus.BEVORZUGT, 10, None),
        (raeume["e210"], lehrgaenge["GL-E"],  EignungsStatus.FREIGEGEBEN, 5, None),
        (raeume["e210"], lehrgaenge["LOET"],  EignungsStatus.BEVORZUGT, 10, None),
        (raeume["e210"], lehrgaenge["MESS"],  EignungsStatus.FREIGEGEBEN, 5, None),
    ]
    for raum, lg, eignung, prio, max_tn in raum_zuordnungen:
        db.add(RaumModulZuordnung(
            raum_id=raum.id, lehrgang_id=lg.id,
            eignung=eignung, prioritaet=prio,
            max_teilnehmer_override=max_tn,
        ))

    # ════════════════════════════════════════════
    # FIRMEN + KLASSEN + AZUBIS
    # ════════════════════════════════════════════
    firma1 = Firma(name="Siemens AG", kundennummer="K-001", ort="Essen")
    firma2 = Firma(name="ThyssenKrupp Steel", kundennummer="K-002", ort="Duisburg")
    firma3 = Firma(name="Autohaus Schmidt", kundennummer="K-003", ort="Dortmund")
    db.add_all([firma1, firma2, firma3])
    db.flush()

    klassen_daten = [
        ("EAT-23-A", berufe["eat"].id, 2, ausbilder["P-001"].id),
        ("EAT-23-B", berufe["eat"].id, 2, ausbilder["P-002"].id),
        ("EAT-24-A", berufe["eat"].id, 1, ausbilder["P-003"].id),
        ("IM-24-A",  berufe["im"].id,  1, ausbilder["P-010"].id),
        ("IM-24-B",  berufe["im"].id,  1, ausbilder["P-011"].id),
        ("KFZ-24-A", berufe["kfz"].id, 1, ausbilder["P-020"].id),
    ]
    klassen = {}
    for bez, beruf_id, lj, ga_id in klassen_daten:
        k = Klasse(
            bezeichnung=bez, beruf_id=beruf_id,
            ausbildungsjahr=lj,
            gruppenausbilder_id=ga_id,
            startdatum=date(2024, 9, 1),
            aktiv=True,
        )
        db.add(k)
        klassen[bez] = k
    db.flush()

    # ════════════════════════════════════════════
    # BERUFSSCHULBLÖCKE
    # ════════════════════════════════════════════
    bs = Berufsschule(name="Hans-Böckler-Berufskolleg", kuerzel="HBK", ort="Essen")
    db.add(bs)
    db.flush()

    bs_bloecke = [
        ("EAT-23-A", 6,  8,  2025),
        ("EAT-23-A", 16, 18, 2025),
        ("EAT-23-B", 8,  10, 2025),
        ("EAT-23-B", 20, 22, 2025),
        ("EAT-24-A", 4,  5,  2025),
        ("EAT-24-A", 14, 15, 2025),
    ]
    for klasse_bez, kw_von, kw_bis, jahr in bs_bloecke:
        montag = date.fromisocalendar(jahr, kw_von, 1)
        freitag = date.fromisocalendar(jahr, kw_bis, 5)
        db.add(Berufsschulblock(
            klasse_id=klassen[klasse_bez].id,
            berufsschule_id=bs.id,
            von_datum=montag, bis_datum=freitag,
            schuljahr="2024/2025", bestaetigt=True,
        ))

    # ════════════════════════════════════════════
    # URLAUB
    # ════════════════════════════════════════════
    db.add(AusbilderAbwesenheit(
        ausbilder_id=ausbilder["P-001"].id,
        typ="urlaub",
        von_datum=date(2025, 2, 17),
        bis_datum=date(2025, 2, 21),
        genehmigungs_status="genehmigt",
    ))

    # ════════════════════════════════════════════
    # BENUTZER-ACCOUNTS
    # ════════════════════════════════════════════
    benutzer = [
        ("admin",     "admin",     Rolle.ADMIN,             None),
        ("zentrale",  "zentrale",  Rolle.ZENTRALE_PLANUNG,  None),
        ("tl.koenig", "passwort",  Rolle.TEAMLEITER,        ausbilder["P-004"].id),
        ("tl.koch",   "passwort",  Rolle.TEAMLEITER,        ausbilder["P-010"].id),
        ("tl.mueller", "passwort", Rolle.TEAMLEITER,        ausbilder["P-021"].id),
        ("weber",     "passwort",  Rolle.AUSBILDER,         ausbilder["P-001"].id),
        ("yilmaz",    "passwort",  Rolle.AUSBILDER,         ausbilder["P-002"].id),
    ]
    for username, pw, rolle, ausb_id in benutzer:
        db.add(Benutzer(
            benutzername=username,
            passwort_hash=pwd.hash(pw),
            rolle=rolle,
            ausbilder_id=ausb_id,
        ))

    # ════════════════════════════════════════════
    # COMMIT
    # ════════════════════════════════════════════
    db.commit()
    db.close()

    print("✅ Testdaten erfolgreich erstellt!")
    print()
    print("   ACCOUNTS:")
    print("   ─────────────────────────────────────")
    print("   admin      / admin      (Administrator)")
    print("   zentrale   / zentrale   (Zentrale Planung)")
    print("   tl.koenig  / passwort   (Teamleiter Elektro)")
    print("   tl.koch    / passwort   (Teamleiter Metall)")
    print("   tl.mueller / passwort   (Teamleiter Kfz)")
    print("   weber      / passwort   (Ausbilderin Elektro)")
    print("   yilmaz     / passwort   (Ausbilder Elektro)")


if __name__ == "__main__":
    # Tabellen erstellen falls nötig
    Base.metadata.create_all(bind=engine)
    seed()