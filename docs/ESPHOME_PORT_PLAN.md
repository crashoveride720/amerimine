# ESPHome Integration Plan

## Scope

Add AmeriMine as an ESPHome external component while preserving the standalone PlatformIO firmware and its mining performance. The initial target is the existing ESP32-2432S028R / CYD (ESP32-D0WD-V3, dual core, ILI9341).

This is an integration track, not a rewrite of the mining engine.

## Repository baseline

- Upstream: https://github.com/ameriuse/amerimine
- Fork: https://github.com/crashoveride720/amerimine
- Integration branch: `esphome-integration`
- Baseline: fork main was identical to upstream main when this branch was created.
- Original build: PlatformIO, Arduino framework, ESP32 classic target.
- Primary performance path: hardware SHA peripheral and pipelined Xtensa assembly, with mining task pinned to Core 1.
- Stratum v1 client and share submission run in a dedicated FreeRTOS task.
- Existing application entry point in `src/main.cpp` currently owns setup, Wi-FiManager, NVS, display, monitor, watchdog, OTA and task creation.

## Architectural decision

ESPHome must own the firmware lifecycle. Do not compile the existing Arduino `setup()` / `loop()` as a second application beside ESPHome.

Refactor the current boot sequence into an explicit AmeriMine application lifecycle function. The ESPHome component calls that function from its `setup()` hook; the mining, Stratum and monitor workers remain dedicated FreeRTOS tasks. The standalone Arduino `setup()` / `loop()` wrappers remain available for PlatformIO.

The ESPHome component must not start WiFiManager or independently configure Wi-Fi. ESPHome owns Wi-Fi credentials, connection and reconnection. AmeriMine's Stratum client should wait for ESPHome-managed network availability and reconnect to the configured pool.

ESPHome mode does not reinitialize the global ESP-IDF task watchdog or acquire a separate power-management lock. AmeriMine's mining-stall monitor task remains enabled; this is an application-level progress watchdog, not a replacement for ESPHome's task watchdog. Validate watchdog behavior under sustained mining before declaring the policy complete.

## Proposed component layout

```
components/
  amerimine/
    __init__.py
    amerimine.h
    amerimine.cpp
    sensor.py
    binary_sensor.py
    switch.py
    text_sensor.py
examples/
  esphome/
    cyd-miner.yaml
docs/
  ESPHOME_PORT_PLAN.md
```

The external component is loaded with ESPHome's `external_components` Git source and `components: [amerimine]`. A root `library.json` makes the existing `src/` and `include/` trees consumable as a PlatformIO library dependency, avoiding a duplicated copy of the miner source.

## Framework and build constraints

- First integration target should use ESPHome's Arduino framework option on the classic ESP32, because the current firmware depends extensively on Arduino APIs (`WiFi`, `Preferences`, `String`, Arduino `Serial`, TFT_eSPI and Arduino libraries).
- Arduino is an ESP-IDF component in current ESPHome, not the legacy PlatformIO toolchain.
- ESPHome 2026.2+ selectively compiles Arduino libraries. Any required Arduino libraries must be explicitly declared by the external component's code generation/build configuration; do not assume every PlatformIO dependency is automatically available.
- Preserve the current CYD compile-time pin and TFT_eSPI configuration. Do not silently replace the proven ILI9341 driver/pin mapping.
- The current PlatformIO build remains supported and is the control build for performance comparison.

## First implementation milestones

1. **Lifecycle extraction — implemented, build validation pending:** `amerimine_app_setup(manage_wifi)` now contains the shared boot sequence. The standalone Arduino wrappers call it with `true`; ESPHome calls it with `false`. PlatformIO behavior is intended to remain unchanged.
2. **ESPHome component skeleton — implemented, build validation pending:** added the Python external component, C++ adapter, and CYD example YAML. The component currently registers a lifecycle adapter only; Home Assistant sensors and controls are not implemented yet.
3. **Network ownership — first pass implemented:** ESPHome mode bypasses WiFiManager, the standalone Wi-Fi reconnect task, ArduinoOTA startup, the on-device Wi-Fi setup wizard, and standalone button/factory-reset handling. The legacy Wi-Fi API has ESPHome-mode stubs so shared monitor code reads the ESPHome-managed Arduino Wi-Fi state.
4. **Mining control and telemetry:** expose mining enable/disable and read-only metrics from existing stats structures. Avoid expensive polling or heap allocations in the mining loop.
5. **Display compatibility:** preserve the original on-device display as an optional feature, with its SPI/TFT configuration isolated from ESPHome display components.
6. **Build and runtime validation:** compile in ESPHome Builder, flash test hardware, verify Wi-Fi, Stratum subscription, accepted/rejected share handling, watchdog stability, display responsiveness and sustained hashrate against the PlatformIO baseline.

## Initial Home Assistant entities

Read-only sensors: hashrate, total hashes, accepted shares, rejected shares, best difficulty, pool difficulty, uptime, chip temperature (only if the existing target API is reliable).

Binary sensors: pool connected, mining active.

Controls: mining enable/disable switch.

Text sensors: pool/worker status and firmware version. Never publish the wallet or Wi-Fi password as a sensor.

## Non-negotiable validation rules

- Do not modify or weaken existing tests to accommodate implementation defects.
- Do not change SHA-256 assembly, nonce handling, share validation or Stratum protocol behavior as part of the initial ESPHome integration.
- Keep standalone PlatformIO builds working throughout.
- Record baseline hashrate, free heap, temperature, share acceptance and long-run stability before and after each integration milestone.
- A GitHub Actions compile workflow now builds `examples/esphome/cyd-miner.yaml` with ESPHome 2026.12.0. Its first run is the initial validation of the library packaging and dependency declarations.
- No successful ESPHome compile or hardware run has been confirmed yet.
- A successful compile is not proof of a working miner; end-to-end pool share acceptance is required.
