# AmeriMine ESPHome component

This is the first CYD-focused integration pass. It embeds the existing AmeriMine
firmware source as a library; it does not replace the SHA-256 engine, Stratum
client, or mining worker tasks.

## Configuration

Use ESPHome for Wi-Fi, API and OTA. Provide the Bitcoin wallet with an ESPHome
secret rather than committing it in the YAML file.

```yaml
external_components:
  - source:
      type: git
      url: https://github.com/crashoveride720/amerimine
      ref: esphome-integration
    components: [amerimine]

amerimine:
  wallet: !secret bitcoin_wallet
  pool: "public-pool.io"
  port: 21496
  pool_password: "x"
  worker: "amerimine-esphome"
```

Supported options:

- `wallet`: Bitcoin wallet / payout address.
- `pool`: Stratum pool hostname.
- `port`: Stratum TCP port (1-65535).
- `pool_password`: Stratum worker password.
- `worker`: worker suffix/name.

Each field is optional. Supplied values override the corresponding saved NVS
value; omitted values retain the saved setting. NVS is only written when a
supplied value actually differs, avoiding flash writes on every reboot.

## Ownership

ESPHome owns Wi-Fi, OTA, serial logging, and its global watchdog. AmeriMine
does not start WiFiManager, ArduinoOTA, the standalone Wi-Fi reconnect task,
or the standalone button/factory-reset workflow in embedded mode.

The current component does not yet publish Home Assistant sensors, switches,
or text sensors. Those are a later milestone after the CYD firmware compiles
and runtime behavior is validated.

## Current support boundary

- Initial board: ESP32-2432S028R CYD with ILI9341 display.
- Framework: Arduino on ESPHome's ESP-IDF-based build system.
- Mining implementation: existing hardware SHA-256 and FreeRTOS worker code.
- Status: compile validation and hardware testing are still pending.
