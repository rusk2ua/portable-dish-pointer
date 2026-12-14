// Standard NMEA 0183 sentences used by both receivers: GGA, RMC, HDT, THS.
// Field layouts per the Quectel LG290P(03)&LGx80P(03) GNSS Protocol
// Specification v1.1, sections 2.2.1, 2.2.2, 2.2.11 and 2.2.12. They follow
// NMEA 0183 V4.11, which the UM982 also outputs.
#pragma once

#include "gnss_text.h"
#include "gnss_types.h"

namespace gnss {

struct Gga {
  bool has_time = false;
  uint32_t utc_ms_of_day = 0;
  bool has_pos = false;
  double lat_deg = 0, lon_deg = 0;
  int quality = 0;
  int sats = 0;
  double hdop = 0;
  double alt_msl_m = 0;
};

struct Rmc {
  bool has_time = false;
  uint32_t utc_ms_of_day = 0;
  bool data_valid = false;  // status 'A'
  bool has_pos = false;
  double lat_deg = 0, lon_deg = 0;
  bool has_date = false;
  int year = 0, month = 0, day = 0;
  char mode = 'N';
};

struct Hdt {
  bool valid = false;
  double heading_deg = 0;
};

struct Ths {
  bool valid = false;  // heading present and mode is not 'V'
  double heading_deg = 0;
  char mode = 'V';
};

bool parseGga(const Fields& f, Gga& out);
bool parseRmc(const Fields& f, Rmc& out);
bool parseHdt(const Fields& f, Hdt& out);
bool parseThs(const Fields& f, Ths& out);

// Folds GGA/RMC into a Position. Returns true if the sentence was one of them.
bool updatePosition(const Fields& f, uint32_t now_ms, Position& pos);

}  // namespace gnss
