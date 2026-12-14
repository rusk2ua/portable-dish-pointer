// Sends a list of configuration commands one at a time, waiting for each
// acknowledgement, with timeout and retry. Pure logic: the caller moves the
// bytes and decides whether an incoming sentence is an ack.
#pragma once

#include <stddef.h>
#include <stdint.h>

namespace gnss {

enum class Ack : uint8_t { None, Ok, Error };

class CommandSequencer {
 public:
  static constexpr int kMaxCommands = 16;
  static constexpr size_t kMaxText = 80;

  uint32_t timeout_ms = 700;
  int max_tries = 3;

  void clear();
  bool add(const char* text);  // false if the list is full or the text too long
  void start(uint32_t now_ms);

  // Returns the command to transmit now (once per try), else nullptr.
  // Also handles timeouts, so call it often.
  const char* pollTx(uint32_t now_ms);

  // Report the ack (or error) for the command in flight.
  void onAck(Ack a);

  bool running() const { return state_ == State::Send || state_ == State::Wait; }
  bool waiting() const { return state_ == State::Wait; }
  bool done() const { return state_ == State::Done; }
  int count() const { return count_; }
  int index() const { return idx_; }
  const char* current() const { return (idx_ < count_) ? cmds_[idx_] : ""; }
  int okCount() const { return ok_; }
  int failCount() const { return failed_; }
  int firstFailure() const { return first_fail_; }  // -1 if none
  const char* command(int i) const { return (i >= 0 && i < count_) ? cmds_[i] : ""; }

 private:
  enum class State : uint8_t { Idle, Send, Wait, Done };
  void next(bool ok);

  char cmds_[kMaxCommands][kMaxText];
  int count_ = 0;
  int idx_ = 0;
  int tries_ = 0;
  int ok_ = 0, failed_ = 0, first_fail_ = -1;
  uint32_t sent_ms_ = 0;
  State state_ = State::Idle;
};

}  // namespace gnss
