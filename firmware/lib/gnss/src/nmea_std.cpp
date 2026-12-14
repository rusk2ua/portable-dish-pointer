#include "nmea_std.h"

#include <string.h>

namespace gnss {

const char* headingQualityName(HeadingQuality q) {
  switch (q) {
    case HeadingQuality::Fixed: return "FIX";
    case HeadingQuality::Float: return "FLOAT";
    case HeadingQuality::Other: return "OTHER";
    default: return "NONE";
  }
}

// $--GGA,UTC,Lat,N/S,Lon,E/W,Quality,NumSatUsed,HDOP,Alt,M,Sep,M,DiffAge,DiffStation
bool parseGga(const Fields& f, Gga& out) {
  if (!isNmea(f, "GGA") || f.n < 10) return false;
  out = Gga();
  out.has_time = parseHhmmss(f[1], &out.utc_ms_of_day);
  out.has_pos = parseLatLon(f[2], f[3], &out.lat_deg) && parseLatLon(f[4], f[5], &out.lon_deg);
  parseInt(f[6], &out.quality);
  parseInt(f[7], &out.sats);
  parseDouble(f[8], &out.hdop);
  parseDouble(f[9], &out.alt_msl_m);
  return true;
}

// $--RMC,UTC,Status,Lat,N/S,Lon,E/W,SOG,COG,Date,MagVar,MagVarDir,ModeInd,NavStatus
bool parseRmc(const Fields& f, Rmc& out) {
  if (!isNmea(f, "RMC") || f.n < 10) return false;
  out = Rmc();
  out.has_time = parseHhmmss(f[1], &out.utc_ms_of_day);
  out.data_valid = strcmp(f[2], "A") == 0;
  out.has_pos = parseLatLon(f[3], f[4], &out.lat_deg) && parseLatLon(f[5], f[6], &out.lon_deg);
  const char* d = f[9];
  if (strlen(d) == 6) {
    bool digits = true;
    for (int i = 0; i < 6; i++) digits = digits && d[i] >= '0' && d[i] <= '9';
    if (digits) {
      out.day = (d[0] - '0') * 10 + (d[1] - '0');
      out.month = (d[2] - '0') * 10 + (d[3] - '0');
      out.year = 2000 + (d[4] - '0') * 10 + (d[5] - '0');
      out.has_date = out.day >= 1 && out.day <= 31 && out.month >= 1 && out.month <= 12;
    }
  }
  if (f.n > 12 && f[12][0]) out.mode = f[12][0];
  return true;
}

// $--HDT,Heading,T
bool parseHdt(const Fields& f, Hdt& out) {
  if (!isNmea(f, "HDT") || f.n < 2) return false;
  out = Hdt();
  out.valid = parseDouble(f[1], &out.heading_deg);
  return true;
}

// $--THS,Heading,Mode   (Mode: A autonomous, E estimated, V not valid)
bool parseThs(const Fields& f, Ths& out) {
  if (!isNmea(f, "THS") || f.n < 3) return false;
  out = Ths();
  out.mode = f[2][0] ? f[2][0] : 'V';
  out.valid = parseDouble(f[1], &out.heading_deg) && out.mode != 'V';
  return true;
}

bool updatePosition(const Fields& f, uint32_t now_ms, Position& pos) {
  Gga g;
  if (parseGga(f, g)) {
    pos.fix_quality = g.quality;
    pos.sats = g.sats;
    pos.hdop = g.hdop;
    pos.valid = g.has_pos && g.quality > 0;
    if (g.has_pos) {
      pos.lat_deg = g.lat_deg;
      pos.lon_deg = g.lon_deg;
      pos.alt_msl_m = g.alt_msl_m;
    }
    if (g.has_time) {
      pos.has_time = true;
      pos.utc_ms_of_day = g.utc_ms_of_day;
    }
    pos.rx_ms = now_ms;
    return true;
  }
  Rmc r;
  if (parseRmc(f, r)) {
    // RMC also carries a fix, so a position shows up before the first GGA.
    // GGA (sent every second too) then fills in quality, satellites and altitude.
    if (r.data_valid && r.has_pos) {
      pos.lat_deg = r.lat_deg;
      pos.lon_deg = r.lon_deg;
      pos.valid = true;
      pos.rx_ms = now_ms;
    } else if (!r.data_valid) {
      pos.valid = false;
    }
    if (r.has_date) {
      pos.has_date = true;
      pos.year = r.year;
      pos.month = r.month;
      pos.day = r.day;
    }
    if (r.has_time) {
      pos.has_time = true;
      pos.utc_ms_of_day = r.utc_ms_of_day;
    }
    return true;
  }
  return false;
}

}  // namespace gnss
