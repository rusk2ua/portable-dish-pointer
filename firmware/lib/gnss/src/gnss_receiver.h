// Receiver-independent driver interface. The application talks only to this
// class; LG580P and UM982 differ in their config commands, acks and heading
// sentence. No Arduino types: bytes in via feed(), bytes out via Output.
#pragma once

#include "command_sequencer.h"
#include "gnss_text.h"
#include "gnss_types.h"

namespace gnss {

// Where the driver writes command bytes (the UART on the device, a buffer in tests).
class Output {
 public:
  virtual ~Output() {}
  virtual void write(const char* data, size_t len) = 0;
};

class Receiver {
 public:
  explicit Receiver(Output& out) : out_(out) {}
  virtual ~Receiver() {}

  virtual ReceiverType type() const = 0;
  virtual const char* name() const = 0;
  virtual uint32_t defaultBaud() const = 0;  // factory default UART speed

  // Queue the configuration commands and start sending them.
  void begin(const Settings& s, uint32_t now_ms);

  // One received byte. Call for every byte from the receiver's UART.
  void feed(char c, uint32_t now_ms);

  // Call often (every loop): sends queued commands, handles timeouts, updates the rate.
  void poll(uint32_t now_ms);

  const Heading& heading() const { return heading_; }
  const Position& position() const { return position_; }
  uint32_t headingCount() const { return heading_count_; }
  float headingRateHz() const { return rate_hz_; }  // measured over the last second
  const CommandSequencer& config() const { return seq_; }
  const LineAssembler& lines() const { return lines_; }
  const Settings& settings() const { return settings_; }

  // Hook for logging: every verified line (and each command sent, prefixed ">> ").
  void (*on_line)(const char* line, void* ctx) = nullptr;
  void* on_line_ctx = nullptr;

 protected:
  // Fill the sequencer with this receiver's commands (text without framing).
  virtual void buildConfig(const Settings& s, CommandSequencer& seq) = 0;
  // Frame one command for the wire. Returns the length written to `out`.
  virtual size_t frameCommand(const char* text, char* out, size_t cap) = 0;
  // Is this sentence the ack for `cmd`?
  virtual Ack classifyAck(const Fields& f, const char* cmd) = 0;
  // Handle a data sentence (heading, position). Return true if it updated the heading.
  virtual bool handleData(const Fields& f, uint32_t now_ms) = 0;

  Heading heading_;
  Position position_;
  Settings settings_;

 private:
  Output& out_;
  LineAssembler lines_;
  CommandSequencer seq_;
  Fields fields_;
  uint32_t heading_count_ = 0;
  uint32_t rate_window_start_ = 0;
  uint32_t rate_window_count_ = 0;
  float rate_hz_ = 0;
};

// Builds a new driver for `type`, writing to `out`. The caller owns it
// (the app makes one at boot and keeps it).
Receiver* makeReceiver(ReceiverType type, Output& out);

}  // namespace gnss
