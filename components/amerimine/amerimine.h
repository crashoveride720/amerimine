#pragma once

#include "esphome/core/component.h"

namespace esphome {
namespace amerimine {

class AmeriMineComponent final : public Component {
 public:
  void setup() override;
  float get_setup_priority() const override;
};

}  // namespace amerimine
}  // namespace esphome
