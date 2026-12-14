"""Write sensor-head.kicad_pro: JLCPCB 2-layer design rules and the net classes.

Starts from KiCad's own Arduino_Pro_Mini template project (for every default
setting), then sets the rules this board is checked against.

usage: project.py <out.kicad_pro>
"""
import json
import sys

TEMPLATE = ("/Applications/KiCad/KiCad.app/Contents/SharedSupport/template/"
            "Arduino_Pro_Mini/Arduino_Pro_Mini.kicad_pro")

d = json.load(open(TEMPLATE))
d["meta"]["filename"] = "sensor-head-lg580p.kicad_pro"
r = d["board"]["design_settings"]["rules"]
r.update({
    # JLCPCB standard 2-layer capabilities, with margin
    "min_clearance": 0.2,
    "min_track_width": 0.2,
    "min_via_diameter": 0.6,
    "min_via_annular_width": 0.13,
    "min_through_hole_diameter": 0.3,
    "min_hole_to_hole": 0.5,
    "min_hole_clearance": 0.25,
    "min_copper_edge_clearance": 0.5,
    "min_text_height": 0.6,
    "min_text_thickness": 0.12,
    "min_silk_clearance": 0.0,
    "min_resolved_spokes": 1,
})
base = dict(d["net_settings"]["classes"][0])
base.update({"track_width": 0.25, "clearance": 0.2, "via_diameter": 0.7, "via_drill": 0.35})
power = dict(base, name="Power", track_width=0.8, priority=0)
supply = dict(base, name="Supply", track_width=0.5, priority=1)
d["net_settings"]["classes"] = [base, power, supply]
d["net_settings"]["netclass_patterns"] = (
    [{"netclass": "Power", "pattern": p} for p in ("VIN_RAW", "VIN", "+5V_BUCK", "+5V")]
    + [{"netclass": "Supply", "pattern": p} for p in ("+3V3", "GND")])
d["text_variables"] = {}
json.dump(d, open(sys.argv[1], "w"), indent=2)
print("wrote", sys.argv[1])
