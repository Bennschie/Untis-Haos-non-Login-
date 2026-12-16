# WebUntis ohne Login für Home Assistant

Zeigt den **öffentlichen** WebUntis-Stundenplan einer Klasse in Home Assistant, **ohne Benutzername und Passwort**.
Viele Schulen bieten den Plan als öffentliche Seite an, vergeben aber keine Logins an Eltern. Die bekannte Integration für WebUntis braucht einen Login. Dieses Projekt liest stattdessen dieselben Daten wie die öffentliche Webseite.

![Wochenansicht](vorschau.png)

*Vorschau mit erfundenen Beispieldaten.*

## Was es kann
- **Sensor** mit Schulende, heutigem und nächstem Schultag und einer Liste aller Ausfälle und Änderungen
- **Wochenansicht** als Grafik, mit Ausfällen (rot) und Änderungen (grün), dazu eine **Listen-Karte**
- **Ansage am Morgen** über Alexa in verständlichen Sätzen, mit Doppelstunden und „fällt aus“, „wird vertreten“, „Raumwechsel“, „Änderung“
  - Fallen die ersten Stunden schon abends aus, kommt die Ansage später (75 Minuten vor der ersten Stunde, frühestens 6:45 Uhr).
- **Ansage am Abend** für den nächsten Schultag
- **Meldung bei neuen Ausfällen oder Änderungen**
- **Verteilung:** Jemand zuhause → Alexa. Niemand zuhause → Handy. Telegram optional immer.
- **Telegram-Skript:** schickt den Plan als Text, per Knopfdruck oder Automation

Wie alles zusammenspielt, steht in [ERKLAERUNG.md](ERKLAERUNG.md).

## Voraussetzungen
- Home Assistant mit Zugriff auf `/config` (Dateieditor, Samba oder SSH)
- Die Schule bietet den öffentlichen Stundenplan an. Die Adresse sieht so aus: `https://SERVER.webuntis.com/WebUntis/?school=SCHULE#/basic/timetablePublic`. Merke dir `SERVER`, `SCHULE` und den Namen der Klasse (zum Beispiel `5a`).
- Für die Ansage: [Alexa Media Player](https://github.com/alandtse/alexa_media_player) (über HACS). Für Handy-Meldungen: die Home-Assistant-App. Telegram ist optional.

## Dateien

| Datei | Wofür |
|---|---|
| `untis.py` | liest den Plan, schreibt Sensor-Daten und Wochen-Grafik |
| `configuration_beispiel.yaml` | Sensor für die `configuration.yaml` |
| `karte_woche.yaml`, `karte_liste.yaml` | Dashboard-Karten |
| `automationen/morgenansage.yaml` | sagt am Morgen den Tag an |
| `automationen/abendansage.yaml` | sagt abends den nächsten Tag an und merkt sich den Stand |
| `automationen/aenderung_melden.yaml` | meldet neue Ausfälle und Vertretungen |
| `skripte/telegram_stundenplan.yaml` | schickt den Plan als Text an Telegram (optional) |

Mit GitHub: *Code → Download ZIP* oder `git clone`. Ohne GitHub: Die Dateien von Hand anlegen. Es muss nichts installiert werden außer den Dateien.

## Installation

1. **Schule eintragen.** `untis.py` nach `/config/scripts/` kopieren (Ordner anlegen, falls er fehlt). Oben `SERVER`, `SCHULE` und `KLASSE` ändern.
2. **Skript testen.** `python3 /config/scripts/untis.py` starten. Es muss JSON mit dem Plan erscheinen. Bei einem Fehler stimmt einer der drei Werte nicht.
3. **Sensor anlegen.** Inhalt von `configuration_beispiel.yaml` in die `configuration.yaml` einfügen, den Ordner `/config/www/` anlegen (falls er fehlt) und Home Assistant neu starten.
4. **Sensor prüfen.** Unter *Entwicklerwerkzeuge → Zustände* den Sensor `sensor.untis_klasse` suchen. Unter den Attributen müssen `heute`, `naechster` und `aenderungen` stehen.
5. **Karten einfügen.** Im Dashboard eine Karte *Manuell* anlegen und `karte_woche.yaml` und/oder `karte_liste.yaml` einfügen. Die Wochenansicht passt am besten in eine Ansicht vom Typ *Panel*.
6. **Helfer anlegen** (nur für die Abendansage): *Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen → Texteingabe*. Name `Untis Beginn morgen`, Minimallänge 0, Maximallänge 100. Es entsteht `input_text.untis_beginn_morgen`.
7. **Automationen anlegen.** *Einstellungen → Automationen & Szenen → Automation erstellen → ⋮ → In YAML bearbeiten*, Inhalt der Datei einfügen, speichern. Das gilt für Morgenansage, Abendansage und Meldung bei Änderungen.
8. **Telegram-Skript** (optional): Es ist ein Skript, keine Automation. Es kommt unter *Einstellungen → Automationen & Szenen → Skripte → Skript hinzufügen → ⋮ → In YAML bearbeiten*.

### Platzhalter ersetzen

| Platzhalter | Ersetzen durch |
|---|---|
| `sensor.untis_klasse` | dein Sensor, falls du ihn anders genannt hast |
| `media_player.DEIN_ECHO`, `notify.alexa_media_DEIN_ECHO` | dein Echo-Gerät |
| `notify.mobile_app_DEIN_HANDY` | dein Handy-Dienst |
| `group.anwesenheit` | Gruppe oder Person, die anzeigt, ob jemand zuhause ist |
| `123456789` (Telegram) | deine eigene Chat-ID. Niemals öffentlich teilen. Ohne Telegram den Block löschen. |

## Testen
- **Meldung bei Änderungen:** *Automation → ⋮ → Aktionen ausführen* schickt eine Testmeldung.
- **Morgenansage:** Sie wartet bis zur berechneten Uhrzeit. Für einen sofortigen Test den Schritt `wait_template` kurz auf `{{ true }}` setzen und danach zurückstellen.
- **Abendansage:** Läuft sofort und spricht nur, wenn am Folgetag Unterricht ist.

## Wenn etwas nicht geht

| Beobachtung | Mögliche Ursache |
|---|---|
| Sensor ohne Attribut `aenderungen` | alte `untis.py` im Ordner oder Home Assistant nicht neu gestartet |
| Skript meldet einen Fehler | `SERVER`, `SCHULE` oder `KLASSE` falsch geschrieben |
| Wochenkarte zeigt kein Bild | Ordner `/config/www/untis/` fehlt oder das Skript lief noch nicht |
| Automation läuft, Alexa schweigt | Echo-Name falsch, oder laut Anwesenheitsgruppe ist niemand zuhause (dann geht die Meldung aufs Handy) |
| Abendansage ändert die Morgenzeit nicht | Helfer `input_text.untis_beginn_morgen` fehlt oder heißt anders |

## Was wichtig ist
- **Inoffiziell:** Genutzt wird die Schnittstelle der öffentlichen Webseite. Sie ist nicht dokumentiert, die Schule kann den öffentlichen Plan abschalten und Untis kann die Schnittstelle ändern. Es gibt keine Garantie.
- **Nicht öfter abfragen als nötig:** Voreinstellung ist alle 30 Minuten. Bitte nicht kürzer einstellen.
- **Datenschutz:** Die Grafik unter `/local/untis/plan.svg` ist ohne Anmeldung abrufbar, wenn Home Assistant von außen erreichbar ist. Sie enthält Fächer, Räume und Lehrerkürzel.
- **Kurse:** Unterricht mit mehreren Klassen (Wahlkurse) wird ausgeblendet. Besuchte Kurse trägst du in `untis.py` bei `MEINE_KURSE` ein.
- **Schulveranstaltungen** erkennt das Skript an sehr vielen beteiligten Klassen. Solche Einträge können in der Änderungsliste wie Änderungen aussehen.
- **Fachnamen:** Für die Ansage lassen sich Kürzel in `untis.py` (`NAMEN`) und in den Automationen anpassen.
- **Vertretung:** Als „vertreten“ gilt eine Stunde, wenn Untis eine andere Lehrkraft einträgt. Ein **Raumwechsel** wird als „jetzt in Raum X statt Y“ angesagt. Andere Änderungen heißen „Änderung“.
- **Lautstärke:** Die Automationen setzen vor der Ansage `volume_level: 0.4` und danach 0.3. Beide Werte stehen in jeder Automation und lassen sich anpassen.

## Hinweis
Kein Projekt der Untis GmbH. Die Nutzung erfolgt auf eigene Verantwortung. Lizenz: MIT.
