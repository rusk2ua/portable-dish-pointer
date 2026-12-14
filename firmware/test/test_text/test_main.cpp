// Host tests for framing, checksums and standard NMEA parsing.
// Run: pio test -e native
#include <unity.h>

#include <string.h>

#include "gnss_text.h"
#include "nmea_std.h"

using namespace gnss;

void setUp() {}
void tearDown() {}

// Feed a whole string; return the last completed line (copied) or "".
static const char* feedAll(LineAssembler& la, const char* s) {
  static char last[kMaxLine];
  last[0] = '\0';
  for (; *s; s++) {
    const char* l = la.feed(*s);
    if (l) strcpy(last, l);
  }
  return last;
}

static void test_nmea_checksum_examples_from_quectel_spec() {
  TEST_ASSERT_TRUE(nmeaChecksumOk("$GNHDT,15.621,T*1A"));
  TEST_ASSERT_TRUE(nmeaChecksumOk("$GNTHS,15.621,A*18\r\n"));
  TEST_ASSERT_TRUE(nmeaChecksumOk("$PQTMCFGBLD,OK*38"));
  TEST_ASSERT_FALSE(nmeaChecksumOk("$GNHDT,15.622,T*1A"));
  TEST_ASSERT_FALSE(nmeaChecksumOk("$GNHDT,15.621,T*1"));
  TEST_ASSERT_FALSE(nmeaChecksumOk("GNHDT,15.621,T*1A"));
}

static void test_build_nmea_matches_spec_examples() {
  char out[64];
  TEST_ASSERT_EQUAL(24, buildNmea(out, sizeof out, "PQTMCFGBLD,W,1.000"));
  TEST_ASSERT_EQUAL_STRING("$PQTMCFGBLD,W,1.000*68\r\n", out);
  buildNmea(out, sizeof out, "PQTMSAVEPAR");
  TEST_ASSERT_EQUAL_STRING("$PQTMSAVEPAR*5A\r\n", out);
  buildNmea(out, sizeof out, "PQTMCFGFIXRATE,W,1000");
  TEST_ASSERT_EQUAL_STRING("$PQTMCFGFIXRATE,W,1000*59\r\n", out);
  TEST_ASSERT_EQUAL(0, buildNmea(out, 8, "PQTMSAVEPAR"));  // doesn't fit
}

static void test_unicore_crc_matches_reference_book_example() {
  // UNIHEADING example from the N4 reference book, 7.3.46 (line wrap removed).
  const char* line =
      "#UNIHEADINGA,97,GPS,FINE,2190,365174000,0,0,18,12;INSUFFICIENT_OBS,NONE,0.0000,0.0000,"
      "0.0000,0.0000,0.0000,0.0000,\"\",0,0,0,0,0,00,0,0*ee072604";
  TEST_ASSERT_TRUE(unicoreCrcOk(line));
  TEST_ASSERT_FALSE(unicoreCrcOk(
      "#UNIHEADINGA,97,GPS,FINE,2190,365174000,0,0,18,12;INSUFFICIENT_OBS,NONE,0.0000,0.0000,"
      "0.0000,0.0000,0.0000,0.0000,\"\",0,0,0,0,0,00,0,1*ee072604"));
}

static void test_split_fields_nmea_and_unicore() {
  Fields f;
  TEST_ASSERT_TRUE(splitFields("$GNHDT,15.621,T*1A", f));
  TEST_ASSERT_EQUAL(3, f.n);
  TEST_ASSERT_EQUAL_STRING("GNHDT", f[0]);
  TEST_ASSERT_EQUAL_STRING("T", f[2]);
  TEST_ASSERT_EQUAL_STRING("", f[9]);  // out of range is empty, not a crash
  TEST_ASSERT_EQUAL(-1, f.semicolon);

  TEST_ASSERT_TRUE(splitFields("#NAME,1,2;A,B*00000000", f));
  TEST_ASSERT_EQUAL(5, f.n);
  TEST_ASSERT_EQUAL(3, f.semicolon);
  TEST_ASSERT_EQUAL_STRING("A", f[3]);
}

static void test_line_assembler_resyncs_and_counts() {
  LineAssembler la;
  // Garbage, a truncated sentence, then a good one.
  TEST_ASSERT_EQUAL_STRING("$GNHDT,15.621,T*1A", feedAll(la, "xx\x01$GNHDT,1$GNHDT,15.621,T*1A\r\n"));
  TEST_ASSERT_EQUAL(1, la.goodLines());
  feedAll(la, "$GNHDT,15.621,T*1B\r\n");
  TEST_ASSERT_EQUAL(1, la.badChecksums());
  char longline[kMaxLine + 20];
  memset(longline, 'A', sizeof longline);
  longline[0] = '$';
  longline[sizeof longline - 1] = '\0';
  feedAll(la, longline);
  TEST_ASSERT_EQUAL(1, la.overflows());
}

static void test_parse_gga_spec_example() {
  Fields f;
  splitFields("$GNGGA,025159.000,3149.29993210,N,11706.91264104,E,1,16,1.26,97.250,M,-4.945,M,,*5A", f);
  Gga g;
  TEST_ASSERT_TRUE(parseGga(f, g));
  TEST_ASSERT_TRUE(g.has_pos);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 31.0 + 49.29993210 / 60.0, g.lat_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 117.0 + 6.91264104 / 60.0, g.lon_deg);
  TEST_ASSERT_EQUAL(1, g.quality);
  TEST_ASSERT_EQUAL(16, g.sats);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 97.25, g.alt_msl_m);
  TEST_ASSERT_EQUAL_UINT32(2 * 3600000u + 51 * 60000u + 59000u, g.utc_ms_of_day);
}

static void test_parse_gga_west_and_empty_fix() {
  Fields f;
  splitFields("$GNGGA,120000.000,4237.12345,N,07737.54321,W,4,24,0.6,300.0,M,-34.0,M,1.0,0000*56", f);
  Gga g;
  TEST_ASSERT_TRUE(parseGga(f, g));
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, -(77.0 + 37.54321 / 60.0), g.lon_deg);
  TEST_ASSERT_EQUAL(4, g.quality);

  splitFields("$GNGGA,,,,,,0,00,,,M,,M,,*00", f);  // no fix: checksum not checked here
  TEST_ASSERT_TRUE(parseGga(f, g));
  TEST_ASSERT_FALSE(g.has_pos);
  TEST_ASSERT_FALSE(g.has_time);
}

static void test_parse_rmc_date() {
  Fields f;
  splitFields("$GNRMC,025159.000,A,3149.29993210,N,11706.91264104,E,0.001,043.43,291123,,,A,V*33", f);
  Rmc r;
  TEST_ASSERT_TRUE(parseRmc(f, r));
  TEST_ASSERT_TRUE(r.data_valid);
  TEST_ASSERT_TRUE(r.has_date);
  TEST_ASSERT_EQUAL(2023, r.year);
  TEST_ASSERT_EQUAL(11, r.month);
  TEST_ASSERT_EQUAL(29, r.day);
  TEST_ASSERT_EQUAL('A', r.mode);
}

static void test_update_position_merges_gga_and_rmc() {
  Position p;
  Fields f;
  splitFields("$GNGGA,120000.000,4237.12345,N,07737.54321,W,4,24,0.6,300.0,M,-34.0,M,1.0,0000*56", f);
  TEST_ASSERT_TRUE(updatePosition(f, 1000, p));
  splitFields("$GNRMC,120000.000,A,4237.12345,N,07737.54321,W,0.0,0.0,141226,,,R,V*0C", f);
  TEST_ASSERT_TRUE(updatePosition(f, 1001, p));
  TEST_ASSERT_TRUE(p.valid);
  TEST_ASSERT_TRUE(p.has_date);
  TEST_ASSERT_EQUAL(2026, p.year);
  TEST_ASSERT_EQUAL(12, p.month);
  TEST_ASSERT_EQUAL(14, p.day);
  TEST_ASSERT_EQUAL_UINT32(12u * 3600000u, p.utc_ms_of_day);
  splitFields("$GNHDT,15.621,T*1A", f);
  TEST_ASSERT_FALSE(updatePosition(f, 1002, p));
}

// Regression: RMC alone gives a position (before the first GGA), and a
// void RMC ('V') clears it.
static void test_update_position_from_rmc_alone() {
  Position p;
  Fields f;
  splitFields("$GNRMC,120000.000,A,4237.12345,N,07737.54321,W,0.0,0.0,141226,,,R,V*0C", f);
  TEST_ASSERT_TRUE(updatePosition(f, 5, p));
  TEST_ASSERT_TRUE(p.valid);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 42.0 + 37.12345 / 60.0, p.lat_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, -(77.0 + 37.54321 / 60.0), p.lon_deg);
  splitFields("$GNRMC,120001.000,V,,,,,,,141226,,,N,V*00", f);
  TEST_ASSERT_TRUE(updatePosition(f, 6, p));
  TEST_ASSERT_FALSE(p.valid);
}

static void test_parse_hdt_ths() {
  Fields f;
  Hdt h;
  Ths t;
  splitFields("$GNHDT,15.621,T*1A", f);
  TEST_ASSERT_TRUE(parseHdt(f, h));
  TEST_ASSERT_TRUE(h.valid);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 15.621, h.heading_deg);
  splitFields("$GNHDT,,T*00", f);
  TEST_ASSERT_TRUE(parseHdt(f, h));
  TEST_ASSERT_FALSE(h.valid);
  splitFields("$GNTHS,15.621,A*18", f);
  TEST_ASSERT_TRUE(parseThs(f, t));
  TEST_ASSERT_TRUE(t.valid);
  splitFields("$GNTHS,15.621,V*00", f);
  TEST_ASSERT_TRUE(parseThs(f, t));
  TEST_ASSERT_FALSE(t.valid);
  TEST_ASSERT_FALSE(parseThs(f, t) && isNmea(f, "HDT"));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_nmea_checksum_examples_from_quectel_spec);
  RUN_TEST(test_build_nmea_matches_spec_examples);
  RUN_TEST(test_unicore_crc_matches_reference_book_example);
  RUN_TEST(test_split_fields_nmea_and_unicore);
  RUN_TEST(test_line_assembler_resyncs_and_counts);
  RUN_TEST(test_parse_gga_spec_example);
  RUN_TEST(test_parse_gga_west_and_empty_fix);
  RUN_TEST(test_parse_rmc_date);
  RUN_TEST(test_update_position_merges_gga_and_rmc);
  RUN_TEST(test_update_position_from_rmc_alone);
  RUN_TEST(test_parse_hdt_ths);
  return UNITY_END();
}
