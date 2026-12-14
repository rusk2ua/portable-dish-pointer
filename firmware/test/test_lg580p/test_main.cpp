// Host tests for the Quectel LG580P driver.
#include <unity.h>

#include <math.h>
#include <stdio.h>
#include <string.h>
#include <string>

#include "lg580p.h"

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

static const char* kTarExample =  // protocol spec 2.3.42 example
    "$PQTMTAR,1,165034.000,4,,0.860,1.124780,1.254125,50.968541,0.254125,0.125485,0.012547,21*52\r\n";

static void test_parse_pqtmtar_spec_example() {
  Fields f;
  TEST_ASSERT_TRUE(splitFields(kTarExample, f));
  PqtmTar t;
  TEST_ASSERT_TRUE(parsePqtmTar(f, t));
  TEST_ASSERT_EQUAL(1, t.msg_ver);
  TEST_ASSERT_EQUAL(4, t.quality);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.860, t.length_m);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 1.124780, t.pitch_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 1.254125, t.roll_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 50.968541, t.heading_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.012547, t.acc_heading_deg);
  TEST_ASSERT_EQUAL(21, t.used_sv);
  TEST_ASSERT_EQUAL_UINT32(16u * 3600000u + 50u * 60000u + 34000u, t.utc_ms_of_day);
}

static void test_tar_quality_mapping() {
  TEST_ASSERT_EQUAL(HeadingQuality::Fixed, tarQuality(4));
  TEST_ASSERT_EQUAL(HeadingQuality::Float, tarQuality(5));
  TEST_ASSERT_EQUAL(HeadingQuality::None, tarQuality(0));
  TEST_ASSERT_EQUAL(HeadingQuality::Other, tarQuality(1));
}

static void test_ack_matching() {
  Fields f;
  splitFields("$PQTMCFGFIXRATE,OK*27", f);
  TEST_ASSERT_EQUAL(Ack::Ok, lg580pAck(f, "PQTMCFGFIXRATE,W,50"));
  TEST_ASSERT_EQUAL(Ack::None, lg580pAck(f, "PQTMCFGBLD,W,0.000"));
  splitFields("$PQTMCFGFIXRATE,ERROR,1*66", f);
  int code = 0;
  TEST_ASSERT_EQUAL(Ack::Error, lg580pAck(f, "PQTMCFGFIXRATE,W,50", &code));
  TEST_ASSERT_EQUAL(1, code);
  splitFields("$PQTMSAVEPAR,OK*72", f);
  TEST_ASSERT_EQUAL(Ack::Ok, lg580pAck(f, "PQTMSAVEPAR"));
  // A data sentence that merely starts with the same letters isn't an ack.
  splitFields(kTarExample, f);
  TEST_ASSERT_EQUAL(Ack::None, lg580pAck(f, "PQTMTA"));
}

static void test_config_commands_for_20hz_and_baseline() {
  Settings s;
  s.rate_hz = 20;
  s.baseline_m = 0.912f;
  CommandSequencer q;
  lg580pBuildConfig(s, q);
  TEST_ASSERT_EQUAL_STRING("PQTMCFGFIXRATE,W,50", q.command(0));
  TEST_ASSERT_EQUAL_STRING("PQTMCFGBLD,W,0.912", q.command(1));
  TEST_ASSERT_EQUAL_STRING("PQTMCFGMSGRATE,W,PQTMTAR,1,1", q.command(2));
  TEST_ASSERT_EQUAL_STRING("PQTMCFGMSGRATE,W,GGA,20", q.command(3));
  TEST_ASSERT_EQUAL_STRING("PQTMCFGMSGRATE,W,RMC,20", q.command(4));
  TEST_ASSERT_EQUAL(11, q.count());
  s.save_to_nvm = true;
  s.baseline_m = 7.0f;  // out of the [0, 5] m range -> auto
  s.rate_hz = 50;       // clamped to 20 Hz
  CommandSequencer q2;
  lg580pBuildConfig(s, q2);
  TEST_ASSERT_EQUAL_STRING("PQTMCFGFIXRATE,W,50", q2.command(0));
  TEST_ASSERT_EQUAL_STRING("PQTMCFGBLD,W,0.000", q2.command(1));
  TEST_ASSERT_EQUAL_STRING("PQTMSAVEPAR", q2.command(q2.count() - 1));
}

static void test_receiver_runs_config_then_reports_heading() {
  Capture out;
  Lg580pReceiver r(out);
  Settings s;
  r.begin(s, 0);
  TEST_ASSERT_EQUAL_STRING("$PQTMCFGFIXRATE,W,50*5D\r\n", out.data.c_str());
  out.data.clear();
  feedStr(r, "$PQTMCFGFIXRATE,OK*27\r\n", 5);
  TEST_ASSERT_EQUAL_STRING("$PQTMCFGBLD,W,0.000*69\r\n", out.data.c_str());
  // Ack every remaining command the way the module does: "$<name>,OK*hh".
  for (int guard = 0; guard < 20 && !r.config().done(); guard++) {
    char body[48];
    const char* cmd = r.config().current();
    size_t n = strcspn(cmd, ",");
    snprintf(body, sizeof body, "%.*s,OK", static_cast<int>(n), cmd);
    char line[64];
    buildNmea(line, sizeof line, body);
    feedStr(r, line, 6);
  }
  TEST_ASSERT_TRUE(r.config().done());
  TEST_ASSERT_EQUAL(0, r.config().failCount());

  feedStr(r, kTarExample, 100);
  const Heading& h = r.heading();
  TEST_ASSERT_TRUE(h.valid);
  TEST_ASSERT_EQUAL(HeadingQuality::Fixed, h.quality);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 50.968541, h.heading_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 1.124780, h.pitch_deg);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 0.860, h.baseline_m);
  TEST_ASSERT_EQUAL(21, h.sats);
  TEST_ASSERT_EQUAL_UINT32(100, h.rx_ms);
  TEST_ASSERT_EQUAL(1, r.headingCount());

  // While PQTMTAR is fresh, HDT doesn't override it.
  feedStr(r, "$GNHDT,15.621,T*1A\r\n", 200);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 50.968541, r.heading().heading_deg);
  // After PQTMTAR stops for over a second, HDT is used (quality unknown).
  feedStr(r, "$GNHDT,15.621,T*1A\r\n", 1200);
  TEST_ASSERT_DOUBLE_WITHIN(1e-9, 15.621, r.heading().heading_deg);
  TEST_ASSERT_EQUAL(HeadingQuality::Other, r.heading().quality);
}

static void test_tar_without_heading_is_invalid() {
  Capture out;
  Lg580pReceiver r(out);
  // Quality 0, empty angles. Checksum computed for this line.
  Fields f;
  splitFields("$PQTMTAR,1,165034.000,0,,,,,,,,,0*00", f);
  PqtmTar t;
  TEST_ASSERT_TRUE(parsePqtmTar(f, t));
  TEST_ASSERT_FALSE(t.has_heading);
  TEST_ASSERT_FALSE(t.has_acc);
}

static void test_receiver_position_from_gga_rmc() {
  Capture out;
  Lg580pReceiver r(out);
  feedStr(r, "$GNGGA,120000.000,4237.12345,N,07737.54321,W,4,24,0.6,300.0,M,-34.0,M,1.0,0000*56\r\n", 10);
  feedStr(r, "$GNRMC,120000.000,A,4237.12345,N,07737.54321,W,0.0,0.0,141226,,,R,V*0C\r\n", 11);
  TEST_ASSERT_TRUE(r.position().valid);
  TEST_ASSERT_EQUAL(2026, r.position().year);
  TEST_ASSERT_EQUAL(0, r.headingCount());
}

static void test_heading_rate_measurement() {
  Capture out;
  Lg580pReceiver r(out);
  Settings s;
  r.begin(s, 0);
  for (uint32_t t = 0; t < 1000; t += 50) feedStr(r, kTarExample, t);  // 20 per second
  r.poll(1000);
  TEST_ASSERT_FLOAT_WITHIN(0.01f, 20.0f, r.headingRateHz());
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_parse_pqtmtar_spec_example);
  RUN_TEST(test_tar_quality_mapping);
  RUN_TEST(test_ack_matching);
  RUN_TEST(test_config_commands_for_20hz_and_baseline);
  RUN_TEST(test_receiver_runs_config_then_reports_heading);
  RUN_TEST(test_tar_without_heading_is_invalid);
  RUN_TEST(test_receiver_position_from_gga_rmc);
  RUN_TEST(test_heading_rate_measurement);
  return UNITY_END();
}
