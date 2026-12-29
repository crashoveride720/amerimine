#pragma once

#include <stdint.h>
#include <string>

#include "esphome/core/component.h"

namespace esphome {
namespace amerimine {

class AmeriMineComponent final : public Component {
 public:
  void setup() override;
  float get_setup_priority() const override;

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
};

}  // namespace amerimine
}  // namespace esphome
