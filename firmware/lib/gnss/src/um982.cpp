#include "um982.h"

#include <ctype.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

namespace gnss {

namespace {

void copyField(char* dst, size_t cap, const char* src) {
  strncpy(dst, src, cap - 1);
  dst[cap - 1] = '\0';
}

bool startsWithNoCase(const char* s, const char* prefix) {
  for (; *prefix; s++, prefix++)
    if (tolower(static_cast<unsigned char>(*s)) != tolower(static_cast<unsigned char>(*prefix)))
      return false;
  return true;
}

bool containsNoCase(const char* s, const char* needle) {
  for (; *s; s++)
    if (startsWithNoCase(s, needle)) return true;
  return false;
}

}  // namespace

bool parseUnicoreHeader(const Fields& f, UnicoreHeader& out) {
  // name, CPUIdle, TimeRef, TimeStatus, Wn, Ms, reserved, version, leap sec, output delay
  if (f.semicolon != 10) return false;
  out = UnicoreHeader();
  if (!parseInt(f[1], &out.cpu_idle) || !parseInt(f[4], &out.week)) return false;
  double ms_d = 0;
  if (!parseDouble(f[5], &ms_d) || ms_d < 0) return false;
  out.ms_of_week = static_cast<uint32_t>(ms_d);
  copyField(out.time_ref, sizeof out.time_ref, f[2]);
  copyField(out.time_status, sizeof out.time_status, f[3]);
  parseInt(f[8], &out.leap_s);
  parseInt(f[9], &out.output_delay_ms);
  return true;
}

uint32_t gpsToUtcMsOfDay(uint32_t ms_of_week, int leap_s) {
  const int64_t kWeek = 604800000LL, kDay = 86400000LL;
  int64_t t = static_cast<int64_t>(ms_of_week) - static_cast<int64_t>(leap_s) * 1000;
  t = ((t % kWeek) + kWeek) % kWeek;
  return static_cast<uint32_t>(t % kDay);
}

bool parseUniHeading(const Fields& f, UniHeading& out) {
  if (strcmp(f[0], "UNIHEADINGA") != 0) return false;
  out = UniHeading();
  if (!parseUnicoreHeader(f, out.hdr)) return false;
  const int d = f.semicolon;
  if (f.n < d + 11) return false;
  copyField(out.sol_stat, sizeof out.sol_stat, f[d + 0]);
  copyField(out.pos_type, sizeof out.pos_type, f[d + 1]);
  bool ok = parseDouble(f[d + 2], &out.length_m) && parseDouble(f[d + 3], &out.heading_deg) &&
            parseDouble(f[d + 4], &out.pitch_deg);
  // f[d + 5] reserved
  parseDouble(f[d + 6], &out.heading_sd_deg);
  parseDouble(f[d + 7], &out.pitch_sd_deg);
  // f[d + 8] base station id (quoted)
  parseInt(f[d + 9], &out.svs_tracked);
  parseInt(f[d + 10], &out.svs_used);
  return ok;
}

HeadingQuality unicorePosTypeQuality(const char* p) {
  if (!strcmp(p, "NARROW_INT") || !strcmp(p, "WIDE_INT") || !strcmp(p, "L1_INT") ||
      !strcmp(p, "INS_RTKFIXED"))
    return HeadingQuality::Fixed;
  if (!strcmp(p, "NARROW_FLOAT") || !strcmp(p, "IONOFREE_FLOAT") || !strcmp(p, "L1_FLOAT") ||
      !strcmp(p, "INS_RTKFLOAT"))
    return HeadingQuality::Float;
  if (!*p || !strcmp(p, "NONE")) return HeadingQuality::None;
  return HeadingQuality::Other;
}

Ack unicoreAck(const Fields& f, const char* cmd) {
  if (!startsWithNoCase(f[0], "command") || f[0][7] != '\0') return Ack::None;
  // Exact (case-insensitive) match, so "GPGGA 1" isn't acked by "GPGGA 10".
  if (strlen(f[1]) != strlen(cmd) || !startsWithNoCase(f[1], cmd)) return Ack::None;
  for (int i = 2; i < f.n; i++) {
    if (containsNoCase(f[i], "response")) return containsNoCase(f[i], "OK") ? Ack::Ok : Ack::Error;
  }
  return Ack::None;
}

void um982BuildConfig(const Settings& s, CommandSequencer& seq) {
  char buf[CommandSequencer::kMaxText];
  float rate = s.rate_hz > 0 ? s.rate_hz : 10.0f;
  if (rate > 20.0f) rate = 20.0f;  // RTK + heading tops out at 20 Hz
  seq.add("UNLOG");                // stop everything on this port, then add what we use
  seq.add("CONFIG HEADING FIXLENGTH");  // antennas fixed to one board (the default mode)
  if (s.baseline_m > 0) {
    int len_cm = static_cast<int>(lroundf(s.baseline_m * 100.0f));
    int tol_cm = static_cast<int>(lroundf(s.baseline_tol_m * 100.0f));
    if (tol_cm < 1) tol_cm = 1;
    snprintf(buf, sizeof buf, "CONFIG HEADING LENGTH %d %d", len_cm, tol_cm);
    seq.add(buf);
  }
  seq.add("GPGGA 1");  // 1 Hz; output rate is the period in seconds
  seq.add("GPRMC 1");
  snprintf(buf, sizeof buf, "UNIHEADINGA %.2f", 1.0f / rate);
  seq.add(buf);
  if (s.save_to_nvm) seq.add("SAVECONFIG");
}

size_t Um982Receiver::frameCommand(const char* text, char* out, size_t cap) {
  // Abbreviated ASCII commands need no checksum (reference book, chapter 1).
  int n = snprintf(out, cap, "%s\r\n", text);
  return (n > 0 && static_cast<size_t>(n) < cap) ? static_cast<size_t>(n) : 0;
}

bool Um982Receiver::handleData(const Fields& f, uint32_t now_ms) {
  if (updatePosition(f, now_ms, position_)) return false;
  UniHeading u;
  if (!parseUniHeading(f, u)) return false;
  Heading h;
  h.quality = strcmp(u.sol_stat, "SOL_COMPUTED") == 0 ? unicorePosTypeQuality(u.pos_type)
                                                       : HeadingQuality::None;
  h.valid = h.quality != HeadingQuality::None;
  h.heading_deg = u.heading_deg;
  h.pitch_deg = u.pitch_deg;
  h.baseline_m = u.length_m;
  h.heading_sd_deg = u.heading_sd_deg;
  h.pitch_sd_deg = u.pitch_sd_deg;
  h.sats = u.svs_used;
  h.has_time = strcmp(u.hdr.time_status, "UNKNOWN") != 0;
  h.utc_ms_of_day = gpsToUtcMsOfDay(u.hdr.ms_of_week, u.hdr.leap_s);
  h.output_delay_ms = u.hdr.output_delay_ms;
  h.rx_ms = now_ms;
  heading_ = h;
  return true;
}

}  // namespace gnss
