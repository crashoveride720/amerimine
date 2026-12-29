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

Refactor the current boot sequence into explicit AmeriMine subsystem lifecycle functions, then have the ESPHome component call those functions from its own `setup()` and `loop()` hooks. Keep the mining and Stratum worker tasks as FreeRTOS tasks, with their current core affinity and priority policy retained where supported.

The ESPHome component must not start WiFiManager or independently configure Wi-Fi. ESPHome owns Wi-Fi credentials, connection and reconnection. AmeriMine's Stratum client should wait for ESPHome-managed network availability and reconnect to the configured pool.

Avoid two watchdog owners. Define and document a single watchdog policy compatible with ESPHome's scheduler and the miner's yield behavior before enabling the mining tasks.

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

The external component is loaded with ESPHome's `external_components` Git source and `components: [amerimine]`.

## Framework and build constraints

- First integration target should use ESPHome's Arduino framework option on the classic ESP32, because the current firmware depends extensively on Arduino APIs (`WiFi`, `Preferences`, `String`, Arduino `Serial`, TFT_eSPI and Arduino libraries).
- Arduino is an ESP-IDF component in current ESPHome, not the legacy PlatformIO toolchain.
- ESPHome 2026.2+ selectively compiles Arduino libraries. Any required Arduino libraries must be explicitly declared by the external component's code generation/build configuration; do not assume every PlatformIO dependency is automatically available.
- Preserve the current CYD compile-time pin and TFT_eSPI configuration. Do not silently replace the proven ILI9341 driver/pin mapping.
- The current PlatformIO build remains supported and is the control build for performance comparison.

## First implementation milestones

1. **Lifecycle extraction:** isolate the existing boot sequence from Arduino `setup()` / `loop()` without behavior changes in the PlatformIO build.
2. **ESPHome component skeleton:** validate YAML schema, register the C++ component, and add an example configuration targeting CYD.
3. **Network ownership:** remove WiFiManager from the ESPHome path; use ESPHome Wi-Fi state and keep Stratum reconnection independent.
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
- A successful compile is not proof of a working miner; end-to-end pool share acceptance is required.
