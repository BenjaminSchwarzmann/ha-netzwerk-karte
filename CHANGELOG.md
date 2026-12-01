# Änderungen

## 0.4.4
- **Änderungserkennung:** neue Geräte, MAC-Wechsel und IP-Wechsel bei festen Leases pulsieren rot, bis das Detailfenster geöffnet wurde. Das Suchfeld zeigt den Namen, die Ansicht dreht zum Knoten, mit ◀ ▶ und *Alle bestätigen*. Erststart ohne Hinweise.
- **Verschwundene Geräte** dezent grau und gestrichelt mit *zuletzt gesehen*, ein- und ausblendbar, mit *Vergessen*.
- **Internet-Knoten** in 2D und 3D frei platzierbar.
- Die Anzeige "0 Geräte" entfällt.
- **Offene Ports** im Detailfenster und in der Suche, geliefert von `tools/portscan.py` (nmap im Hintergrund).

## 0.4.3
- Nur Dokumentation und Repository: Bilder in der README, überarbeiteter Workflow für die HACS-Prüfung. Die Karte selbst ist unverändert gegenüber 0.4.2.

## 0.4.2
- Die Lupe im Suchfeld hatte die Größe der Netzwerk-Grafik und überdeckte die Anzeige. Sie ist jetzt klein im Suchfeld.
- Nach dem Sprung zu einem Suchtreffer öffnet sich das Infofenster nicht mehr von selbst. Es erscheint erst beim Antippen oder Anklicken des Knotens (gilt für Handy und Maus).

## 0.4.1
- **Suche** in der Kopfzeile über alle Eigenschaften der Knoten (Name, IP, MAC, Router, Tracker-Attribute, DHCP-Lease-Felder wie Hersteller). Treffer pulsieren gelb, der Rest wird gedimmt.
- **Sprung zum Treffer:** In 3D dreht die Ansicht den Knoten nach vorn und zentriert ihn, in 2D schwenkt und zoomt sie dorthin. Das Infofenster markiert die Zeile mit dem Treffer. Weiter und zurück per Eingabetaste, Pfeilen oder Trefferliste.
- **Touch:** In 3D dreht und neigt ein Finger die Grafik, zwei Finger zoomen und verschieben. In 2D verschiebt ein Finger, zwei Finger zoomen. Bedienhinweise erscheinen auf Handys nicht.
- Auf schmalen Bildschirmen liegt das Suchfeld in voller Breite, der 3D-Bereich ist höher.

## 0.4.0
- 3D-Ansicht: Knoten per linker Maustaste verschieben, bei Routern die ganze Gruppe. Eigene Speicherung der 3D-Positionen.

## 0.3.4
- 3D-Ansicht mit Umschalter 2D/3D: Drehen und Neigen mit der rechten Maustaste, Zoom per Mausrad, Beschriftungen nach Nähe.

## 0.3.3
- DHCP-Leases und einzelne Geräte ausblenden, neues Layout ohne Überlappungen, radiale Beschriftungen, Knoten verschieben.

## 0.3.2 und früher
- Eigene Gerätenamen, Infofenster, Links an Routern, Zoom, Abgleich mit OPNsense-DHCP-Leases.
