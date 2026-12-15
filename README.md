# WebUntis ohne Login für Home Assistant

Zeigt den **öffentlichen** WebUntis-Stundenplan einer Klasse in Home Assistant, **ohne Benutzername und Passwort**.
Viele Schulen bieten den Plan als öffentliche Seite an, vergeben aber keine Logins an Eltern. Die bekannte Integration für WebUntis braucht einen Login. Dieses Projekt liest stattdessen dieselben Daten wie die öffentliche Webseite.

![Wochenansicht](vorschau.png)

*Vorschau mit erfundenen Beispieldaten.*

## Was es kann
- **Sensor** mit Schulende, heutigem und nächstem Schultag und einer Liste aller Ausfälle und Änderungen
- **Wochenansicht** als Grafik, mit Ausfällen (rot) und Änderungen (grün)
- **Listen-Karte** für heute und den nächsten Schultag
- **Ansage am Morgen** über Alexa, in verständlichen Sätzen:
  - „Es fällt aus: Doppelstunde Gesellschaft um 10 Uhr und Mathe um 12 Uhr.“
  - „Es wird vertreten: die zweite Stunde Gesellschaft um 10 Uhr 45.“
  - „Heute bleibt alles wie geplant.“
  - Fallen die ersten Stunden aus, kommt die Ansage entsprechend später (75 Minuten vor der ersten Stunde, frühestens 6:45 Uhr).
  - Ist niemand zuhause, geht die Meldung aufs Handy statt an Alexa.
- **Meldung aufs Handy** oder per Alexa, sobald sich neu etwas ändert oder ausfällt

## Voraussetzungen
- Home Assistant mit Zugriff auf `/config` (Dateieditor oder Samba)
- Die Schule bietet den öffentlichen Stundenplan an, die Adresse sieht so aus: `https://SERVER.webuntis.com/WebUntis/?school=SCHULE#/basic/timetablePublic`
- Für die Ansage: [Alexa Media Player](https://github.com/alandtse/alexa_media_player). Für die Handy-Meldung: die Home-Assistant-App.

## Installation
1. **Schule eintragen:** `untis.py` nach `/config/scripts/` kopieren und oben `SERVER`, `SCHULE` und `KLASSE` anpassen. Beide Werte stehen in der Adresse der öffentlichen Seite.
2. **Sensor anlegen:** Den Inhalt von `configuration_beispiel.yaml` in die `configuration.yaml` übernehmen.
3. **Ordner für die Grafik:** `/config/www/` anlegen, falls er fehlt. Danach Home Assistant neu starten.
4. **Karten einfügen:** `karte_woche.yaml` (am besten in einer Panel-Ansicht mit einer Karte) und/oder `karte_liste.yaml`.
5. **Automationen (optional):** Die Dateien aus `automationen/` in Home Assistant anlegen (Automation → ⋮ → In YAML bearbeiten) und die Platzhalter ersetzen:

| Platzhalter | Bedeutung |
|---|---|
| `DEIN_ECHO` | dein Echo-Gerät, z. B. `media_player.dein_echo` und `notify.alexa_media_dein_echo` |
| `DEIN_HANDY` | dein Dienst, z. B. `notify.mobile_app_dein_handy` |
| `group.anwesenheit` | Gruppe oder Person, die anzeigt, ob jemand zuhause ist |

Der Sensor heißt `sensor.untis_klasse`.

## Testen
- Skript direkt starten: `python3 /config/scripts/untis.py` gibt JSON mit dem Plan aus. Kommt ein Fehler, stimmen meist `SERVER`, `SCHULE` oder `KLASSE` nicht.
- Die Handy-Automation schickt bei „Aktionen ausführen“ eine Testmeldung.
- Die Morgenansage wartet bis zur berechneten Zeit. Für einen sofortigen Test den `wait_template`-Schritt kurz auf `{{ true }}` setzen.

## Was wichtig ist
- **Inoffiziell:** Genutzt wird die Schnittstelle der öffentlichen Webseite. Sie ist nicht dokumentiert, die Schule kann den öffentlichen Plan abschalten und Untis kann die Schnittstelle ändern. Es gibt keine Garantie.
- **Nicht öfter abfragen als nötig:** Voreinstellung ist alle 30 Minuten. Bitte nicht kürzer einstellen.
- **Datenschutz:** Die Grafik unter `/local/untis/plan.svg` ist ohne Anmeldung abrufbar, wenn Home Assistant von außen erreichbar ist. Sie enthält Fächer, Räume und Lehrerkürzel.
- **Kurse:** Unterricht mit mehreren Klassen (Wahlkurse) wird ausgeblendet. Besuchte Kurse trägst du in `untis.py` bei `MEINE_KURSE` ein.
- **Schulveranstaltungen** erkennt das Skript an sehr vielen beteiligten Klassen. Solche Einträge können in der Änderungsliste wie Änderungen aussehen.
- **Fachnamen:** Für die Ansage lassen sich Kürzel in `untis.py` (`NAMEN`) und in der Morgenansage anpassen.
- **Vertretung:** Als „vertreten“ gilt eine Stunde, wenn Untis eine andere Lehrkraft einträgt. Andere Änderungen (z. B. Raum) heißen „Änderung“.

## Hinweis
Kein Projekt der Untis GmbH. Die Nutzung erfolgt auf eigene Verantwortung. Lizenz: MIT.
