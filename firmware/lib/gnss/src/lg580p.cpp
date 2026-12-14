#include "lg580p.h"

#include <math.h>
#include <stdio.h>
#include <string.h>

namespace gnss {

bool parsePqtmTar(const Fields& f, PqtmTar& out) {
  if (strcmp(f[0], "PQTMTAR") != 0 || f.n < 13) return false;
  out = PqtmTar();
  parseInt(f[1], &out.msg_ver);
  out.has_time = parseHhmmss(f[2], &out.utc_ms_of_day);
  parseInt(f[3], &out.quality);
  // f[4] reserved, always null
  out.has_length = parseDouble(f[5], &out.length_m);
  out.has_pitch = parseDouble(f[6], &out.pitch_deg);
  out.has_roll = parseDouble(f[7], &out.roll_deg);
  out.has_heading = parseDouble(f[8], &out.heading_deg);
  out.has_acc = parseDouble(f[9], &out.acc_pitch_deg);
  parseDouble(f[10], &out.acc_roll_deg);
  out.has_acc = parseDouble(f[11], &out.acc_heading_deg) && out.has_acc;
  parseInt(f[12], &out.used_sv);
  return true;
}

HeadingQuality tarQuality(int q) {
  switch (q) {
    case 4: return HeadingQuality::Fixed;
    case 5: return HeadingQuality::Float;
    case 0: return HeadingQuality::None;
    default: return HeadingQuality::Other;
  }
}

Ack lg580pAck(const Fields& f, const char* cmd, int* err_code) {
  // Command name is the text up to the first comma.
  const char* comma = strchr(cmd, ',');
  size_t n = comma ? static_cast<size_t>(comma - cmd) : strlen(cmd);
  if (strlen(f[0]) != n || strncmp(f[0], cmd, n) != 0) return Ack::None;
  if (strcmp(f[1], "OK") == 0) return Ack::Ok;
  if (strcmp(f[1], "ERROR") == 0) {
    if (err_code) parseInt(f[2], err_code);
    return Ack::Error;
  }
  return Ack::None;
}

void lg580pBuildConfig(const Settings& s, CommandSequencer& seq) {
  char buf[CommandSequencer::kMaxText];
  float rate = s.rate_hz > 0 ? s.rate_hz : 10.0f;
  if (rate > 20.0f) rate = 20.0f;  // LG580P max heading rate (module spec)
  int interval_ms = static_cast<int>(lroundf(1000.0f / rate));
  int per_second = static_cast<int>(lroundf(rate));  // GGA/RMC once per second
  if (per_second < 1) per_second = 1;

  snprintf(buf, sizeof buf, "PQTMCFGFIXRATE,W,%d", interval_ms);
  seq.add(buf);
  float bl = s.baseline_m;
  if (bl < 0 || bl > 5.0f) bl = 0;  // spec range [0, 5]; 0 = receiver estimates it
  snprintf(buf, sizeof buf, "PQTMCFGBLD,W,%.3f", bl);
  seq.add(buf);
  seq.add("PQTMCFGMSGRATE,W,PQTMTAR,1,1");  // every fix, message version 1
  snprintf(buf, sizeof buf, "PQTMCFGMSGRATE,W,GGA,%d", per_second);
  seq.add(buf);
  snprintf(buf, sizeof buf, "PQTMCFGMSGRATE,W,RMC,%d", per_second);
  seq.add(buf);
  // PQTMTAR carries everything HDT/THS do, plus quality, pitch and baseline.
  seq.add("PQTMCFGMSGRATE,W,HDT,0");
  seq.add("PQTMCFGMSGRATE,W,THS,0");
  seq.add("PQTMCFGMSGRATE,W,GSV,0");
  seq.add("PQTMCFGMSGRATE,W,GSA,0");
  seq.add("PQTMCFGMSGRATE,W,VTG,0");
  seq.add("PQTMCFGMSGRATE,W,GLL,0");
  if (s.save_to_nvm) seq.add("PQTMSAVEPAR");
}

size_t Lg580pReceiver::frameCommand(const char* text, char* out, size_t cap) {
  return buildNmea(out, cap, text);
}

bool Lg580pReceiver::handleData(const Fields& f, uint32_t now_ms) {
  if (updatePosition(f, now_ms, position_)) return false;

  PqtmTar t;
  if (parsePqtmTar(f, t)) {
    seen_tar_ = true;
    last_tar_ms_ = now_ms;
    Heading h;
    h.quality = tarQuality(t.quality);
    h.valid = t.has_heading && h.quality != HeadingQuality::None;
    h.heading_deg = t.heading_deg;
    h.pitch_deg = t.has_pitch ? t.pitch_deg : NAN;
    h.baseline_m = t.has_length ? t.length_m : NAN;
    h.heading_sd_deg = t.has_acc ? t.acc_heading_deg : NAN;
    h.pitch_sd_deg = t.has_acc ? t.acc_pitch_deg : NAN;
    h.sats = t.used_sv;
    h.has_time = t.has_time;
    h.utc_ms_of_day = t.utc_ms_of_day;
    h.output_delay_ms = -1;
    h.rx_ms = now_ms;
    heading_ = h;
    return true;
  }

  // HDT/THS fallback, used only if PQTMTAR isn't arriving (e.g. config failed).
  bool tar_fresh = seen_tar_ && (now_ms - last_tar_ms_) < 1000;
  if (tar_fresh) return false;
  Hdt hdt;
  Ths ths;
  double hdg = 0;
  bool ok = false;
  if (parseThs(f, ths)) {
    ok = ths.valid;
    hdg = ths.heading_deg;
  } else if (parseHdt(f, hdt)) {
    ok = hdt.valid;
    hdg = hdt.heading_deg;
  } else {
    return false;
  }
  Heading h;
  h.valid = ok;
  h.quality = ok ? HeadingQuality::Other : HeadingQuality::None;  // no fix status in HDT/THS
  h.heading_deg = hdg;
  h.pitch_deg = h.baseline_m = h.heading_sd_deg = h.pitch_sd_deg = NAN;
  h.rx_ms = now_ms;
  heading_ = h;
  return true;
}

}  // namespace gnss
