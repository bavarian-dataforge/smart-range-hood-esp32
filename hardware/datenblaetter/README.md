# Datenblätter Steuerplatine

Geprüft am 20.12.2026 gegen die bestellten Bauteile. Die PDFs liegen nur lokal in diesem Ordner (Urheberrecht der Hersteller, per `.gitignore` aus dem Repo ausgeschlossen). Die Links führen zu den Originalen.

## Netzseite (230 V)

| Ref | Bauteil | Wichtige Werte laut Datenblatt | Bedarf im Projekt | Bewertung |
|---|---|---|---|---|
| K1–K4 | Finder 40.31.9.012.0000 ([PDF](https://cdn.findernet.com/app/uploads/S40EN.pdf)) | 12 A / 20 A Spitze, 250 V AC (max. 400 V); AC15 1000 VA; Motor 0,55 kW bei 230 V; Spule–Kontakt **verstärkt, 8 mm Luft- und Kriechstrecke, 6 kV (1,2/50 µs), 4000 V AC**, Verschmutzungsgrad 3; offener Kontakt 1000 V AC; –40…+85 °C; Spule 12 V: 220 Ω, 55 mA, 0,65 W | Motor 260 W, 1,13 A; Umschaltspitze ca. 15 A | ok |
| PS1 | Mean Well IRM-20-12 ([PDF](https://www.meanwell.com/Upload/PDF/IRM-20/IRM-20-SPEC.PDF)) | 12 V / 1,8 A; 85–305 V AC; **Einschaltstrom typ. 40 A bei 230 V (Kaltstart)**; Ableitstrom < 0,25 mA; **Isolation Eingang–Ausgang 4,2 kV AC**, 100 MΩ / 500 V DC; IEC 62368-1, IEC 61558-1/-2-16 (ÜK III); –30…+85 °C mit Derating | Relais 55 mA + LED ca. 0,8 A + ESP ca. 0,1 A | ok |
| F1, F2 | Schurter OGN 0031.8201 ([PDF](https://www.schurter.com/en/datasheet/typ_OGN.pdf)) | 500 V AC, 16 A, 4 W (10 A mit schwarzer Kappe); IP20 mit Kappe, Berührungsschutz PC1; Glühdraht nach IEC 60335-1; > 3 kV zwischen aktiven Teilen; –40…+85 °C | 2,5 A bzw. 1 A | ok |
| F1 | Littelfuse 215 T2,5 A, Keramik ([PDF](https://cdn-reichelt.de/documents/datenblatt/C400/GSLITTELFUSE-215P_E.pdf)) | 250 V AC, Schaltvermögen 1500 A, Schmelzintegral 22,3 A²s | Motoranlauf + Netzteil | ok |
| F2 | Schurter 0001.2504 T1 A ([PDF](https://cdn-reichelt.de/documents/datenblatt/C400/SCHURTER_0001.2504_db_01.pdf)) | 250 V AC, Schmelzintegral typ. 1,1 A²s | Einschaltstrom PS1 40 A typ. | **knapp**, siehe Hinweis 1 |
| RV1 | TDK SIOV S14K275 ([PDF](https://www.tdk-electronics.tdk.com/inf/70/db/var/SIOV_Leaded_StandarD.pdf)) | 275 V AC Dauerspannung | 230 V + 10 % = 253 V | ok |
| C1, C2 | WIMA MKP-X2 100 nF ([PDF](https://cdn-reichelt.de/documents/datenblatt/B300/WIMA_MKP-X2.pdf)) | X2, 305 V AC, RM 15 | Netz, Snubber | ok |
| J1, J3, J4 | Degson DG128-7.5 ([PDF](https://cdn-reichelt.de/documents/datenblatt/C151/DG128-75.pdf)) | IEC 450 V / 18 A; bis 2,5 mm²; 0,4 Nm; Abisolierlänge 6–7 mm; Prüfspannung 2500 V AC; –40…+105 °C | 230 V, < 2 A, 0,75–1,5 mm² | ok |
| CM | Miflex MKSP-5P ([PDF](https://cdn-reichelt.de/documents/datenblatt/B300/MKSP-5P-EN-1.pdf)) | 450 V AC, EN 60252-1, Klimakategorie 25/070/21 (**max. 70 °C**), Prüfspannung Anschluss–Gehäuse 2000 V AC, Lebensdauerklasse B/C/D je nach Typ | Spannung über CM im Betrieb messen | ok, Temperatur messen |
| R1–R6 | Yageo MF0207 470 kΩ ([PDF](https://cdn-reichelt.de/documents/datenblatt/X200/YAGEOLR_MF0_2013.pdf)) | max. Arbeitsspannung **350 V**, Überlast 700 V | je zwei in Reihe über CM, also < 230 V Spitze je Widerstand | ok |
| R7 | Metalloxid 100 Ω, 2 W ([PDF](https://cdn-reichelt.de/documents/datenblatt/B400/SERIE-PO.pdf)) | 2 W | Snubber ca. 7 mA → < 0,01 W | ok |

## Kleinspannungsseite

| Ref | Bauteil | Wichtige Werte | Bedarf | Bewertung |
|---|---|---|---|---|
| U1 | TI ULN2003A ([PDF](https://www.ti.com/lit/ds/symlink/uln2003a.pdf)) | 500 mA je Kanal, Freilaufdioden integriert | 55 mA je Relais | ok |
| U2 | Recom R-78E5.0-0.5 ([PDF](https://www.recom-power.com/pdf/Innoline/R-78Exx-0.5.pdf)) | Eingang 7–28 V, 5 V / 0,5 A | 12 V rein, ESP32 ca. 0,1–0,25 A | ok |
| Q1 | Infineon IRLZ44N ([PDF](https://www.infineon.com/dgdl/irlz44npbf.pdf?fileId=5546d462533600a40153567217c32725)) | R_DS(on) 35 mΩ bei 4 V; U_GS(th) 1–2 V (3,3 V nicht spezifiziert) | LED ca. 0,8 A | ok, Hinweis 2 |
| J5, J6 | Phoenix MKDS 1,5 ([PDF](https://cdn-reichelt.de/documents/datenblatt/C100/MKDS_1-5_2_5-08_DB-DE.pdf)) | Kleinspannung | 12 V | ok |

## Normwerte (IEC 60664-1)

Quelle: Auszug der Tabellen F.1, F.2 und F.4 in TI „Methodology to Determine Creepage, Clearance and High-Voltage PCB Spacing Requirements“ (SLUP419, März 2024). Den Normtext selbst habe ich nicht; die Werte sind die dort abgedruckten.

| Größe | Herleitung | Wert | Platine |
|---|---|---|---|
| Bemessungsstoßspannung | 230 V gegen N (300-V-Klasse), Überspannungskategorie II | 2,5 kV | |
| Luftstrecke verstärkt | eine Stufe höher: 4 kV, Verschmutzungsgrad 2 | **3,0 mm** (bei ÜK III: 6 kV → 5,5 mm) | ≥ 8 mm |
| Kriechstrecke Basis | 250 V, VG 2, Werkstoffgruppe III (FR-4) | ca. 2,5 mm (Tabelle: 1,25 mm bei 63 V, 4,0 mm bei 400 V) | |
| Kriechstrecke verstärkt | doppelte Basis | **ca. 5,0 mm** | ≥ 8 mm + Schlitz |

Die 8 mm der Platine decken auch den strengeren Fall Überspannungskategorie III ab.

## Hinweise

1. **F2 und der Einschaltstrom des Netzteils:** 40 A typisch beim Kaltstart. Mean Well nennt keine Dauer. Bei üblichen 0,3–0,5 ms ergibt das 0,25–0,4 A²s, also ein Viertel bis ein Drittel des Schmelzintegrals der T1 A (1,1 A²s). Das hält, ist aber über viele Einschaltvorgänge nicht üppig. Das Netzteil wird allerdings nur beim Zuschalten der Zuleitung kalt gestartet, also selten. Löst F2 beim Einschalten aus: **T1,6 A** (0001.2506, 4,35 A²s) einsetzen.
2. **Q1 bei 3,3 V Gate:** Der Datenblattwert gilt erst ab 4 V. Bei 3,3 V liegt der Widerstand etwas höher, bei 0,8 A sind das trotzdem unter 0,1 W. Im Test die Temperatur von Q1 fühlen.
3. **Becherkondensatoren:** Klimakategorie 25/070/21, also höchstens 70 °C. Im Aufnahmeraum bei 30 Minuten Volllast messen (Prüfliste G, Punkt 7).
4. **Klemmen DG128:** Anzugsmoment 0,4 Nm, Abisolierlänge 6–7 mm, Aderendhülsen auf feindrähtige Leiter.
