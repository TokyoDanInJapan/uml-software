# Reference design: temperature-controlled compartments

This is one possible design. Yours can differ and still be right.

## Decisions

- **The locker decides that a parcel is unsafe.** The rule then works offline, as SR-05 demands of collection. The
  alternative was to send every reading to the cloud. A locker without a connection could then release unsafe food.
- **The locker blocks the code in its own cache.** A blocked code is not valid, so the existing collection workflow refuses
  it without a change. The refusal needs no network. The block stays with the entry, so a synchronisation does not lift it.
- **The range is two requirements.** SR-09 gives the lower limit and SR-10 the upper limit, so each can fail alone.
- **The worst-case temperatures are design values.** 3 °C and 7 °C are estimates from the data sheet of the cooling
  unit. TC-09 measures them.
- **Refrigeration is a variation point.** The existing configurations pick `NoCooling`, and the grocery network picks
  `CoolingUnit`.
- **The temperature monitor is part of the firmware image.** The image used 240 MiB of its 256 MiB budget. The monitor
  needs 12 MiB, so 4 MiB remain.

## Open questions

- The alert path estimate of 2.35 s leaves out the MQTT transit and the event bus.
- A recipient opens the door and does not take the food. Must the timer continue?
- Who removes an unsafe parcel, and how soon? The operator does it in this design, but no requirement says when.
- What happens to the 15-minute timer when the board restarts?
