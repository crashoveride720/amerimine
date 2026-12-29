#include "amerimine.h"
#include "app_lifecycle.h"

#include "esphome/core/log.h"

namespace esphome {
namespace amerimine {

static const char *const TAG = "amerimine";

void AmeriMineComponent::setup() {
  ESP_LOGI(TAG, "Starting AmeriMine application");
  // ESPHome owns Wi-Fi, OTA, serial logging, and the global watchdog.
  // YAML credentials override their NVS counterparts only when supplied.
  amerimine_app_setup(
      false,
      wallet_.empty() ? nullptr : wallet_.c_str(),
      pool_.empty() ? nullptr : pool_.c_str(),
      port_,
      pool_password_.empty() ? nullptr : pool_password_.c_str(),
      worker_.empty() ? nullptr : worker_.c_str());
}

float AmeriMineComponent::get_setup_priority() const {
  // Start after ESPHome has initialized its Wi-Fi component. The Stratum
  // worker waits for a usable connection before attempting pool login.
  return setup_priority::AFTER_WIFI;
}

}  // namespace amerimine
}  // namespace esphome
