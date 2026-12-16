# So funktioniert es

Ein kleines Python-Skript liest alle 30 Minuten den öffentlichen Stundenplan der Schule und legt das Ergebnis als Sensor in Home Assistant ab. Karten und Automationen arbeiten nur mit diesem Sensor. Es gibt keinen Login, weil das Skript dieselbe Schnittstelle abruft wie die öffentliche Webseite der Schule.

## 1. Daten holen

Das Skript fragt die WebUntis-Schnittstelle der Schule ab. Es schickt nur den Schulnamen im Kopfzeilenfeld `anonymous-school` mit, genau wie die öffentliche Seite. Es sucht die Klasse in der Klassenliste und holt die Stunden von dieser Woche bis in sieben Tage.

Jede Stunde bekommt einen Status:

- **Ausfall:** die Stunde ist abgesagt.
- **Geändert:** die Stunde findet statt, aber anders als geplant (andere Lehrkraft, anderer Raum).
- **Vertreten:** eine Änderung, bei der Untis eine Lehrkraft als entfallen markiert (`lehrer_weg`).
- **Kurs oder Veranstaltung:** Unterricht mit mehreren Klassen wird ausgeblendet. Ab 20 beteiligten Klassen gilt ein Eintrag als Schulveranstaltung.

## 2. Sensor und Grafik

Das Skript gibt einen Datensatz aus, den Home Assistant als Sensor `sensor.untis_klasse` übernimmt. Der Zustand ist das Schulende von heute. Drei Attribute tragen die Daten:

| Attribut | Inhalt |
|---|---|
| `heute` | alle Stunden von heute, mit Beginn, Ende, Raum, Lehrkraft, Ausfall, Änderung |
| `naechster` | dasselbe für den nächsten Schultag (am Freitag der Montag) |
| `aenderungen` | Liste aller Ausfälle und Änderungen der nächsten sieben Tage |

Außerdem zeichnet das Skript die Wochenansicht als SVG-Datei nach `/config/www/untis/plan.svg`. Home Assistant liefert sie unter `/local/untis/plan.svg` aus, die Wochen-Karte zeigt sie an.

## 3. Die Morgenansage

Die Automation startet früh (6:00 Uhr) und rechnet aus, wann sie sprechen soll: **75 Minuten vor der ersten Stunde, die wirklich stattfindet**, aber nicht vor 6:45 Uhr. Fällt die erste Stunde aus, kommt die Ansage später.

Ändert sich der Plan erst in der Nacht, steht ein Kind trotzdem früh auf, weil es abends noch den alten Stand kannte. Deshalb zählt der **frühere** von zwei Zeitpunkten: der aus dem aktuellen Plan und der aus dem Stand vom Abend.

| Situation | Ansagezeit |
|---|---|
| Abends schon bekannt: Unterricht beginnt erst um 9:50 Uhr | 8:35 Uhr |
| Erst in der Nacht geändert (abends galt 8:00 Uhr) | 6:45 Uhr |
| Heute früher Unterricht als abends gedacht | 6:45 Uhr |
| Kein Merker vom Abend vorhanden | 6:45 Uhr |

Kurz vor der Ansage ruft die Automation den Plan noch einmal frisch ab.

## 4. Die Abendansage

Um 21:00 Uhr speichert die Automation im Helfer `input_text.untis_beginn_morgen` das Datum und den Beginn der ersten Stunde von morgen, zum Beispiel `2026-12-16|09:50`. Daran erkennt die Morgenansage, was am Abend schon bekannt war. Danach sagt sie den Plan für morgen an, aber nur, wenn morgen Unterricht ist.

## 5. Der Text der Ansage

Gleiche Fächer direkt hintereinander werden zu einer **Doppelstunde** zusammengefasst:

- Beide Stunden fallen aus: „Es fällt aus: Doppelstunde Gesellschaft um 10 Uhr.“
- Nur die zweite wird vertreten: „Es wird vertreten: die zweite Stunde Gesellschaft um 10 Uhr 45.“
- Raumwechsel: „Es gibt einen Raumwechsel: Doppelstunde Theater um 8 Uhr jetzt in Raum 4 0 13 statt Aula.“
- Ohne Änderung: „Heute bleibt alles wie geplant.“

Für den Raumwechsel merkt sich das Skript den ursprünglichen Raum (`raum_alt`). Raumnummern mit Punkten („4.0.13“) werden mit Leerzeichen gesprochen („4 0 13“). Uhrzeiten werden gesprochen, wie man sie sagt („13 Uhr 30“). Die Kürzel der Fächer stehen in einer Tabelle am Anfang der Automation.

## 6. Wohin die Meldung geht

1. **Telegram** bekommt sie immer (optional).
2. Ist laut Anwesenheitsgruppe **jemand zuhause**, spricht Alexa. Bei Änderungen im Laufe des Tages geschieht das nur zwischen 7 und 21 Uhr.
3. Ist **niemand zuhause** oder es ist Nacht, geht die Meldung aufs Handy.

**Lautstärke:** Vor jeder Alexa-Ansage setzen die Automationen die Lautstärke auf 0,4 und danach wieder auf 0,3. Die Werte stehen als `volume_level` in den Automationen.

## 7. Meldung bei Änderungen

Sobald sich die Liste `aenderungen` am Sensor ändert, vergleicht die Automation die alte mit der neuen Liste und meldet nur die **neuen Einträge**. Nach einem Neustart oder bei einem Abruffehler bleibt sie still, weil dann die alte Liste fehlt. Aufeinanderfolgende Stunden mit gleicher Änderung stehen als eine Zeile in der Liste („Doppelstunde Theater jetzt in Raum 4.0.13 statt Aula“), deshalb kommt pro Doppelstunde nur eine Meldung.

## Grenzen

- Die Schnittstelle ist inoffiziell und kann sich ändern oder abgeschaltet werden.
- Bitte nicht öfter als alle 30 Minuten abrufen.
- Die Wochen-Grafik ist ohne Anmeldung abrufbar, wenn Home Assistant von außen erreichbar ist.
- Schulveranstaltungen können in der Änderungsliste wie Änderungen aussehen.
