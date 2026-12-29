#pragma once

// Shared AmeriMine application lifecycle. The standalone Arduino entry point
// calls this with manage_wifi=true; the ESPHome component calls it with false
// so ESPHome remains the sole owner of Wi-Fi provisioning and reconnection.
void amerimine_app_setup(bool manage_wifi);
