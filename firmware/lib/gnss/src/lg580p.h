// Quectel LG580P (03) dual-antenna heading receiver (SparkFun GPS-28019).
//
// Source for every command and field below: Quectel "LG290P(03)&LGx80P(03)
// GNSS Protocol Specification" v1.1 (PQTMCFGFIXRATE 2.3.28, PQTMCFGMSGRATE
// 2.3.15, PQTMTAR 2.3.42, PQTMCFGBLD 2.3.43, PQTMSAVEPAR 2.3.7, HDT 2.2.11,
// THS 2.2.12) and the "LG580P Series Dual-antenna Heading Application Note"
// v1.0 (heading = true north to the ANT1 -> ANT2 baseline; pitch + = ANT2 up).
#pragma once

#include "gnss_receiver.h"
#include "nmea_std.h"

namespace gnss {

// $PQTMTAR,MsgVer,Time,Quality,Res,Length,Pitch,Roll,Heading,Acc_Pitch,Acc_Roll,Acc_Heading,UsedSV
struct PqtmTar {
  int msg_ver = 0;
  bool has_time = false;
  uint32_t utc_ms_of_day = 0;
  int quality = 0;  // 0 none, 1 SPS, 2 DGPS/SBAS, 3 PPS, 4 fixed heading, 5 float heading
  bool has_length = false, has_pitch = false, has_roll = false, has_heading = false;
  double length_m = 0, pitch_deg = 0, roll_deg = 0, heading_deg = 0;
  bool has_acc = false;
  double acc_pitch_deg = 0, acc_roll_deg = 0, acc_heading_deg = 0;
  int used_sv = -1;
};

bool parsePqtmTar(const Fields& f, PqtmTar& out);
HeadingQuality tarQuality(int q);

// "$PQTMxxx,OK..." -> Ok, "$PQTMxxx,ERROR,<code>" -> Error, for command text "PQTMxxx,...".
Ack lg580pAck(const Fields& f, const char* cmd, int* err_code = nullptr);

// Fills `seq` with the LG580P setup for `s`. Exposed for tests.
void lg580pBuildConfig(const Settings& s, CommandSequencer& seq);

class Lg580pReceiver : public Receiver {
 public:
  explicit Lg580pReceiver(Output& out) : Receiver(out) {}
  ReceiverType type() const override { return ReceiverType::LG580P; }
  const char* name() const override { return "LG580P"; }
  uint32_t defaultBaud() const override { return 460800; }  // module default (SparkFun hookup guide)

 protected:
  void buildConfig(const Settings& s, CommandSequencer& seq) override { lg580pBuildConfig(s, seq); }
  size_t frameCommand(const char* text, char* out, size_t cap) override;
  Ack classifyAck(const Fields& f, const char* cmd) override { return lg580pAck(f, cmd); }
  bool handleData(const Fields& f, uint32_t now_ms) override;

 private:
  uint32_t last_tar_ms_ = 0;
  bool seen_tar_ = false;
};

}  // namespace gnss
