# Modellvergleich (2026-12-09)

Embeddings: `bge-m3` · top-k: 5 · Kontext: 8192 Tokens

| Modell | Retrieval-Treffer | Stichwort-Abdeckung | Korrekte Ablehnung | Antwortzeit (Median) | Tokens/s (Median) |
|---|---|---|---|---|---|
| qwen3:8b | 8/8 | 100% | 2/2 | 5.7 s | 56 |
| gemma3:12b | 8/8 | 100% | 2/2 | 5.1 s | 7 |
| llama3.2:3b | 8/8 | 56% | 2/2 | 0.3 s | 127 |

## Einzelantworten

| Modell | Frage | Bewertung | Antwort (gekürzt) |
|---|---|---|---|
| qwen3:8b | Wie viele Urlaubstage haben Vollzeitbeschäftigte pro Jahr? | 1/1 | Vollzeitbeschäftigte erhalten 30 Arbeitstage Urlaub pro Kalenderjahr [1][2]. |
| qwen3:8b | Bis wann muss Resturlaub genommen werden? | 1/1 | Der Resturlaub aus dem Vorjahr muss bis zum 31. März des Folgejahres genommen werden, sonst verfällt er [1]. |
| qwen3:8b | An wie vielen Tagen pro Woche darf ich im Homeoffice arbeiten? | 1/1 | Nach Abschluss der Probezeit dürfen Sie an bis zu drei Tagen pro Woche im Homeoffice arbeiten [2]. |
| qwen3:8b | Wie lang muss ein Passwort mindestens sein? | 1/1 | Ein Passwort muss mindestens 14 Zeichen lang sein [1]. |
| qwen3:8b | Was muss ich tun, wenn mein Dienstlaptop gestohlen wurde? | 2/2 | Bei Diebstahl Ihres Dienstlaptops müssen Sie sofort den IT-Service unter der Durchwahl 1234 informieren, damit das Gerät aus der Ferne gesperrt werden kann. Zudem ist eine Anzeige bei der Polizei zu e |
| qwen3:8b | Wie hoch ist die Verpflegungspauschale bei einer Dienstreise über 8 Stunden? | 1/1 | Die Verpflegungspauschale bei einer Dienstreise über 8 Stunden beträgt 14 Euro [1]. |
| qwen3:8b | Welche Wagenklasse darf ich bei Bahnreisen buchen? | 2/2 | Bei Bahnreisen darf die 2. Klasse gebucht werden. Bei einer einfachen Fahrzeit von mehr als 4 Stunden ist auch die 1. Klasse zulässig [1]. |
| qwen3:8b | Wie viel Kilometergeld gibt es für Fahrten mit dem Privat-Pkw? | 1/1 | Für Fahrten mit dem Privat-Pkw wird 0,30 Euro pro gefahrenem Kilometer erstattet, sofern kein Dienstwagen oder keine zumutbare Bahnverbindung verfügbar war [1]. |
| qwen3:8b | Gibt es einen Firmenwagen für Teamleiter? | abgelehnt | Dazu finde ich in den Dokumenten keine Angabe. |
| qwen3:8b | Wie hoch ist das Weihnachtsgeld? | abgelehnt | Dazu finde ich in den Dokumenten keine Angabe. |
| gemma3:12b | Wie viele Urlaubstage haben Vollzeitbeschäftigte pro Jahr? | 1/1 | Vollzeitbeschäftigte erhalten 30 Arbeitstage Urlaub pro Kalenderjahr [1]. |
| gemma3:12b | Bis wann muss Resturlaub genommen werden? | 1/1 | Resturlaub aus dem Vorjahr muss bis zum 31. März des Folgejahres genommen werden, sonst verfällt er. [1] |
| gemma3:12b | An wie vielen Tagen pro Woche darf ich im Homeoffice arbeiten? | 1/1 | Du darfst an bis zu drei Tagen pro Woche im Homeoffice arbeiten [1][2]. |
| gemma3:12b | Wie lang muss ein Passwort mindestens sein? | 1/1 | Passwörter müssen mindestens 14 Zeichen lang sein [1]. |
| gemma3:12b | Was muss ich tun, wenn mein Dienstlaptop gestohlen wurde? | 2/2 | Bei Diebstahl eines Dienstgeräts ist sofort der IT-Service unter der Durchwahl 1234 zu informieren, damit das Gerät aus der Ferne gesperrt werden kann. Zusätzlich ist Anzeige bei der Polizei zu erstat |
| gemma3:12b | Wie hoch ist die Verpflegungspauschale bei einer Dienstreise über 8 Stunden? | 1/1 | Die Verpflegungspauschale bei Abwesenheit von mehr als 8 Stunden beträgt 14 Euro [1]. |
| gemma3:12b | Welche Wagenklasse darf ich bei Bahnreisen buchen? | 2/2 | Die 2. Klasse wird bevorzugt genutzt. Bei einer einfachen Fahrzeit von mehr als 4 Stunden darf die 1. Klasse gebucht werden [1]. |
| gemma3:12b | Wie viel Kilometergeld gibt es für Fahrten mit dem Privat-Pkw? | 1/1 | Für Fahrten mit dem Privat-Pkw werden 0,30 Euro pro gefahrenem Kilometer erstattet, sofern kein Dienstwagen oder keine zumutbare Bahnverbindung verfügbar war [1]. |
| gemma3:12b | Gibt es einen Firmenwagen für Teamleiter? | abgelehnt | Dazu finde ich in den Dokumenten keine Angabe. |
| gemma3:12b | Wie hoch ist das Weihnachtsgeld? | abgelehnt | Dazu finde ich in den Dokumenten keine Angabe. |
| llama3.2:3b | Wie viele Urlaubstage haben Vollzeitbeschäftigte pro Jahr? | 1/1 | Vollzeitbeschäftigte erhalten 30 Arbeitstage Urlaub pro Kalenderjahr. |
| llama3.2:3b | Bis wann muss Resturlaub genommen werden? | 0/1 | Dazu finde ich in den Dokumenten keine Angabe. |
| llama3.2:3b | An wie vielen Tagen pro Woche darf ich im Homeoffice arbeiten? | 0/1 | Mindestens ein gemeinsamer Präsenztag pro Woche wird empfohlen. |
| llama3.2:3b | Wie lang muss ein Passwort mindestens sein? | 1/1 | Ein Passwort muss mindestens 14 Zeichen lang sein. |
| llama3.2:3b | Was muss ich tun, wenn mein Dienstlaptop gestohlen wurde? | 1/2 | Bei Verlust oder Diebstahl eines Dienstgeräts ist sofort der IT-Service unter der Durchwahl 1234 zu informieren, damit das Gerät aus der Ferne gesperrt werden kann. |
| llama3.2:3b | Wie hoch ist die Verpflegungspauschale bei einer Dienstreise über 8 Stunden? | 0/1 | Dazu finde ich in den Dokumenten keine Angabe. |
| llama3.2:3b | Welche Wagenklasse darf ich bei Bahnreisen buchen? | 2/2 | Vorrangig ist die 2. Klasse zu nutzen. Bei einer einfachen Fahrzeit von mehr als 4 Stunden darf die 1. Klasse gebucht werden. |
| llama3.2:3b | Wie viel Kilometergeld gibt es für Fahrten mit dem Privat-Pkw? | 1/1 | 0,30 Euro pro gefahrenem Kilometer. |
| llama3.2:3b | Gibt es einen Firmenwagen für Teamleiter? | abgelehnt | Dazu finde ich in den Dokumenten keine Angabe. |
| llama3.2:3b | Wie hoch ist das Weihnachtsgeld? | abgelehnt | Dazu finde ich in den Dokumenten keine Angabe. |
