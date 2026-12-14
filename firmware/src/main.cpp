// Portable dish pointer: GNSS heading bench app for the M5Stack CoreS3 SE.
//
// Phase 1 scope: bring up the selected dual-antenna heading receiver,
// configure it, and show heading, quality, baseline, rate and position on
// the screen. Fusion with the BNO085 and the elevation sensor come later.
#include <Arduino.h>
#include <M5Unified.h>

#include "config.h"
#include "gnss_receiver.h"

namespace {

class UartOutput : public gnss::Output {
 public:
  explicit UartOutput(HardwareSerial& s) : s_(s) {}
  void write(const char* d, size_t n) override { s_.write(reinterpret_cast<const uint8_t*>(d), n); }

 private:
  HardwareSerial& s_;
};

HardwareSerial& gnssUart = Serial1;
UartOutput gnssOut(gnssUart);
gnss::Receiver* rx = nullptr;
M5Canvas canvas(&M5.Display);

volatile uint32_t ppsCount = 0;
volatile uint32_t ppsLastMs = 0;

void IRAM_ATTR onPps() {
  ppsCount++;
  ppsLastMs = millis();
}

void echoLine(const char* line, void*) { Serial.println(line); }

void formatUtc(char* out, size_t cap, uint32_t ms) {
  uint32_t s = ms / 1000;
  snprintf(out, cap, "%02lu:%02lu:%02lu", (unsigned long)(s / 3600), (unsigned long)(s / 60 % 60),
           (unsigned long)(s % 60));
}

void draw(uint32_t now) {
  const gnss::Heading& h = rx->heading();
  const gnss::Position& p = rx->position();
  const gnss::CommandSequencer& cfg = rx->config();
  const bool fresh = h.valid && (now - h.rx_ms) < 1000;
  char buf[64];

  canvas.fillScreen(TFT_BLACK);
  canvas.setTextDatum(top_left);
  canvas.setFont(&fonts::FreeSansBold9pt7b);
  canvas.setTextColor(TFT_WHITE);

  // Line 1: receiver and config status.
  if (!cfg.done())
    snprintf(buf, sizeof buf, "%s  config %d/%d", rx->name(), cfg.index() + 1, cfg.count());
  else if (cfg.failCount() == 0)
    snprintf(buf, sizeof buf, "%s  config OK", rx->name());
  else
    snprintf(buf, sizeof buf, "%s  config: %d failed", rx->name(), cfg.failCount());
  canvas.setTextColor(cfg.done() && cfg.failCount() ? TFT_ORANGE : TFT_WHITE);
  canvas.drawString(buf, 4, 2);

  // Big heading.
  uint16_t hdgColor = !fresh ? TFT_DARKGREY
                      : h.quality == gnss::HeadingQuality::Fixed ? TFT_GREEN
                      : h.quality == gnss::HeadingQuality::Float ? TFT_YELLOW
                                                                 : TFT_ORANGE;
  canvas.setTextColor(hdgColor);
  canvas.setFont(&fonts::Font7);
  canvas.setTextSize(1.4f);
  canvas.setTextDatum(top_center);
  if (h.valid)
    snprintf(buf, sizeof buf, "%05.1f", h.heading_deg);
  else
    snprintf(buf, sizeof buf, "---.-");
  canvas.drawString(buf, 160, 28);
  canvas.setTextSize(1.0f);

  // Detail lines.
  canvas.setFont(&fonts::FreeSans9pt7b);
  canvas.setTextDatum(top_left);
  canvas.setTextColor(TFT_WHITE);
  int y = 108;
  const int dy = 22;
  snprintf(buf, sizeof buf, "HDG %s  sv %d  %.1f Hz", gnss::headingQualityName(h.quality), h.sats,
           rx->headingRateHz());
  canvas.drawString(buf, 4, y);
  y += dy;
  snprintf(buf, sizeof buf, "BL %.3f m  pitch %.2f  sd %.2f", h.baseline_m, h.pitch_deg, h.heading_sd_deg);
  canvas.drawString(buf, 4, y);
  y += dy;
  if (p.valid)
    snprintf(buf, sizeof buf, "%.5f %.5f  q%d  %dsv", p.lat_deg, p.lon_deg, p.fix_quality, p.sats);
  else
    snprintf(buf, sizeof buf, "no position fix  (%d sv)", p.sats);
  canvas.drawString(buf, 4, y);
  y += dy;
  char utc[16] = "--:--:--";
  if (p.has_time) formatUtc(utc, sizeof utc, p.utc_ms_of_day);
  uint32_t ppsAge = now - ppsLastMs;
  snprintf(buf, sizeof buf, "UTC %s  PPS %s", utc, (ppsCount && ppsAge < 1500) ? "ok" : "--");
  canvas.drawString(buf, 4, y);
  y += dy;
  snprintf(buf, sizeof buf, "lines %lu  bad %lu  age %lu ms", (unsigned long)rx->lines().goodLines(),
           (unsigned long)rx->lines().badChecksums(), (unsigned long)(h.valid ? now - h.rx_ms : 0));
  canvas.setTextColor(TFT_DARKGREY);
  canvas.drawString(buf, 4, y);

  canvas.pushSprite(0, 0);
}

}  // namespace

void setup() {
  auto m5cfg = M5.config();
  M5.begin(m5cfg);
  Serial.begin(115200);

  canvas.setColorDepth(8);  // 77 KB frame buffer, fits internal RAM
  canvas.createSprite(M5.Display.width(), M5.Display.height());

  rx = gnss::makeReceiver(kGnssReceiver, gnssOut);
  uint32_t baud = GNSS_BAUD ? GNSS_BAUD : rx->defaultBaud();
  gnssUart.setRxBufferSize(4096);
  gnssUart.begin(baud, SERIAL_8N1, PIN_GNSS_RX, PIN_GNSS_TX);

  pinMode(PIN_GNSS_PPS, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_GNSS_PPS), onPps, RISING);

  if (GNSS_ECHO) rx->on_line = echoLine;

  gnss::Settings s;
  s.rate_hz = GNSS_RATE_HZ;
  s.baseline_m = GNSS_BASELINE_M;
  s.save_to_nvm = GNSS_SAVE_CONFIG != 0;
  Serial.printf("GNSS receiver %s at %lu baud\n", rx->name(), (unsigned long)baud);
  rx->begin(s, millis());
}

void loop() {
  M5.update();
  while (gnssUart.available() > 0) rx->feed(static_cast<char>(gnssUart.read()), millis());
  uint32_t now = millis();
  rx->poll(now);

  static uint32_t lastDraw = 0;
  if (now - lastDraw >= 100) {
    lastDraw = now;
    draw(now);
  }
}
