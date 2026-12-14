"""The sensor-head Rev A circuit, as data: one entry per part.

Both make_sch.py (the schematic) and make_pcb.py (the board, through the
schematic's own netlist) are built from this table, so they can't drift apart.
The source of truth for the circuit is hardware/pcb-lg580p/SPEC.md (on top of hardware/pcb/SPEC.md).

Each part: ref, symbol (lib:name), value, footprint (lib:name), pins, sheet
position (mm, on a 2.54 mm grid), symbol rotation, and optional fields.
pins maps the symbol's pin number to a net name, or None for "no connection"
(the schematic gets a no-connect flag there).
"""

REV = "A"
DATE = "2026-12-13"
TITLE = "portable-dish-pointer sensor head, LG580P option"

# Nets drawn with power symbols; every other net gets global labels.
POWER_NETS = {"+5V", "+3V3", "GND"}

G = 2.54


def g(x, y):
    return (x * G, y * G)


PARTS = []


def part(ref, symbol, value, footprint, pins, at, rot=0, **fields):
    PARTS.append(dict(ref=ref, symbol=symbol, value=value, footprint=footprint, pins=pins,
                      at=at, rot=rot, fields=fields))


R_AX = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
C_DISC = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"

# ------------------------------------------------------------------ power in
part("J1", "Connector:Screw_Terminal_01x02", "13.8V IN",
     "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
     {"1": "VIN_RAW", "2": "GND"}, g(14, 20), rot=180,
     Part="Phoenix Contact 1729128 (MKDS 1,5/2-5,08), Mouser 651-1729128")
part("D1", "Device:D_Schottky", "SB540", "Diode_THT:D_DO-201AD_P15.24mm_Horizontal",
     {"1": "VIN", "2": "VIN_RAW"}, g(30, 20), rot=180,
     Part="SB540 Schottky, 40 V 5 A, DO-201AD (reverse-polarity protection)")
part("C1", "Device:C_Polarized", "100uF 35V", "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm",
     {"1": "VIN", "2": "GND"}, g(42, 24),
     Part="100 uF 35 V aluminum electrolytic, 8 mm dia, 3.5 mm pitch")
part("U1", "Connector_Generic:Conn_01x04", "Mini560 5V buck",
     "sensor-head:Mini560_FlyingLeads_30x20mm",
     {"1": "VIN", "2": "GND", "3": "+5V_BUCK", "4": "GND"}, g(58, 24),
     Part="Mini560 fixed 5 V buck module on foam tape, flying leads (1 IN+, 2 IN-, 3 OUT+, 4 OUT-)")
part("FB1", "Device:FerriteBead", "Ferrite bead",
     "Inductor_THT:L_Axial_L5.3mm_D2.2mm_P7.62mm_Horizontal_Vishay_IM-1",
     {"1": "+5V_BUCK", "2": "+5V"}, g(76, 20), rot=90,
     Part="Axial ferrite bead (or a slip-on bead on a wire link)")
part("C2", "Device:C_Polarized", "47uF 10V", "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
     {"1": "+5V", "2": "GND"}, g(88, 24),
     Part="47 uF 10 V aluminum electrolytic, 5 mm dia, 2 mm pitch")
part("C3", "Device:C", "100nF", C_DISC, {"1": "+5V", "2": "GND"}, g(96, 24),
     Part="100 nF ceramic disc, 5 mm pitch")
part("D2", "Device:LED", "LED 3mm", "LED_THT:LED_D3.0mm",
     {"1": "LED_K", "2": "+5V"}, g(108, 18), rot=90,
     Part="3 mm LED (5 V power indicator)")
part("R1", "Device:R", "2.2k", R_AX, {"1": "LED_K", "2": "GND"}, g(108, 28),
     Part="2.2 kOhm 1/4 W axial")
part("C4", "Device:C", "1uF", C_DISC, {"1": "+5V", "2": "GND"}, g(118, 24),
     Part="1 uF ceramic disc (X7R), 5 mm pitch")
part("U2", "Regulator_Linear:MCP1700x-330xxTO", "MCP1700-3302E/TO", "Package_TO_SOT_THT:TO-92_Inline",
     {"1": "GND", "2": "+5V", "3": "+3V3"}, g(130, 20),
     Part="Microchip MCP1700-3302E/TO, 3.3 V 250 mA LDO, TO-92")
part("C5", "Device:C", "1uF", C_DISC, {"1": "+3V3", "2": "GND"}, g(142, 24),
     Part="1 uF ceramic disc (X7R), 5 mm pitch")

# ------------------------------------------------------------------ GNSS (SparkFun GPS-28019, LG580P, on two female header rows)
part("J5", "Connector_Generic:Conn_01x09", "SparkFun LG580P top row",
     "Connector_PinSocket_2.54mm:PinSocket_1x09_P2.54mm_Vertical",
     {"1": "GND", "2": "+5V", "3": None, "4": "LG_TX", "5": "LG_RX", "6": None, "7": None, "8": None, "9": None},
     g(24, 58),
     Part="1x9 female socket, 8.5 mm. SparkFun GPS-28019 top row: GND 5V 3V3 TX2 RX2 CS PICO POCI SCK. "
          "3V3 is the SparkFun board's own LDO output: leave unconnected.")
part("J6", "Connector_Generic:Conn_01x10", "SparkFun LG580P bottom row",
     "Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical",
     {"1": "GND", "2": None, "3": None, "4": None, "5": None, "6": None, "7": "LG_PPS", "8": "LG_RST",
      "9": None, "10": None},
     g(44, 58),
     Part="1x10 female socket, 8.5 mm. SparkFun GPS-28019 bottom row: GND 3V3 SDA SCL SRDY RTK PPS RST 3V3_EN EVENT. "
          "SDA/SCL stay off the IIS2ICLX bus.")

# ------------------------------------------------------------------ IMU and inclinometer
part("U3", "Connector_Generic:Conn_01x10", "GY-BNO08X (BNO085)",
     "Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical",
     {"1": "+3V3", "2": "GND", "3": None, "4": "BNO_TX", "5": None, "6": None, "7": None,
      "8": "BNO_RST", "9": "GND", "10": "+3V3"}, g(76, 60),
     Part="1x10 female socket for the GY-BNO08X module (VCC GND SCL SDA AD0 CS INT RST PS1 PS0). "
          "PS1=0, PS0=1: UART-RVC; SDA pin = TX out.")
part("C6", "Device:C", "100nF", C_DISC, {"1": "+3V3", "2": "GND"}, g(86, 60),
     Part="100 nF ceramic disc, 5 mm pitch (at U3)")
dil = {str(n): None for n in range(1, 25)}
dil.update({"1": "+3V3", "2": "+3V3", "13": "GND", "14": "IIS_INT1", "19": "+3V3",
            "20": "I2C_SCL", "21": "I2C_SDA", "22": "IIS_SA0"})
part("U4", "Connector_Generic:Conn_02x12_Counter_Clockwise", "IIS2ICLX (STEVAL-MKIGIB2V1 DIL24)",
     "Package_DIP:DIP-24_W15.24mm_Socket", dil, g(112, 60),
     Part="24-pin 0.6 in DIP socket for the STEVAL-MKIGIB2V1 DIL24 adapter (IIS2ICLX). "
          "1 VDDIO, 2 VDD, 13 GND, 14 INT1, 19 CS, 20 SCL, 21 SDA, 22 SDO/SA0.")
part("C7", "Device:C", "100nF", C_DISC, {"1": "+3V3", "2": "GND"}, g(128, 60),
     Part="100 nF ceramic disc, 5 mm pitch (at U4)")
part("JP1", "Jumper:SolderJumper_3_Bridged12", "SA0 (0x6A)",
     "Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm",
     {"1": "GND", "2": "IIS_SA0", "3": "+3V3"}, g(140, 56),
     Part="Solder jumper on the board: 1-2 bridged = SA0 low = I2C address 0x6A; cut and bridge 2-3 for 0x6B")
part("R2", "Device:R", "4.7k", R_AX, {"1": "I2C_SDA", "2": "+3V3"}, g(150, 56),
     Part="4.7 kOhm 1/4 W axial (I2C pull-up)")
part("R3", "Device:R", "4.7k", R_AX, {"1": "I2C_SCL", "2": "+3V3"}, g(156, 56),
     Part="4.7 kOhm 1/4 W axial (I2C pull-up)")

# ------------------------------------------------------------------ cable, expansion, test points
part("J3", "Connector:8P8C", "RJ45 to CoreS3 SE",
     "Connector_RJ:RJ45_Amphenol_54602-x08_Horizontal",
     {"1": "I2C_SDA", "2": "GND", "3": "I2C_SCL", "4": "LG_TX", "5": "LG_RX", "6": "+5V",
      "7": "BNO_TX", "8": "LG_PPS"}, g(18, 96),
     Part="RJ45 8P8C through-hole jack, unshielded (Amphenol 54602-908 or equivalent); Cat6 T568B")
part("J4", "Connector_Generic:Conn_01x04", "I2C expansion",
     "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
     {"1": "I2C_SDA", "2": "I2C_SCL", "3": "+3V3", "4": "GND"}, g(44, 96),
     Part="I2C expansion pads SDA SCL 3V3 GND, 0.1 in (fit a 1x4 header only if needed)")
part("R4", "Device:R", "4.7k DNP", R_AX, {"1": "I2C_SDA", "2": "+3V3"}, g(56, 94), dnp=True,
     Part="Pull-up footprint for the expansion bus, do not fit (R2 already pulls SDA up)")
part("R5", "Device:R", "4.7k DNP", R_AX, {"1": "I2C_SCL", "2": "+3V3"}, g(62, 94), dnp=True,
     Part="Pull-up footprint for the expansion bus, do not fit (R3 already pulls SCL up)")

TPS = ["+5V", "+3V3", "GND", "GND", "LG_TX", "LG_RX", "LG_PPS", "BNO_TX",
       "I2C_SDA", "I2C_SCL", "BNO_RST", "IIS_INT1", "LG_RST"]
for i, net in enumerate(TPS):
    part(f"TP{i + 1}", "Connector:TestPoint", net.replace("+", "") if net not in ("+5V", "+3V3") else net,
         "TestPoint:TestPoint_Keystone_5000-5004_Miniature", {"1": net},
         g(74 + 7 * (i % 6), 92 + 8 * (i // 6)),
         Part="Keystone 5000-series miniature test loop (5000 red, 5001 black, 5002 white...)")

for i in range(8):
    part(f"H{i + 1}", "Mechanical:MountingHole", "M3 / #4-40", "MountingHole:MountingHole_3.2mm_M3", {},
         g(124 + 6 * (i % 4), 96 + 8 * (i // 4)),
         Part=("3.2 mm unplated hole, 7.6 mm copper keep-out both sides"
               + ("" if i < 4 else "; SparkFun GPS-28019 standoff (11 mm, M3 or 4-40)")))

# PWR_FLAGs: GND and +5V otherwise carry only power-input pins (the LDO's) and passive pins.
# (On the UM982 board the Uno symbol's 5V pin drove +5V; J5/J6 are plain connectors.)
PWR_FLAGS = [("GND", g(126, 84)), ("+5V", g(132, 84))]

NOTES = [
    (g(10, 10), "Sensor head Rev A, LG580P option: same circuit as hardware/pcb/, with the SparkFun GPS-28019 (LG580P) "
              "plugged into J5/J6 instead of the simpleRTK3B. Spec: hardware/pcb-lg580p/SPEC.md"),
    (g(10, 12), "All through-hole, hand-soldered. Generated by hardware/pcb-lg580p/gen/make_sch.py: edit the generator, not this sheet."),
    (g(10, 84), "Signals to the CoreS3 SE (Cat6 T568B, J3): LG_TX -> G18, LG_RX <- G17, LG_PPS -> G10, "
               "BNO_TX -> G7 (UART-RVC 115200 8N1), I2C_SDA/SCL -> Port A G2/G1."),
    (g(10, 86), "J5/J6: SparkFun 5V and GND power its own RT9080 LDO; its 3V3 pins and SDA/SCL are left unconnected. "
               "UART2 (TX2/RX2) and PPS go to J3; RST goes to TP13 only."),
    (g(70, 72), "U3: GY-BNO08X lies flat over the board, chip up. PS1=GND, PS0=3V3 selects UART-RVC; its SDA pin is the TX out."),
    (g(70, 74), "U4: IIS2ICLX at 0x6A with JP1 as built (SA0 to GND). R2/R3 are the bus pull-ups; R4/R5 are DNP."),
]
