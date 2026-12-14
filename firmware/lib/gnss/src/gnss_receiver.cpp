#include "gnss_receiver.h"

#include <string.h>

#include "lg580p.h"
#include "um982.h"

namespace gnss {

void Receiver::begin(const Settings& s, uint32_t now_ms) {
  settings_ = s;
  seq_.clear();
  buildConfig(s, seq_);
  seq_.start(now_ms);
  rate_window_start_ = now_ms;
  rate_window_count_ = 0;
  poll(now_ms);
}

void Receiver::feed(char c, uint32_t now_ms) {
  const char* line = lines_.feed(c);
  if (!line) return;
  if (on_line) on_line(line, on_line_ctx);
  if (!splitFields(line, fields_)) return;
  if (seq_.waiting()) {
    Ack a = classifyAck(fields_, seq_.current());
    if (a != Ack::None) {
      seq_.onAck(a);
      poll(now_ms);  // send the next command right away
      return;
    }
  }
  if (handleData(fields_, now_ms)) {
    heading_count_++;
    rate_window_count_++;
  }
}

void Receiver::poll(uint32_t now_ms) {
  const char* cmd = seq_.pollTx(now_ms);
  if (cmd) {
    char buf[CommandSequencer::kMaxText + 8];
    size_t n = frameCommand(cmd, buf, sizeof(buf));
    if (n > 0) {
      out_.write(buf, n);
      if (on_line) {
        char log[CommandSequencer::kMaxText + 12] = ">> ";
        strncat(log, buf, sizeof(log) - 4);
        size_t l = strlen(log);
        while (l > 0 && (log[l - 1] == '\r' || log[l - 1] == '\n')) log[--l] = '\0';
        on_line(log, on_line_ctx);
      }
    }
  }
  uint32_t span = now_ms - rate_window_start_;
  if (span >= 1000) {
    rate_hz_ = rate_window_count_ * 1000.0f / span;
    rate_window_start_ = now_ms;
    rate_window_count_ = 0;
  }
}

Receiver* makeReceiver(ReceiverType type, Output& out) {
  switch (type) {
    case ReceiverType::UM982: {
      static Um982Receiver um982(out);
      return &um982;
    }
    case ReceiverType::LG580P:
    default: {
      static Lg580pReceiver lg580p(out);
      return &lg580p;
    }
  }
}

}  // namespace gnss
