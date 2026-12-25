<img src="https://raw.githubusercontent.com/gwmpvv5948-dot/yaber-ha/main/custom_components/yaber/brand/icon.png" width="96" height="96" alt="Yaber Local Projektor">

# Yaber Local 0.2.0

Integration für den Yaber mit Android-Modellkennung NL5H00X und englischem Abschaltdialog. Andere Modelle und Firmwarestände sind nicht bestätigt.

## Einrichtung

1. Den Ordner `custom_components/yaber` nach `/config/custom_components/yaber` kopieren. Für die erstmalige Erkennung Home Assistant Core nach Freigabe neu starten.
2. Unter Einstellungen → Geräte & Dienste → Integration hinzufügen nach Yaber Local suchen. Die private IPv4-Adresse des Projektors eintragen. ADB muss im vertrauenswürdigen LAN auf TCP 5555 erreichbar sein. Keine Portweiterleitung einrichten. Die Integration unterstützt keine ADB-Schlüsselabfrage.
3. Optional ein Startskript und ein Abschaltskript auswählen. Beide dürfen alle üblichen Aktionen der jeweiligen Szene auslösen, auch Rollos und Leinwand. Für reine Projektorsteuerung nur dafür vorgesehene Skripte wählen. Keine Skripte auswählen, die wiederum die zugehörigen Tasten auslösen.

## Bedienung

Der Medienplayer unterstützt Quellenwahl, Lautstärke, Stummschaltung und Ausschalten. Die Lautstärke betrifft den Projektor und ist unabhängig vom AVR. Ein optionales Startskript aktiviert die Einschaltfunktion. Skripte lassen sich über „Neu konfigurieren“ ändern. Fehlt die Verbindung, ist der Gerätezustand unbekannt. Die Einrichtung erfolgt manuell per IPv4.

Das Auswahlfeld bietet HDMI 1, HDMI 2 und AV. Nur HDMI 1 prüft eine frische Videomeldung. Bei den übrigen Eingängen prüft die Integration die aktive TV-Sitzung. Ohne Signal bleibt unter Umständen das Eingangsmenü offen. Der Sensor für die aktive App liefert den Android-Paketnamen.

Für die Fernbedienung zeigt das Attribut `commands` die verfügbaren Befehle. Als Beispiel öffnet diese Aktion das Quellenmenü und navigiert eine Zeile nach unten. Die Entitäts-ID ist an die eigene Installation anzupassen.

```yaml
action: remote.send_command
target:
  entity_id: remote.yaber_fernbedienung
data:
  command: [inputs, down]
  delay_secs: 1
```

Die Befehlsliste in [commands.py](custom_components/yaber/commands.py) ist fest vorgegeben. Medienbefehle wirken nur in kompatiblen Apps. Die Cast-Taste öffnet die Empfangs-App. Eine Übertragung muss am Sender gestartet werden.

Die Tasten für Bildgröße, Projektionsrichtung, Motorfokus und manuelle Bildkorrektur öffnen Herstellerdialoge. Direkte Zahlenwerte für Zoom, Helligkeit und Bildmodus stehen nicht zur Verfügung. Automatische Korrekturen können die Kalibrierung verändern. Nur mit korrekt positionierter Projektionsfläche verwenden. Herstelleraktivitäten können je nach Firmware abweichen. Die WLAN-Einstellungen können die Verbindung unterbrechen.

## Verhalten

- Einrichtung auch bei ausgeschaltetem Gerät möglich. Alle 30 Sekunden prüft die Integration ADB und Modell. Fehlende Verbindung beweist keinen abgeschlossenen Ausschaltvorgang.
- Quelle, letzter HDMI-1-Videostatus und Abschaltdialog werden über ADB gelesen. Andere Eingänge können unbekannt bleiben. Die HDMI-1-Taste öffnet die Quellenauswahl und erwartet eine neue Videomeldung. Bei fehlendem Signal kann der Eingang bereits gewählt sein.
- Das Einschalten benötigt ein externes Skript für Strom und IR. Die Skripttasten starten den Ablauf ohne auf dessen Abschluss zu warten.
- Ohne Abschaltskript gibt es eine direkte ADB-Taste. Sie prüft den Dialog und tippt auf OK. Sie schaltet keine Steckdose und bestätigt keinen Lüfterstillstand. Bei vorhandenem Abschaltskript steht nur die geordnete Abschaltung per Skript zur Verfügung. Abkühlzeit und Leistungskontrolle bleiben Aufgabe des Skripts.

## Entwicklung

Im Home-Assistant-Python-Umfeld mit installiertem adb-shell 0.4.4 im Projektverzeichnis `python3 -m unittest discover -s tests -v` ausführen. Die Tests simulieren ADB.

Die GitHub-Metadaten sind für dieses Repository gesetzt. Die [HACS-Prüfung](https://github.com/gwmpvv5948-dot/yaber-ha/actions/workflows/validate.yml) läuft bei jedem Push auf `main`.

## Beispiel für die Streaming-Steuerung

[Die beiden HA-Skripte](examples/scripts.json) zeigen die HDMI-Auswahl mit Signalprüfung und das Abschalten mit Abkühlzeit und Leistungskontrolle. Die Beispiele enthalten anlagenspezifische Abhängigkeiten. Vor dem Einsatz die Gerätekennungen, SofaBaton-Befehle, Hilfsentitäten, das MQTT-Topic und die Leistungsgrenze an die eigene Anlage anpassen. Das separat aufgerufene Skript für Leinwand und Rollos ist installationsabhängig und hier nicht enthalten.

## Lizenz

[MIT](LICENSE)
