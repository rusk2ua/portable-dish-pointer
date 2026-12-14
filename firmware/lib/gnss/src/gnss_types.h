// Receiver-independent GNSS data types.
//
// Pure C++ with no Arduino dependencies, so it builds on the host for tests.
#pragma once

#include <stdint.h>

namespace gnss {

// Which dual-antenna heading receiver is fitted.
enum class ReceiverType : uint8_t {
  LG580P = 1,  // Quectel LG580P (SparkFun GPS-28019)
  UM982 = 2,   // Unicore UM982 (ArduSimple simpleRTK3B Compass)
};

// Heading solution quality, mapped from each receiver's own status codes.
enum class HeadingQuality : uint8_t {
  None = 0,   // no heading
  Other = 1,  // a heading value with no carrier-phase fix (or unknown status)
  Float = 2,  // RTK float: usable as a rough indication only
  Fixed = 3,  // RTK fixed integer ambiguities: trust it
};

const char* headingQualityName(HeadingQuality q);

// Settings sent to the receiver when the driver starts.
struct Settings {
  float rate_hz = 20.0f;          // heading output rate (both receivers top out at 20 Hz)
  float baseline_m = 0.0f;        // known antenna separation; 0 = let the receiver work it out
  float baseline_tol_m = 0.03f;   // UM982 only: allowed baseline error when baseline_m > 0
  bool save_to_nvm = false;       // append the receiver's save-config command
};

// One dual-antenna heading epoch. Angles in degrees, NaN where not reported.
struct Heading {
  bool valid = false;             // heading value present (check quality before trusting it)
  HeadingQuality quality = HeadingQuality::None;
  double heading_deg = 0;         // true north, ANT1 -> ANT2, [0, 360)
  double pitch_deg = 0;           // baseline pitch, ANT1 -> ANT2, + = ANT2 higher
  double baseline_m = 0;          // measured antenna separation
  double heading_sd_deg = 0;      // 1-sigma (UM982) or accuracy estimate (LG580P)
  double pitch_sd_deg = 0;
  int sats = -1;                  // satellites used in the heading solution
  bool has_time = false;
  uint32_t utc_ms_of_day = 0;     // epoch time, UTC
  int output_delay_ms = -1;       // receiver-reported output latency (UM982), -1 if unknown
  uint32_t rx_ms = 0;             // local millis() when the sentence finished arriving
};

// Position and time, for the sun calculation and the status line.
struct Position {
  bool valid = false;             // a usable fix
  double lat_deg = 0;
  double lon_deg = 0;
  double alt_msl_m = 0;
  int fix_quality = 0;            // GGA quality indicator (0 none, 1 SPS, 2 DGPS, 4 RTK fix, 5 float)
  int sats = 0;
  double hdop = 0;
  bool has_time = false;
  uint32_t utc_ms_of_day = 0;
  bool has_date = false;
  int year = 0, month = 0, day = 0;
  uint32_t rx_ms = 0;
};

}  // namespace gnss
