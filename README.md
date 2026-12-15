# WebUntis ohne Login in Home Assistant

Zeigt den **öffentlich freigegebenen** WebUntis-Stundenplan in Home Assistant, ohne Benutzername und Passwort.
Funktioniert nur, wenn die Schule den Plan selbst öffentlich anbietet (`.../#/basic/timetablePublic`).

![Wochenansicht](vorschau.png)

*Beispieldaten*

## Funktionen
- Sensor mit Schulschluss, heutigem und nächstem Schultag
- Wochenansicht als Grafik und kompakte Listen-Karte
- Ansage am Morgen (Alexa) und Meldung aufs Handy bei neuen Ausfällen oder Änderungen

## Installation
1. `untis.py` nach `/config/scripts/` kopieren und oben `SERVER`, `SCHULE`, `KLASSE` eintragen.
2. Inhalt von `configuration_beispiel.yaml` in die `configuration.yaml` übernehmen.
3. Den Ordner `/config/www/` anlegen, falls er fehlt, und Home Assistant neu starten.
4. Karte aus `karte_woche.yaml` (am besten in einer Panel-Ansicht) oder `karte_liste.yaml` einfügen.
5. Optional die Automationen aus `automationen/` anlegen und `DEIN_ECHO` bzw. `DEIN_HANDY` ersetzen.

Der Sensor heißt `sensor.untis_klasse`.

## Grenzen
- Funktioniert nur bei Schulen, die den öffentlichen Stundenplan freigeschaltet haben. Schulen können das jederzeit abschalten.
- `MEINE_KURSE` in `untis.py` ist für Klassen mit Wahlkursen gedacht. Leer lassen, wenn nur der Klassenunterricht gezeigt werden soll.
- Die Ansage erkennt Doppelstunden und unterscheidet „fällt aus“, „wird vertreten“ und „Änderung“. Bei Schulveranstaltungen kann es Einträge geben, die wie Änderungen aussehen.
- Statt `group.anwesenheit` in der Morgenansage kannst du jede Anwesenheitsgruppe oder Person nutzen.

## Hinweise
- Genutzt wird die Schnittstelle der öffentlichen Webseite. Sie ist nicht offiziell dokumentiert und kann sich ändern.
- Bitte nicht öfter als nötig abfragen (Voreinstellung: alle 30 Minuten).
- Die Grafik unter `/local/` ist ohne Anmeldung abrufbar, wenn Home Assistant von außen erreichbar ist.
- Fachkürzel für Ansagen lassen sich in `untis.py` (`NAMEN`) und in der Automation anpassen.
- Kein Projekt der Untis GmbH.
