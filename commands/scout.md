---
description: Show Scout status or set passive, normal, aggressive, or off mode.
argument-hint: [status|on|off|passive|normal|aggressive|report]
---

For `$ARGUMENTS`, use the `scout-guard` CLI. Map `on` to `mode passive`; map `off`, `passive`, `normal`, and `aggressive` to `mode <value>`; map an empty argument or `status` to `status`; map `report` to `report`. Do not change modes for any other argument. Show the CLI result to the user. A mode change only affects Scout's installed hook, and the user must trust that hook in the host.
