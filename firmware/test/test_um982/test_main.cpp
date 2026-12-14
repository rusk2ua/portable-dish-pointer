// Host tests for the Unicore UM982 driver.
#include <unity.h>

#include <stdio.h>
#include <string.h>
#include <string>

#include "um982.h"

using namespace gnss;

void setUp() {}
void tearDown() {}

struct Capture : Output {
  std::string data;
  void write(const char* d, size_t n) override { data.append(d, n); }
};

static void feedStr(Receiver& r, const char* s, uint32_t now) {
  for (; *s; s++) r.feed(*s, now);
}

// Reference book 7.3.46 example (no solution yet).
static const char* kBookExample =
    "#UNIHEADINGA,97,GPS,FINE,2190,365174000,0,0,18,12;INSUFFICIENT_OBS,NONE,0.0000,0.0000,"
    "0.0000,0.0000,0.0000,0.0000,\"\",0,0,0,0,0,00,0,0*ee072604\r\n";
// Same layout with a fixed solution; CRC computed with the reference book's algorithm.
static const char* kFixed =
    "#UNIHEADINGA,89,GPS,FINE,2345,320415000,0,0,18,15;SOL_COMPUTED,NARROW_INT,0.9120,123.4567,"
    "-1.2345,0.0000,0.1100,0.2200,\"\",30,28,28,25,0,03,0,33*b3d1a46f\r\n";
static const char* kFloat =
    "#UNIHEADINGA,89,GPS,FINE,2345,320415000,0,0,18,15;SOL_COMPUTED,NARROW_FLOAT,0.9310,359.9000,"
    "0.5000,0.0000,1.5000,2.0000,\"\",30,20,28,25,0,03,0,33*a77a4d80\r\n";

static void test_parse_book_example() {
  Fields f;
  TEST_ASSERT_TRUE(splitFields(kBookExample, f));
  UniHeading u;
  TEST_ASSERT_TRUE(parseUniHeading(f, u));
  TEST_ASSERT_EQUAL_STRING("INSUFFICIENT_OBS", u.sol_stat);
  TEST_ASSERT_EQUAL_STRING("NONE", u.pos_type);
  TEST_ASSERT_EQUAL(2190, u.hdr.week);
  TEST_ASSERT_EQUAL_UINT32(365174000u, u.hdr.ms_of_week);
  TEST_ASSERT_EQUAL(18, u.hdr.leap_s);
  TEST_ASSERT_EQUAL(12, u.hdr.output_delay_ms);
  TEST_ASSERT_EQUAL_STRING("FINE", u.hdr.time_status);
}

static void test_parse_fixed_solution() {
  Fields f;
  splitFields(kFixed, f);
  UniHeading u;
  TEST_ASSERT_TRUE(parseUniHeading(f, u));
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.912, u.length_m);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 123.4567, u.heading_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, -1.2345, u.pitch_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.11, u.heading_sd_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.22, u.pitch_sd_deg);
  TEST_ASSERT_EQUAL(30, u.svs_tracked);
  TEST_ASSERT_EQUAL(28, u.svs_used);
}

static void test_pos_type_quality() {
  TEST_ASSERT_EQUAL(HeadingQuality::Fixed, unicorePosTypeQuality("NARROW_INT"));
  TEST_ASSERT_EQUAL(HeadingQuality::Fixed, unicorePosTypeQuality("L1_INT"));
  TEST_ASSERT_EQUAL(HeadingQuality::Float, unicorePosTypeQuality("NARROW_FLOAT"));
  TEST_ASSERT_EQUAL(HeadingQuality::None, unicorePosTypeQuality("NONE"));
  TEST_ASSERT_EQUAL(HeadingQuality::Other, unicorePosTypeQuality("SINGLE"));
}

static void test_gps_to_utc() {
  // 320415000 ms into the week = day 3, 17:00:15 GPST; minus 18 s = 16:59:57 UTC.
  TEST_ASSERT_EQUAL_UINT32(16u * 3600000u + 59u * 60000u + 57000u, gpsToUtcMsOfDay(320415000u, 18));
  // First seconds of the GPS week land in the previous UTC day.
  TEST_ASSERT_EQUAL_UINT32(86400000u - 8000u, gpsToUtcMsOfDay(10000u, 18));
}

static void test_ack_matching() {
  Fields f;
  splitFields("$command,UNIHEADINGA 0.05,response: OK*1A", f);
  TEST_ASSERT_EQUAL(Ack::Ok, unicoreAck(f, "UNIHEADINGA 0.05"));
  TEST_ASSERT_EQUAL(Ack::None, unicoreAck(f, "GPGGA 1"));
  // Regression: a prefix isn't a match ("GPGGA 1" must not take the ack for "GPGGA 10").
  splitFields("$command,GPGGA 10,response: OK*00", f);
  TEST_ASSERT_EQUAL(Ack::None, unicoreAck(f, "GPGGA 1"));
  TEST_ASSERT_EQUAL(Ack::Ok, unicoreAck(f, "gpgga 10"));
  splitFields("$command,GPGGA 1,response: PARSING FAILD NO MATCHING FUNC GPGGAX*0D", f);
  TEST_ASSERT_EQUAL(Ack::Error, unicoreAck(f, "GPGGA 1"));
  splitFields("$GNGGA,120000.000,4237.12345,N,07737.54321,W,4,24,0.6,300.0,M,-34.0,M,1.0,0000*56", f);
  TEST_ASSERT_EQUAL(Ack::None, unicoreAck(f, "GPGGA 1"));
}

static void test_config_commands() {
  Settings s;
  CommandSequencer q;
  um982BuildConfig(s, q);
  TEST_ASSERT_EQUAL(5, q.count());
  TEST_ASSERT_EQUAL_STRING("UNLOG", q.command(0));
  TEST_ASSERT_EQUAL_STRING("CONFIG HEADING FIXLENGTH", q.command(1));
  TEST_ASSERT_EQUAL_STRING("GPGGA 1", q.command(2));
  TEST_ASSERT_EQUAL_STRING("GPRMC 1", q.command(3));
  TEST_ASSERT_EQUAL_STRING("UNIHEADINGA 0.05", q.command(4));

  s.baseline_m = 0.912f;
  s.baseline_tol_m = 0.03f;
  s.rate_hz = 10;
  s.save_to_nvm = true;
  CommandSequencer q2;
  um982BuildConfig(s, q2);
  TEST_ASSERT_EQUAL_STRING("CONFIG HEADING LENGTH 91 3", q2.command(2));
  TEST_ASSERT_EQUAL_STRING("UNIHEADINGA 0.10", q2.command(5));
  TEST_ASSERT_EQUAL_STRING("SAVECONFIG", q2.command(6));
}

static void test_receiver_flow() {
  Capture out;
  Um982Receiver r(out);
  Settings s;
  r.begin(s, 0);
  TEST_ASSERT_EQUAL_STRING("UNLOG\r\n", out.data.c_str());
  for (int guard = 0; guard < 10 && !r.config().done(); guard++) {
    char body[96], line[112];
    snprintf(body, sizeof body, "command,%s,response: OK", r.config().current());
    buildNmea(line, sizeof line, body);
    feedStr(r, line, 5);
  }
  TEST_ASSERT_TRUE(r.config().done());
  TEST_ASSERT_EQUAL(0, r.config().failCount());
  TEST_ASSERT_TRUE(out.data.find("UNIHEADINGA 0.05\r\n") != std::string::npos);

  feedStr(r, kBookExample, 50);
  TEST_ASSERT_FALSE(r.heading().valid);
  TEST_ASSERT_EQUAL(HeadingQuality::None, r.heading().quality);

  feedStr(r, kFixed, 100);
  const Heading& h = r.heading();
  TEST_ASSERT_TRUE(h.valid);
  TEST_ASSERT_EQUAL(HeadingQuality::Fixed, h.quality);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 123.4567, h.heading_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.912, h.baseline_m);
  TEST_ASSERT_EQUAL(15, h.output_delay_ms);
  TEST_ASSERT_EQUAL(28, h.sats);
  TEST_ASSERT_TRUE(h.has_time);
  TEST_ASSERT_EQUAL(2, r.headingCount());

  feedStr(r, kFloat, 150);
  TEST_ASSERT_EQUAL(HeadingQuality::Float, r.heading().quality);

  // A corrupted log (one digit changed) is dropped by the CRC check.
  std::string bad(kFixed);
  bad[bad.find("123.4567")] = '9';
  feedStr(r, bad.c_str(), 200);
  TEST_ASSERT_EQUAL(HeadingQuality::Float, r.heading().quality);
  TEST_ASSERT_EQUAL(1, r.lines().badChecksums());
}

static void test_factory_selects_driver() {
  Capture out;
  Receiver* um = makeReceiver(ReceiverType::UM982, out);
  Receiver* lg = makeReceiver(ReceiverType::LG580P, out);
  TEST_ASSERT_EQUAL_STRING("UM982", um->name());
  TEST_ASSERT_EQUAL_STRING("LG580P", lg->name());
  TEST_ASSERT_EQUAL_UINT32(115200, um->defaultBaud());
  TEST_ASSERT_EQUAL_UINT32(460800, lg->defaultBaud());
  delete um;
  delete lg;
}

// Regression: each call gets its own driver bound to the Output it was given.
static void test_factory_binds_each_output() {
  Capture a, b;
  Receiver* ra = makeReceiver(ReceiverType::UM982, a);
  Receiver* rb = makeReceiver(ReceiverType::UM982, b);
  TEST_ASSERT_TRUE(ra != rb);
  Settings s;
  rb->begin(s, 0);
  TEST_ASSERT_EQUAL_STRING("", a.data.c_str());
  TEST_ASSERT_EQUAL_STRING("UNLOG\r\n", b.data.c_str());
  delete ra;
  delete rb;
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_parse_book_example);
  RUN_TEST(test_parse_fixed_solution);
  RUN_TEST(test_pos_type_quality);
  RUN_TEST(test_gps_to_utc);
  RUN_TEST(test_ack_matching);
  RUN_TEST(test_config_commands);
  RUN_TEST(test_receiver_flow);
  RUN_TEST(test_factory_selects_driver);
  RUN_TEST(test_factory_binds_each_output);
  return UNITY_END();
}
