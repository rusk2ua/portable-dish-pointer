// Host tests for the config command sequencer.
#include <unity.h>

#include "command_sequencer.h"

using namespace gnss;

void setUp() {}
void tearDown() {}

static void test_sends_in_order_and_waits_for_ack() {
  CommandSequencer s;
  s.add("A");
  s.add("B");
  s.start(0);
  TEST_ASSERT_EQUAL_STRING("A", s.pollTx(0));
  TEST_ASSERT_NULL(s.pollTx(10));  // waiting, not resent
  s.onAck(Ack::Ok);
  TEST_ASSERT_EQUAL_STRING("B", s.pollTx(20));
  s.onAck(Ack::Ok);
  TEST_ASSERT_TRUE(s.done());
  TEST_ASSERT_EQUAL(2, s.okCount());
  TEST_ASSERT_EQUAL(-1, s.firstFailure());
}

static void test_retries_then_moves_on() {
  CommandSequencer s;
  s.timeout_ms = 100;
  s.max_tries = 3;
  s.add("A");
  s.add("B");
  s.start(0);
  TEST_ASSERT_EQUAL_STRING("A", s.pollTx(0));
  TEST_ASSERT_NULL(s.pollTx(99));
  TEST_ASSERT_EQUAL_STRING("A", s.pollTx(100));  // try 2
  TEST_ASSERT_EQUAL_STRING("A", s.pollTx(200));  // try 3
  TEST_ASSERT_EQUAL_STRING("B", s.pollTx(300));  // gave up on A
  s.onAck(Ack::Ok);
  TEST_ASSERT_TRUE(s.done());
  TEST_ASSERT_EQUAL(1, s.okCount());
  TEST_ASSERT_EQUAL(1, s.failCount());
  TEST_ASSERT_EQUAL(0, s.firstFailure());
}

static void test_error_ack_counts_as_failure() {
  CommandSequencer s;
  s.add("A");
  s.start(0);
  s.pollTx(0);
  s.onAck(Ack::Error);
  TEST_ASSERT_TRUE(s.done());
  TEST_ASSERT_EQUAL(1, s.failCount());
}

static void test_ack_ignored_when_not_waiting_and_limits() {
  CommandSequencer s;
  s.onAck(Ack::Ok);  // idle: no effect
  TEST_ASSERT_FALSE(s.done());
  for (int i = 0; i < CommandSequencer::kMaxCommands; i++) TEST_ASSERT_TRUE(s.add("X"));
  TEST_ASSERT_FALSE(s.add("overflow"));
  CommandSequencer e;
  e.start(0);
  TEST_ASSERT_TRUE(e.done());  // empty list finishes at once
}

static void test_timeout_survives_millis_wrap() {
  CommandSequencer s;
  s.timeout_ms = 100;
  s.add("A");
  s.start(0xFFFFFFF0u);
  TEST_ASSERT_EQUAL_STRING("A", s.pollTx(0xFFFFFFF0u));
  TEST_ASSERT_NULL(s.pollTx(0x20u));               // 48 ms later, across the wrap
  TEST_ASSERT_EQUAL_STRING("A", s.pollTx(0x60u));  // 112 ms later: retry
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_sends_in_order_and_waits_for_ack);
  RUN_TEST(test_retries_then_moves_on);
  RUN_TEST(test_error_ack_counts_as_failure);
  RUN_TEST(test_ack_ignored_when_not_waiting_and_limits);
  RUN_TEST(test_timeout_survives_millis_wrap);
  return UNITY_END();
}
