#include "command_sequencer.h"

#include <string.h>

namespace gnss {

void CommandSequencer::clear() {
  count_ = idx_ = tries_ = ok_ = failed_ = 0;
  first_fail_ = -1;
  state_ = State::Idle;
}

bool CommandSequencer::add(const char* text) {
  if (count_ >= kMaxCommands || strlen(text) >= kMaxText) return false;
  strcpy(cmds_[count_++], text);
  return true;
}

void CommandSequencer::start(uint32_t now_ms) {
  idx_ = tries_ = ok_ = failed_ = 0;
  first_fail_ = -1;
  sent_ms_ = now_ms;
  state_ = count_ > 0 ? State::Send : State::Done;
}

const char* CommandSequencer::pollTx(uint32_t now_ms) {
  if (state_ == State::Wait && now_ms - sent_ms_ >= timeout_ms) {
    if (tries_ < max_tries) {
      state_ = State::Send;
    } else {
      next(false);
    }
  }
  if (state_ != State::Send) return nullptr;
  tries_++;
  sent_ms_ = now_ms;
  state_ = State::Wait;
  return cmds_[idx_];
}

void CommandSequencer::onAck(Ack a) {
  if (state_ != State::Wait || a == Ack::None) return;
  next(a == Ack::Ok);
}

void CommandSequencer::next(bool ok) {
  if (ok) {
    ok_++;
  } else {
    failed_++;
    if (first_fail_ < 0) first_fail_ = idx_;
  }
  idx_++;
  tries_ = 0;
  state_ = idx_ < count_ ? State::Send : State::Done;
}

}  // namespace gnss
