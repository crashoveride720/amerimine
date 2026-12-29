#pragma once

#include <Arduino.h>

// Shared AmeriMine application lifecycle. The standalone Arduino entry point
// calls this with manage_wifi=true; the ESPHome component calls it with false
// so ESPHome remains the sole owner of Wi-Fi provisioning and reconnection.
//
// Optional pool credentials are applied over the persisted NVS configuration
// before the Stratum client and mining tasks are initialized.
void amerimine_app_setup(bool manage_wifi,
                         const char *wallet = nullptr,
                         const char *pool_url = nullptr,
                         uint16_t pool_port = 0,
                         const char *pool_password = nullptr,
                         const char *worker_name = nullptr);
