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

Die Automation startet früh (6:00 Uhr), ruft den Plan frisch ab und rechnet aus, wann sie sprechen soll: **75 Minuten vor der ersten Stunde, die wirklich stattfindet**, aber nicht vor 6:45 Uhr. Fällt die erste Stunde aus, kommt die Ansage später. Kurz vor der Ansage wird der Plan noch einmal abgerufen, damit der aktuelle Stand im Text steht.

| Erste stattfindende Stunde | Ansagezeit |
|---|---|
| 8:00 Uhr | 6:45 Uhr |
| 9:50 Uhr | 8:35 Uhr |
| ganzer Tag fällt aus | 7:30 Uhr |

**Hinweis:** Die Zeit richtet sich nach dem Plan am frühen Morgen. Ändert sich der Plan erst in der Nacht, kann die Ansage später kommen, als jemand aufsteht.

## 4. Die Abendansage

Um 21:00 Uhr sagt eine zweite Automation den Plan für den **nächsten Schultag** an, aber nur, wenn morgen Unterricht ist. Der Text folgt denselben Regeln wie am Morgen („Morgen fällt aus: …“, „Morgen bleibt alles wie geplant.“) und sie nutzt dieselbe Verteilung auf Alexa, Handy und Telegram.

## 5. Der Text der Ansage

Gleiche Fächer direkt hintereinander werden zu einer **Doppelstunde** zusammengefasst:

- Beide Stunden fallen aus: „Es fällt aus: Doppelstunde Gesellschaft um 10 Uhr.“
- Nur die zweite wird vertreten: „Es wird vertreten: die zweite Stunde Gesellschaft um 10 Uhr 45.“
- Ohne Änderung: „Heute bleibt alles wie geplant.“

Uhrzeiten werden gesprochen, wie man sie sagt („13 Uhr 30“). Die Kürzel der Fächer stehen in einer Tabelle am Anfang der Automation.

## 6. Wohin die Meldung geht

1. **Telegram** bekommt sie immer (optional).
2. Ist laut Anwesenheitsgruppe **jemand zuhause**, spricht Alexa. Bei Änderungen im Laufe des Tages geschieht das nur zwischen 7 und 21 Uhr.
3. Ist **niemand zuhause** oder es ist Nacht, geht die Meldung aufs Handy.

## 7. Meldung bei Änderungen

Sobald sich die Liste `aenderungen` am Sensor ändert, vergleicht die Automation die alte mit der neuen Liste und meldet nur die **neuen Einträge**. Nach einem Neustart oder bei einem Abruffehler bleibt sie still, weil dann die alte Liste fehlt.

## Grenzen

- Die Schnittstelle ist inoffiziell und kann sich ändern oder abgeschaltet werden.
- Bitte nicht öfter als alle 30 Minuten abrufen.
- Die Wochen-Grafik ist ohne Anmeldung abrufbar, wenn Home Assistant von außen erreichbar ist.
- Schulveranstaltungen können in der Änderungsliste wie Änderungen aussehen.
