# Software und Quellen Dritter

## Bibliotheken

Dieses Repository enthält keinen Code dieser Bibliotheken. `uv` lädt sie beim ersten Start von PyPI.
Wer sie zusammen mit dem Skript weitergibt, muss die folgenden Lizenztexte beilegen.

| Bibliothek | Zweck | Lizenz | Geprüfte Version |
|---|---|---|---|
| [bleak](https://github.com/hbldh/bleak) | Bluetooth Low Energy | MIT | 3.1.0 |
| [dbus-fast](https://github.com/Bluetooth-Devices/dbus-fast) | von bleak unter Linux benötigt | MIT | 5.2.0 |

### bleak

```text
MIT License

Copyright (c) 2020, Henrik Blidh

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

```

### dbus-fast

```text
MIT License

Copyright (c) 2022 Bluetooth Devices Authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Wissen über das Click-Protokoll

Zwift hat das Protokoll nicht veröffentlicht. Diese Projekte haben es untersucht und waren die Informationsquelle.
Aus ihnen wurden Fakten übernommen, etwa Kennungen, Nachrichtentypen, Tastenbits und die Anordnung der Tasten,
aber kein Programmcode. Ihre Lizenzen gelten für dieses Skript daher nicht.

| Projekt | Übernommenes Wissen | Lizenz des Projekts |
|---|---|---|
| [BikeControl](https://github.com/OpenBikeControl/bikecontrol) | Kennungen, Handshake, Tastenbits, Tastenanordnung | Non-Commercial License, frühere Versionen GPL-3.0 |
| [qdomyos-zwift](https://github.com/cagnulein/qdomyos-zwift) | Einschlafverhalten der rechten Hälfte | GPL-3.0 |
| [MaximumTrainer Redux](https://github.com/MaximumTrainer/MaximumTrainer_Redux) | Die linke Hälfte hält die rechte wach | GPL-3.0 |

## Marken

Zwift, Wahoo, KICKR, Garmin und Forerunner sind Marken ihrer jeweiligen Inhaber. Sie werden hier nur genannt, um die
Kompatibilität zu beschreiben. Dieses Projekt ist mit keinem der Unternehmen verbunden.
