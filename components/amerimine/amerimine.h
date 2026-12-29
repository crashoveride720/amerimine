#pragma once

#include <stdint.h>
#include <string>

#include "esphome/core/component.h"
#include "esphome/components/sensor/sensor.h"
#include "esphome/components/binary_sensor/binary_sensor.h"
#include "esphome/components/text_sensor/text_sensor.h"

namespace esphome {
namespace amerimine {

class AmeriMineComponent final : public PollingComponent {
 public:
  void setup() override;
  void update() override;
  float get_setup_priority() const override;

  void set_hashrate_sensor(sensor::Sensor *value) { hashrate_sensor_ = value; }
  void set_hashes_sensor(sensor::Sensor *value) { hashes_sensor_ = value; }
  void set_submitted_sensor(sensor::Sensor *value) { submitted_sensor_ = value; }
  void set_accepted_sensor(sensor::Sensor *value) { accepted_sensor_ = value; }
  void set_rejected_sensor(sensor::Sensor *value) { rejected_sensor_ = value; }
  void set_blocks_sensor(sensor::Sensor *value) { blocks_sensor_ = value; }
  void set_best_difficulty_sensor(sensor::Sensor *value) { best_difficulty_sensor_ = value; }
  void set_pool_difficulty_sensor(sensor::Sensor *value) { pool_difficulty_sensor_ = value; }
  void set_latency_sensor(sensor::Sensor *value) { latency_sensor_ = value; }
  void set_pool_connected_sensor(binary_sensor::BinarySensor *value) { pool_connected_sensor_ = value; }
  void set_mining_active_sensor(binary_sensor::BinarySensor *value) { mining_active_sensor_ = value; }
  void set_active_pool_sensor(text_sensor::TextSensor *value) { active_pool_sensor_ = value; }

  void set_wallet(const std::string &value) { wallet_ = value; }
  void set_pool(const std::string &value) { pool_ = value; }
  void set_port(uint16_t value) { port_ = value; }
  void set_pool_password(const std::string &value) { pool_password_ = value; }
  void set_worker(const std::string &value) { worker_ = value; }

 protected:
  std::string wallet_;
  std::string pool_;
  uint16_t port_{0};
  std::string pool_password_;
  std::string worker_;

  sensor::Sensor *hashrate_sensor_{nullptr};
  sensor::Sensor *hashes_sensor_{nullptr};
  sensor::Sensor *submitted_sensor_{nullptr};
  sensor::Sensor *accepted_sensor_{nullptr};
  sensor::Sensor *rejected_sensor_{nullptr};
  sensor::Sensor *blocks_sensor_{nullptr};
  sensor::Sensor *best_difficulty_sensor_{nullptr};
  sensor::Sensor *pool_difficulty_sensor_{nullptr};
  sensor::Sensor *latency_sensor_{nullptr};
  binary_sensor::BinarySensor *pool_connected_sensor_{nullptr};
  binary_sensor::BinarySensor *mining_active_sensor_{nullptr};
  text_sensor::TextSensor *active_pool_sensor_{nullptr};

  uint32_t last_sample_ms_{0};
  uint64_t last_sample_hashes_{0};
  float smoothed_hashrate_{0.0f};
  bool has_sample_{false};
};

}  // namespace amerimine
}  // namespace esphome
