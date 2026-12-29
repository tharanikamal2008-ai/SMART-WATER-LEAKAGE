#pragma once

#include <Arduino.h>

class LeakWindow3Min {
public:
  static constexpr size_t WINDOW_SECONDS = 180; // 3 minutes

  LeakWindow3Min(float diffThresholdLpm,
                 float continuousFlowThresholdLpm,
                 float minConfirmRatio = 0.85f)
      : diffThreshold_(diffThresholdLpm),
        continuousThreshold_(continuousFlowThresholdLpm),
        minConfirmRatio_(minConfirmRatio) {}

  void reset() {
    count_ = 0;
    index_ = 0;
    diffHits_ = 0;
    flowHits_ = 0;
  }

  // Call once every 1 second
  void pushSample(float inLpm, float outLpm) {
    const float diff = inLpm - outLpm;
    const uint8_t diffFlag = (inLpm > 0.5f && diff > diffThreshold_) ? 1 : 0;
    const uint8_t flowFlag = (inLpm > continuousThreshold_) ? 1 : 0;

    if (count_ == WINDOW_SECONDS) {
      diffHits_ -= diffFlags_[index_];
      flowHits_ -= flowFlags_[index_];
    } else {
      count_++;
    }

    diffFlags_[index_] = diffFlag;
    flowFlags_[index_] = flowFlag;
    diffHits_ += diffFlag;
    flowHits_ += flowFlag;

    index_ = (index_ + 1) % WINDOW_SECONDS;
  }

  bool isWindowFull() const { return count_ == WINDOW_SECONDS; }

  bool isLeakConfirmed() const {
    if (!isWindowFull()) return false;
    const float required = WINDOW_SECONDS * minConfirmRatio_;
    return (diffHits_ >= required) || (flowHits_ == WINDOW_SECONDS);
  }

  uint16_t diffHits() const { return diffHits_; }
  uint16_t flowHits() const { return flowHits_; }

private:
  float diffThreshold_;
  float continuousThreshold_;
  float minConfirmRatio_;

  uint8_t diffFlags_[WINDOW_SECONDS] = {0};
  uint8_t flowFlags_[WINDOW_SECONDS] = {0};
  size_t index_ = 0;
  size_t count_ = 0;
  uint16_t diffHits_ = 0;
  uint16_t flowHits_ = 0;
};
