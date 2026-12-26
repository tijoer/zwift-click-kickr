# Third-party software and sources

## Libraries

This repository contains no code from these libraries. `uv` downloads them from PyPI on first start.
Anyone who redistributes them together with the script must include the license texts below.

| Library | Purpose | License | Version checked |
|---|---|---|---|
| [bleak](https://github.com/hbldh/bleak) | Bluetooth Low Energy | MIT | 3.1.0 |
| [dbus-fast](https://github.com/Bluetooth-Devices/dbus-fast) | required by bleak on Linux | MIT | 5.2.0 |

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

## Knowledge about the Click protocol

Zwift has not published the protocol. The projects below have investigated it and served as sources of information.
Facts such as identifiers, message types, button bits and the button layout were taken from them, but no program code.
Their licenses are therefore not considered to apply to this script.

| Project | Knowledge used | License of the project |
|---|---|---|
| [BikeControl](https://github.com/OpenBikeControl/bikecontrol) | identifiers, handshake, button bits, button layout | Non-Commercial License, earlier versions GPL-3.0 |
| [qdomyos-zwift](https://github.com/cagnulein/qdomyos-zwift) | sleep behavior of the right half | GPL-3.0 |
| [MaximumTrainer Redux](https://github.com/MaximumTrainer/MaximumTrainer_Redux) | the left half keeps the right one awake | GPL-3.0 |

## Trademarks

Zwift, Wahoo, KICKR, Garmin and Forerunner are trademarks of their respective owners. They are mentioned here only to
describe compatibility. This project is not affiliated with any of these companies.
