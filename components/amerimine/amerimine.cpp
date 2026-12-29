#include "amerimine.h"

#include "esphome/core/log.h"

// Implemented by src/main.cpp at global namespace. The library is compiled
// with AMERIMINE_ESPHOME so it does not provide Arduino setup()/loop() symbols.
extern void amerimine_app_setup(bool manage_wifi);

namespace esphome {
namespace amerimine {

static const char *const TAG = "amerimine";

void AmeriMineComponent::setup() {
  ESP_LOGI(TAG, "Starting AmeriMine application");
  // ESPHome owns Wi-Fi, OTA, serial logging, and the global watchdog.
  amerimine_app_setup(false);
}

float AmeriMineComponent::get_setup_priority() const {
  // Start after ESPHome has initialized its Wi-Fi component. The Stratum
  // worker waits for a usable connection before attempting pool login.
  return setup_priority::AFTER_WIFI;
}

}  // namespace amerimine
}  // namespace esphome
