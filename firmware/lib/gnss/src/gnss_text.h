// Sentence framing, checksums and field helpers shared by both receivers.
//
// Covers NMEA 0183 sentences ("$...*HH", 8-bit XOR checksum) and Unicore
// ASCII logs ("#...*hhhhhhhh", 32-bit CRC). Pure C++, host-testable.
#pragma once

#include <stddef.h>
#include <stdint.h>

namespace gnss {

constexpr size_t kMaxLine = 300;
constexpr int kMaxFields = 48;

// 8-bit XOR of `n` bytes (NMEA checksum).
uint8_t nmeaChecksum(const char* data, size_t n);

// True if `line` is "$<body>*HH" (optionally followed by CR/LF) with a matching checksum.
bool nmeaChecksumOk(const char* line);

// Writes "$<body>*HH\r\n" into `out`. Returns the length, or 0 if it doesn't fit.
size_t buildNmea(char* out, size_t cap, const char* body);

// Unicore 32-bit CRC (reflected 0xEDB88320, initial value 0, no final XOR),
// per the N4 commands reference, Appendix 1.
uint32_t unicoreCrc32(const char* data, size_t n);

// True if `line` is "#<body>*hhhhhhhh" with a matching CRC over <body>.
bool unicoreCrcOk(const char* line);

// A sentence split into fields. Field 0 is the address ("GNGGA", "PQTMTAR",
// "UNIHEADINGA", "command"), without the leading '$' or '#'.
struct Fields {
  char buf[kMaxLine];
  const char* f[kMaxFields];
  int n = 0;
  int semicolon = -1;  // Unicore: index of the first field after ';', else -1

  const char* operator[](int i) const { return (i >= 0 && i < n) ? f[i] : ""; }
};

// Splits a checksum-verified sentence at ',' (and at the first ';' for Unicore
// logs). Stops at '*'. Returns false if the line is malformed or too long.
bool splitFields(const char* line, Fields& out);

// True if field 0 is a standard NMEA sentence with this formatter, any
// two-letter talker ("GNGGA", "GPGGA" both match "GGA").
bool isNmea(const Fields& f, const char* formatter);

// Number parsing. Empty fields return false and leave *out alone.
bool parseDouble(const char* s, double* out);
bool parseInt(const char* s, int* out);

// "hhmmss.sss" -> milliseconds since UTC midnight.
bool parseHhmmss(const char* s, uint32_t* ms_of_day);

// "ddmm.mmmm"/"dddmm.mmmm" plus hemisphere -> signed decimal degrees.
bool parseLatLon(const char* value, const char* hemi, double* deg);

// Assembles bytes into complete, verified lines. Resyncs on '$' or '#'.
class LineAssembler {
 public:
  // Feed one byte. Returns the finished line (NUL-terminated, no CR/LF) when
  // `c` completes a valid sentence, else nullptr. The pointer is valid until
  // the next call.
  const char* feed(char c);

  uint32_t goodLines() const { return good_; }
  uint32_t badChecksums() const { return bad_; }
  uint32_t overflows() const { return overflow_; }

 private:
  char buf_[kMaxLine];
  size_t len_ = 0;
  bool active_ = false;
  uint32_t good_ = 0, bad_ = 0, overflow_ = 0;
};

}  // namespace gnss
