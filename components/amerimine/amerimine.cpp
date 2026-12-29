#include "amerimine.h"
#include "app_lifecycle.h"
#include "mining/miner.h"
#include "stratum/stratum.h"
#include "config/nvs_config.h"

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

void AmeriMineComponent::update() {
  // Read existing counters only. This runs on ESPHome's component scheduler
  // and never enters the SHA/mining hot path or performs network I/O.
  mining_stats_t *mining = miner_get_stats();
  mining_persistence_t *lifetime = nvs_stats_get();
  const uint32_t now = millis();
  const uint64_t session_hashes = mining->hashes;

  if (!has_sample_) {
    last_sample_ms_ = now;
    last_sample_hashes_ = session_hashes;
    has_sample_ = true;
  } else {
    const uint32_t elapsed_ms = now - last_sample_ms_;
    if (elapsed_ms > 0) {
      const uint64_t delta_hashes = session_hashes - last_sample_hashes_;
      const float instantaneous = static_cast<float>(
          static_cast<double>(delta_hashes) * 1000.0 / elapsed_ms);
      // Smooth the display value without modifying the miner's counters.
      smoothed_hashrate_ = smoothed_hashrate_ == 0.0f
          ? instantaneous
          : (0.25f * instantaneous) + (0.75f * smoothed_hashrate_);
      last_sample_ms_ = now;
      last_sample_hashes_ = session_hashes;
    }
  }

  if (hashrate_sensor_ != nullptr) hashrate_sensor_->publish_state(smoothed_hashrate_);
  if (hashes_sensor_ != nullptr) {
    hashes_sensor_->publish_state(static_cast<double>(lifetime->lifetimeHashes) + session_hashes);
  }
  if (submitted_sensor_ != nullptr) {
    submitted_sensor_->publish_state(static_cast<double>(lifetime->lifetimeShares) + mining->shares);
  }
  if (accepted_sensor_ != nullptr) {
    accepted_sensor_->publish_state(static_cast<double>(lifetime->lifetimeAccepted) + mining->accepted);
  }
  if (rejected_sensor_ != nullptr) {
    rejected_sensor_->publish_state(static_cast<double>(lifetime->lifetimeRejected) + mining->rejected);
  }
  if (blocks_sensor_ != nullptr) {
    blocks_sensor_->publish_state(static_cast<double>(lifetime->lifetimeBlocks) + mining->blocks);
  }
  if (best_difficulty_sensor_ != nullptr) {
    const double best = mining->bestDifficulty > lifetime->bestDifficultyEver
        ? mining->bestDifficulty : lifetime->bestDifficultyEver;
    best_difficulty_sensor_->publish_state(best);
  }
  if (pool_difficulty_sensor_ != nullptr) {
    pool_difficulty_sensor_->publish_state(miner_get_difficulty());
  }
  if (latency_sensor_ != nullptr) latency_sensor_->publish_state(mining->avgLatency);
  if (pool_connected_sensor_ != nullptr) {
    pool_connected_sensor_->publish_state(stratum_is_connected());
  }
  if (mining_active_sensor_ != nullptr) {
    mining_active_sensor_->publish_state(miner_is_running());
  }
  if (active_pool_sensor_ != nullptr) {
    const char *pool = stratum_get_pool();
    active_pool_sensor_->publish_state(pool != nullptr ? pool : "");
  }
}

float AmeriMineComponent::get_setup_priority() const {
  // Start after ESPHome has initialized its Wi-Fi component. The Stratum
  // worker waits for a usable connection before attempting pool login.
  return setup_priority::AFTER_WIFI;
}

}  // namespace amerimine
}  // namespace esphome
