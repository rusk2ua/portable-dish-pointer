# References

The PDFs live in `datasheets/` on your local machine and are **not committed** (vendor copyright). Download them from the links below.

| Document | Local file (datasheets/) | Source |
|---|---|---|
| UM982 User Manual R1.7 | `UM982_User_Manual_EN_R1.7.pdf` | https://en.unicore.com/uploads/file/UM982_User%20Manual_EN_R1.7.pdf |
| UM982 Product Brief | `UM982_Product_Brief_En_mail.pdf` | https://en.unicore.com/uploads/file/UM982_Product_Brief_En_mail.pdf |
| simpleRTK3B Compass datasheet | `Datasheet_AS_RTK3B_UM982_L125_NH_00_simpleRTK3B_Compass.pdf` | https://www.mouser.lt/datasheet/3/3720/1/Datasheet_AS_RTK3B_UM982_L125_NH_00_simpleRTK3B_Compass.pdf |
| Unicore N4 Commands and Logs Reference V2 R1.1 | `Unicore_Reference_Commands_Manual_For_N4_High_Precision_Products_V2_EN_R1_1.pdf` | https://github.com/sparkfun/SparkFun_UM980_Triband_GNSS_RTK_Breakout/blob/main/docs/assets/component_documentation/Unicore_Reference_Commands_Manual_For_N4_High_Precision_Products_V2_EN_R1_1.pdf (copy hosted by SparkFun) |
| Quectel LG290P(03)&LGx80P(03) GNSS Protocol Specification v1.1 | `quectel_lg290p03lgx80p03_gnss_protocol_specification_v1-1.pdf` | https://github.com/sparkfun/SparkFun_GNSS_LG580P/blob/main/docs/assets/component_documentation/quectel_lg290p03lgx80p03_gnss_protocol_specification_v1-1.pdf |
| Quectel LG580P Series Dual-antenna Heading Application Note v1.0 | `quectel_lg580p_series_dual-antenna_heading_application_note_v1-0.pdf` | https://github.com/sparkfun/SparkFun_GNSS_LG580P/blob/main/docs/assets/component_documentation/quectel_lg580p_series_dual-antenna_heading_application_note_v1-0.pdf |
| Quectel LG580P(03) GNSS Module Specification v1.0 | `Quectel_LG580P03_GNSS_Module_Specification_V1.0.pdf` | https://github.com/sparkfun/SparkFun_GNSS_LG580P/blob/main/docs/assets/component_documentation/Quectel_LG580P03_GNSS_Module_Specification_V1.0.pdf |
| Quectel LG580P(03) Hardware Design v1.0 | `quectel_lg580p03_hardware_design_v1-0.pdf` | https://github.com/sparkfun/SparkFun_GNSS_LG580P/blob/main/docs/assets/component_documentation/quectel_lg580p03_hardware_design_v1-0.pdf |
| SparkFun GPS-28019 hookup guide | (web) | https://github.com/sparkfun/SparkFun_GNSS_LG580P (docs/) |
| BNO080/BNO085 datasheet v1.17 | `BNO080_085-Datasheet.pdf` | CEVA (ceva-ip.com), or the Adafruit/SparkFun BNO085 product pages |
| u-blox ZED-F9P Moving Base app note | `ZED-F9P-MovingBase_AppNote_UBX-19009093.pdf` | https://content.u-blox.com/sites/default/files/documents/ZED-F9P-MovingBase_AppNote_UBX-19009093.pdf |

## Still needed

- **ArduSimple simpleRTK3B Compass user guide:** https://www.ardusimple.com/user-guide-simplertk3b-compass/
- **ArduSimple "How to configure Unicore UM980/UM981/UM982":** https://www.ardusimple.com/how-to-configure-unicore-um980-um981-um982/
- **ArduSimple STEP model** (for mounting design): https://www.ardusimple.com/wp-content/uploads/2024/11/AS-RTK3B-UM982-L125-NH-00-R00.step
- **CEVA SH-2 reference manual:** only if we move off UART-RVC to the full SH-2 protocol.
- **M5Stack CoreS3 SE docs and pinmap:** https://docs.m5stack.com/en/core/CoreS3-SE
- **IIS2ICLX datasheet and STEVAL-MKI209V1K docs (ST):** https://www.st.com/en/mems-and-sensors/iis2iclx.html. Datasheet DS13005 Rev 7 (Aug 2022) is saved locally as `datasheets/DS_iis2iclx.pdf`; key registers are in datasheet-notes.md. Still needed: the STEVAL-MKI209V1K schematic or user manual.
- **ADXL345 datasheet (Analog Devices):** only for the bench stand-in.
- **Sun position algorithm:** NOAA Solar Calculator equations or NREL SPA (Reda & Andreas).

## Related repos

- [portable-10ghz-eme](https://github.com/rusk2ua/portable-10ghz-eme): 76 cm portable 10 GHz EME dish
- [rp2350-project-ideas](https://github.com/rusk2ua/rp2350-project-ideas): where this project idea started
- [remkey](https://github.com/rusk2ua/remkey): remtlm uses an ADXL355 for dish elevation; its calibration and temperature-fit approach (`remkey.elevfit`) carries over here, though the sensor driver doesn't
