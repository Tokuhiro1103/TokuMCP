# TPro Application: Toku's iOS Bluetooth App from a QUT Industry Project

## What the TPro Application Is and Toku's Role

The TPro Application is an iOS app built by a student team in IFN711 IT Industry Project at QUT (2025) with the industry partner GravityFit. It connects over Bluetooth Low Energy (BLE) to TPro, a posture sensor used in training, and receives its data. The team split the work into five main tasks, and Toku was responsible for the BLE connection. He had no prior BLE knowledge and no experience of team development projects, and learned it by researching on his own. The industry partner praised his device-discovery feature, which he built before any hardware was available.

## How Toku Kept the TPro Project Moving Without the Real Sensor

When Toku started on the connection itself, the sensor hardware from the industry partner was not ready, and testing with the real device might not happen before the deadline. The team lost its meeting topics and tasks, and output dropped. After his tutor advised him to have a backup plan, Toku built a macOS app that acts as a BLE peripheral with the same service and characteristic UUIDs as the real TPro sensor, and streams prepared CSV data line by line. With it, the iOS app's connection and data transfer were demonstrated successfully, and the project moved again.

His lessons: dividing work clearly lets each member know what to research and focus on (in earlier QUT group work everyone did the same task and it was inefficient), and finishing a team project needs more than doing your own task: you also have to watch external dependencies, such as hardware from an industry partner, and plan for those risks early.

## BLE Technical Details of the TPro Application

- Scanning keeps devices with a name and a signal stronger than -80 dBm, and stops after 15 seconds; connecting times out after 10 seconds.
- File transfer uses a small custom protocol: a 1-byte command, a 2-byte sequence number and a payload, acknowledged packet by packet (stop-and-wait), with a 30-second timeout reset on every packet.
- Toku's simulator splits CSV data into lines to fit small BLE packets, and when the send queue is full it pauses until the system says it is ready again (back-pressure).

Weaknesses he names: the app does not reconnect automatically after a disconnection (he would save the device identifier, retry with backoff and resume transfers using the sequence numbers), and some screens still used mock data.
