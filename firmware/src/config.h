// Build-time configuration. Values come from platformio.ini; defaults here.
#pragma once

#include "gnss_types.h"

#define GNSS_RX_LG580P 1
#define GNSS_RX_UM982 2

#ifndef GNSS_RECEIVER
#define GNSS_RECEIVER GNSS_RX_LG580P
#endif

#if GNSS_RECEIVER == GNSS_RX_LG580P
static constexpr gnss::ReceiverType kGnssReceiver = gnss::ReceiverType::LG580P;
#elif GNSS_RECEIVER == GNSS_RX_UM982
static constexpr gnss::ReceiverType kGnssReceiver = gnss::ReceiverType::UM982;
#else
#error "GNSS_RECEIVER must be GNSS_RX_LG580P or GNSS_RX_UM982"
#endif

// CoreS3 SE pins (same wiring for both receivers, 3.3 V UART).
#ifndef PIN_GNSS_RX
#define PIN_GNSS_RX 18  // GNSS TX -> G18
#endif
#ifndef PIN_GNSS_TX
#define PIN_GNSS_TX 17  // G17 -> GNSS RX
#endif
#ifndef PIN_GNSS_PPS
#define PIN_GNSS_PPS 10
#endif

// 0 = the receiver's factory default (LG580P 460800, UM982 115200).
#ifndef GNSS_BAUD
#define GNSS_BAUD 0
#endif
#ifndef GNSS_BASELINE_M
#define GNSS_BASELINE_M 0.0f
#endif
#ifndef GNSS_RATE_HZ
#define GNSS_RATE_HZ 20
#endif
#ifndef GNSS_SAVE_CONFIG
#define GNSS_SAVE_CONFIG 0
#endif
#ifndef GNSS_ECHO
#define GNSS_ECHO 0
#endif
