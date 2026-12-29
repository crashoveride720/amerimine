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

The component publishes the core miner telemetry selected for operational
monitoring. The example YAML enables these entities:

- Hashrate (H/s), sampled every 5 seconds with a light EMA.
- Lifetime hashes, submitted shares, accepted shares, rejected shares, and blocks.
- Best difficulty, current pool difficulty, and average Stratum latency.
- Pool-connected and mining-active binary sensors.
- Active pool hostname.

The counters combine the persisted lifetime totals with the current session.
The hashrate is calculated from the existing session hash counter. No mining
algorithm, SHA implementation, or miner task is modified to publish telemetry.

External market/network lookups (BTC price, mempool difficulty/fees, network
hashrate, and public-pool API data) are intentionally not exposed. They are
not required to establish miner health and would add background HTTP traffic,
TLS/API dependencies, and memory pressure on the classic ESP32.

## Browser management and OTA

The example enables ESPHome web_server v3 on port 80 with Digest
authentication, plus both native ESPHome OTA and web-server OTA. Browse to
http://192.168.0.44/ after the device joins the configured LAN. Credentials
are supplied through web_server_username and web_server_password in
secrets.yaml. Keep this HTTP service on a trusted LAN; it is not intended
for internet exposure.

The example reserves 192.168.0.44 and currently assumes gateway
192.168.0.1 with a /24 subnet. Change the gateway/subnet if the target
LAN uses a different network.

The web server and OTA uploader consume additional flash and heap. Compile
validation cannot establish that the device remains stable or maintains its
normal hashrate while serving browser clients. Hardware testing under active
mining is required.

## Current support boundary

- Initial board: ESP32-2432S028R CYD with ILI9341 display.
- Framework: Arduino on ESPHome's ESP-IDF-based build system.
- Mining implementation: existing hardware SHA-256 and FreeRTOS worker code.
- Status: ESPHome compile validation is run by GitHub Actions; runtime behavior and mining performance with the web server enabled require hardware testing.
