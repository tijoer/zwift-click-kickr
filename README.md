# zwift-click-kickr

Die Zielleistung eines Wahoo KICKR CORE 2 mit dem Zwift Click v2 verstellen, direkt vom Linux-PC aus und ohne Zwift.
Die Fahrt zeichnet währenddessen eine Garmin-Uhr auf.

```
 ● Kickr: verbunden   ● Click rechts: verbunden   ○ Click links: sucht

 IST (Watt)              ZIEL (Watt)
   ██    ██████    ██      ██    ██████  ██████
 ████        ██  ████    ████        ██  ██  ██
   ██    ██████    ██      ██    ██████  ██  ██
   ██    ██        ██      ██    ██      ██  ██
 ██████  ██████  ██████  ██████  ██████  ██████
                     ⢀⣤⠖⠛⠲⣤⡀                        ⢀⣤⠖⠛⠲⣤⡀
                   ⣠⠖⠋     ⠙⠲⣄                    ⣠⠖⠋     ⠙⠲⣄
   5 W mehr ─────⢠⠞⠁─── ▲    ⠈⠳⡄                ⢠⠞⠁    Y ───⠈⠳⡄───── 5 W mehr
                ⡴⠃             ⠘⢦              ⡴⠃             ⠘⢦
       frei ──⢀⡞⠁── ◀       ▶ ──⠈⢳⡀── frei ──⢀⡞⠁── Z       A ──⠈⢳⡀── frei
              ⢸                   ⡇          ⢸                   ⡇
       frei ──⠈⢧⡀────── ▼       ⢀⡼⠁          ⠈⢧⡀       B ──────⢀⡼⠁── 5 W weniger
                ⠳⡄             ⢠⠞              ⠳⡄             ⢠⠞
5 W weniger ─────⠘⢦⡀─── −    ⢀⡴⠃                ⠘⢦⡀    + ───⢀⡴⠃───── 5 W mehr
                   ⠙⠦⣄     ⣠⠴⠋                    ⠙⠦⣄     ⣠⠴⠋
                     ⠈⠛⠦⣤⠴⠛⠁                        ⠈⠛⠦⣤⠴⠛⠁
```

Darunter zeigt ein Diagramm Ist- und Zielleistung über die gesamte Fahrt.

## Voraussetzungen

- Linux mit Bluetooth (BlueZ)
- [uv](https://docs.astral.sh/uv/), das Python und die Bibliothek `bleak` beim ersten Start selbst besorgt
- Wahoo KICKR CORE 2 und Zwift Click v2; die rechte Hälfte genügt
- Zum Aufzeichnen eine Garmin-Uhr, hier eine Forerunner 970, die mit dem Kickr gekoppelt ist

## Losfahren

### 1. Fahrt auf der Uhr vorbereiten

1. Zwift und die Wahoo-App schließen, damit sie den Trainer nicht belegen.
2. Kurz antreten, damit der Kickr aufwacht.
3. Auf der Uhr die Aktivität **Rad Indoor** öffnen und warten, bis der Trainer verbunden ist.
4. Das Menü der Aktivität öffnen und unter **Smart-Trainer-Optionen → Leistung einstellen** einmal
   eine Leistung festlegen, zum Beispiel 120 W.
5. Die Aufzeichnung starten.

Der Wert auf der Uhr ist nur der Anfangswert. **Danach die Leistung nicht mehr an der Uhr ändern** und dort auch
kein Workout starten, sonst überschreiben sich Uhr und Skript gegenseitig.

### 2. Skript starten

Am Click eine Taste drücken, damit er aufwacht, und dann:

```sh
./click_kickr.py
```

Warten, bis oben **Kickr** und **Click rechts** grün sind. Das dauert meist 20 bis 40 Sekunden. Ab dann gilt die
Zielleistung des Skripts, standardmäßig 120 W.

### 3. Mit dem Click steuern

| Hälfte | 5 W mehr | 5 W weniger |
|---|---|---|
| Rechts | **+** oder **Y** | **B** |
| Links | **▲** | **−** |

Jeder Druck zählt einmal, auch wenn die Taste gehalten wird. Der Kickr regelt den Widerstand so, dass die
Zielleistung unabhängig von der Trittfrequenz gehalten wird (ERG-Modus).

### 4. Beenden

Die Aufzeichnung auf der Uhr beenden und speichern, dann das Skript mit **Strg+C** schließen. Es gibt den Trainer
frei und zeigt Dauer und Durchschnittsleistung an.

## Hinweis zur linken Hälfte

Findet das Skript die linke Hälfte nicht, erklärt ein Hinweis oben im Fenster, warum die rechte ohne sie einschläft.
Er lässt sich mit **Enter** oder **A** am Click ausblenden und erscheint erst beim nächsten Programmstart wieder.
Laut [MaximumTrainer](https://github.com/MaximumTrainer/MaximumTrainer_Redux/pull/307) bleibt die rechte Hälfte wach,
wenn beide verbunden sind. Hier ist das mangels funktionierender linker Hälfte nicht getestet.

Verbindungen und Abbrüche stehen in `~/.local/state/click-kickr.log`.

## Optionen

| Option | Bedeutung | Standard |
|---|---|---|
| `--start` | Zielleistung beim Start in W | 120 |
| `--step` | Watt pro Tastendruck | 5 |
| `--min` | Untergrenze in W | 50 |
| `--max` | Obergrenze in W | 400 |
| `--debug` | Rohdaten des Click statt der großen Anzeige | aus |

Beispiel: `./click_kickr.py --start 150 --max 300`

## Wenn etwas hakt

| Problem | Lösung |
|---|---|
| Click wird nicht gefunden | Ein paarmal eine Taste drücken. Hilft das nicht, kurz die Batterie herausnehmen. |
| Click trennt sich nach etwa 1 Minute | Fehlt die linke Hälfte, schläft die rechte 67 Sekunden nach dem letzten Tastendruck ein. Eine Taste drücken, auf „verbunden“ warten, erneut drücken. |
| Kickr wird nicht gefunden | Antreten. Prüfen, ob Zwift, die Wahoo-App oder ein zweites Skript ihn belegt. |
| Verbinden dauert lange | Bluetooth-Kopfhörer probeweise ausschalten, sie teilen sich den Adapter. |
| Leistung springt | Prüfen, ob die Uhr ein Workout oder eine eigene Zielleistung sendet. |
| Click ist nicht zu sehen | Fenster vergrößern. Die Darstellung braucht mindestens 80 × 23 Zeichen. |

## Stand

- Mit echten Geräten erprobt: Kickr und die rechte Hälfte mit **+** und **B**.
- Nur simuliert getestet: **linke Hälfte** und die Belegung von **Y**. BikeControl berichtet, dass die linke Hälfte
  nach etwa einer Minute abbricht, wenn sie nicht regelmäßig über Zwift freigeschaltet wird. Das Skript umgeht das nicht.
- Der Click lief mit Firmware 1.0.1. Neuere Versionen könnten das Protokoll ändern.

## So funktioniert es

Click und Kickr reden nicht miteinander, das Skript übersetzt zwischen beiden.

**Click → PC:** Bluetooth Low Energy mit Zwifts eigenem, nicht veröffentlichtem Format. Der Click ist an der
Herstellernummer `0x094A` und dem Typ `0x0A` (rechts) oder `0x0B` (links) zu erkennen. Der PC sendet `RideOn` und
`02 03`, danach meldet der Click seine Tasten:

```
23 08 ff df ff ff 0f
│  │  └─ Tastenzustand als Varint, ein Bit pro Taste (0 = gedrückt), hier: +
│  └──── Protobuf-Feld 1
└─────── Nachrichtentyp „Tasten“
```

**PC → Kickr:** der offene Bluetooth-Standard FTMS. Das Skript fordert die Steuerung an (`00`), startet (`07`) und
sendet die Zielleistung (`05` und die Wattzahl als 16-Bit-Zahl). Beim Beenden setzt es die Steuerung zurück (`01`).

## Lizenz und Quellen

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE). Die Nutzung erfolgt auf eigene Gefahr.

Es verwendet [bleak](https://github.com/hbldh/bleak) und darüber
[dbus-fast](https://github.com/Bluetooth-Devices/dbus-fast), beide MIT. Das Wissen über das Click-Protokoll stammt vor
allem aus [BikeControl](https://github.com/OpenBikeControl/bikecontrol). Lizenztexte und alle Quellen stehen in
[THIRD_PARTY.md](THIRD_PARTY.md).

Dieses Projekt gehört nicht zu Zwift, Wahoo oder Garmin.
