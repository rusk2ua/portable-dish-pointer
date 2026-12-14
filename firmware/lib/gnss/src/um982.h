// Unicore UM982 dual-antenna heading receiver (ArduSimple simpleRTK3B Compass).
//
// Source for every command and field below: Unicore "N4 High Precision
// Products Commands and Logs Reference Book" V2 R1.1 (Heading configuration
// 1.3 and 4.8, data output command syntax 7, ASCII header Table 7-49,
// UNIHEADING 7.3.46 / Table 7-115, UNLOG 8.1, position type Table 0-4,
// solution status Table 0-5, CRC Appendix 1). Heading = true north to the
// master (ANT1) -> slave (ANT2) baseline. Command acks have the form
// "$command,<command text>,response: OK*hh" (as handled by SparkFun's
// Unicore Arduino library; the reference book doesn't show them).
#pragma once

#include "gnss_receiver.h"
#include "nmea_std.h"

namespace gnss {

struct UnicoreHeader {
  int cpu_idle = 0;
  char time_ref[8] = "";
  char time_status[12] = "";  // "FINE" once GNSS time is known, else "UNKNOWN"
  int week = 0;
  uint32_t ms_of_week = 0;
  int leap_s = 0;
  int output_delay_ms = 0;  // data output time minus signal receive time
};

// Parses the 9 header fields between the log name and ';'.
bool parseUnicoreHeader(const Fields& f, UnicoreHeader& out);

// GPS week time -> UTC milliseconds since midnight.
uint32_t gpsToUtcMsOfDay(uint32_t ms_of_week, int leap_s);

struct UniHeading {
  UnicoreHeader hdr;
  char sol_stat[20] = "";  // SOL_COMPUTED, INSUFFICIENT_OBS, NO_CONVERGENCE, COV_TRACE
  char pos_type[20] = "";  // NONE, NARROW_INT, NARROW_FLOAT, ...
  double length_m = 0, heading_deg = 0, pitch_deg = 0;
  double heading_sd_deg = 0, pitch_sd_deg = 0;
  int svs_tracked = 0, svs_used = 0;
};

// #UNIHEADINGA,<header>;sol stat,pos type,length,heading,pitch,reserved,
//   hdgstddev,ptchstddev,stn id,#SVs,#solnSVs,#obs,#multi,reserved,ext sol stat,sig masks x2
bool parseUniHeading(const Fields& f, UniHeading& out);
HeadingQuality unicorePosTypeQuality(const char* pos_type);

// "$command,<cmd>,response: OK" -> Ok; a response naming <cmd> without OK -> Error.
// <cmd> must match the echoed command exactly (case-insensitive).
Ack unicoreAck(const Fields& f, const char* cmd);

// Fills `seq` with the UM982 setup for `s`. Exposed for tests.
void um982BuildConfig(const Settings& s, CommandSequencer& seq);

class Um982Receiver : public Receiver {
 public:
  explicit Um982Receiver(Output& out) : Receiver(out) {}
  ReceiverType type() const override { return ReceiverType::UM982; }
  const char* name() const override { return "UM982"; }
  uint32_t defaultBaud() const override { return 115200; }  // FRESET default (reference book 8.2)

 protected:
  void buildConfig(const Settings& s, CommandSequencer& seq) override { um982BuildConfig(s, seq); }
  size_t frameCommand(const char* text, char* out, size_t cap) override;
  Ack classifyAck(const Fields& f, const char* cmd) override { return unicoreAck(f, cmd); }
  bool handleData(const Fields& f, uint32_t now_ms) override;
};

}  // namespace gnss
