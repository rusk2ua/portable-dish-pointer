#include "gnss_text.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

namespace gnss {

namespace {

int hexVal(char c) {
  if (c >= '0' && c <= '9') return c - '0';
  if (c >= 'A' && c <= 'F') return c - 'A' + 10;
  if (c >= 'a' && c <= 'f') return c - 'a' + 10;
  return -1;
}

// Length of the line without trailing CR/LF.
size_t trimmedLen(const char* s) {
  size_t n = strlen(s);
  while (n > 0 && (s[n - 1] == '\r' || s[n - 1] == '\n')) n--;
  return n;
}

}  // namespace

uint8_t nmeaChecksum(const char* data, size_t n) {
  uint8_t cs = 0;
  for (size_t i = 0; i < n; i++) cs ^= static_cast<uint8_t>(data[i]);
  return cs;
}

bool nmeaChecksumOk(const char* line) {
  if (!line || line[0] != '$') return false;
  size_t n = trimmedLen(line);
  if (n < 4 || line[n - 3] != '*') return false;
  int hi = hexVal(line[n - 2]), lo = hexVal(line[n - 1]);
  if (hi < 0 || lo < 0) return false;
  return nmeaChecksum(line + 1, n - 4) == static_cast<uint8_t>((hi << 4) | lo);
}

size_t buildNmea(char* out, size_t cap, const char* body) {
  uint8_t cs = nmeaChecksum(body, strlen(body));
  int n = snprintf(out, cap, "$%s*%02X\r\n", body, cs);
  if (n < 0 || static_cast<size_t>(n) >= cap) return 0;
  return static_cast<size_t>(n);
}

uint32_t unicoreCrc32(const char* data, size_t n) {
  uint32_t crc = 0;
  for (size_t i = 0; i < n; i++) {
    crc ^= static_cast<uint8_t>(data[i]);
    for (int b = 0; b < 8; b++) crc = (crc & 1u) ? (crc >> 1) ^ 0xEDB88320u : (crc >> 1);
  }
  return crc;
}

bool unicoreCrcOk(const char* line) {
  if (!line || line[0] != '#') return false;
  size_t n = trimmedLen(line);
  if (n < 10 || line[n - 9] != '*') return false;
  uint32_t want = 0;
  for (size_t i = n - 8; i < n; i++) {
    int v = hexVal(line[i]);
    if (v < 0) return false;
    want = (want << 4) | static_cast<uint32_t>(v);
  }
  return unicoreCrc32(line + 1, n - 10) == want;
}

bool splitFields(const char* line, Fields& out) {
  out.n = 0;
  out.semicolon = -1;
  if (!line || (line[0] != '$' && line[0] != '#')) return false;
  const bool unicore = line[0] == '#';
  size_t len = 0;
  const char* p = line + 1;
  while (p[len] && p[len] != '*' && p[len] != '\r' && p[len] != '\n') len++;
  if (len >= sizeof(out.buf)) return false;
  memcpy(out.buf, p, len);
  out.buf[len] = '\0';

  char* s = out.buf;
  out.f[out.n++] = s;
  for (char* c = s; *c; c++) {
    bool sep = (*c == ',') || (unicore && *c == ';' && out.semicolon < 0);
    if (!sep) continue;
    if (*c == ';') out.semicolon = out.n;
    *c = '\0';
    if (out.n >= kMaxFields) return false;
    out.f[out.n++] = c + 1;
  }
  return true;
}

bool isNmea(const Fields& f, const char* formatter) {
  const char* a = f[0];
  return strlen(a) == 2 + strlen(formatter) && strcmp(a + 2, formatter) == 0;
}

bool parseDouble(const char* s, double* out) {
  if (!s || !*s) return false;
  char* end = nullptr;
  double v = strtod(s, &end);
  if (end == s || *end != '\0') return false;
  *out = v;
  return true;
}

bool parseInt(const char* s, int* out) {
  if (!s || !*s) return false;
  char* end = nullptr;
  long v = strtol(s, &end, 10);
  if (end == s || *end != '\0') return false;
  *out = static_cast<int>(v);
  return true;
}

bool parseHhmmss(const char* s, uint32_t* ms_of_day) {
  if (!s || strlen(s) < 6) return false;
  for (int i = 0; i < 6; i++)
    if (s[i] < '0' || s[i] > '9') return false;
  int hh = (s[0] - '0') * 10 + (s[1] - '0');
  int mm = (s[2] - '0') * 10 + (s[3] - '0');
  double ss = 0;
  if (!parseDouble(s + 4, &ss)) return false;
  if (hh > 23 || mm > 59 || ss < 0 || ss >= 61) return false;
  *ms_of_day = static_cast<uint32_t>(hh) * 3600000u + static_cast<uint32_t>(mm) * 60000u +
               static_cast<uint32_t>(ss * 1000.0 + 0.5);
  return true;
}

bool parseLatLon(const char* value, const char* hemi, double* deg) {
  double v;
  if (!parseDouble(value, &v) || !hemi || !*hemi) return false;
  int whole = static_cast<int>(v / 100.0);
  double d = whole + (v - whole * 100.0) / 60.0;
  switch (hemi[0]) {
    case 'N': case 'E': break;
    case 'S': case 'W': d = -d; break;
    default: return false;
  }
  *deg = d;
  return true;
}

const char* LineAssembler::feed(char c) {
  if (c == '$' || c == '#') {  // start of a sentence; drop any partial one
    buf_[0] = c;
    len_ = 1;
    active_ = true;
    return nullptr;
  }
  if (!active_) return nullptr;
  if (c == '\r' || c == '\n') {
    active_ = false;
    buf_[len_] = '\0';
    bool ok = (buf_[0] == '$') ? nmeaChecksumOk(buf_) : unicoreCrcOk(buf_);
    if (ok) {
      good_++;
      return buf_;
    }
    bad_++;
    return nullptr;
  }
  if (len_ + 1 >= sizeof(buf_)) {
    active_ = false;
    overflow_++;
    return nullptr;
  }
  buf_[len_++] = c;
  return nullptr;
}

}  // namespace gnss
