"""Tests for the prototype drawing generator. Run: python3 -m pytest hardware/prototype"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import make_proto  # noqa: E402


def test_runs_with_no_arguments(tmp_path):
    # Regression: os was imported only inside main(), so the default-path branch
    # raised NameError before main() ran.
    script = tmp_path / "make_proto.py"
    shutil.copy(HERE / "make_proto.py", script)
    r = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "proto-sensor-board.svg").exists()


def test_design_passes_netcheck():
    d, n = make_proto.sensor_board()
    assert n.strips["L5"] == "+5V" and n.strips["R3"] == "+3V3"
    assert n.strips["15R"] == "BNO_TX"          # GY-BNO08X SDA = RVC TX
    assert n.strips["22R"] == "I2C_SDA" and n.strips["23R"] == "I2C_SCL"
    assert n.strips["21R"] == "GND"             # SA0 low -> 0x6A


def test_netcheck_rejects_two_nets_on_one_strip():
    n = make_proto.Netcheck()
    n.use("A5", "+5V", "x")
    with pytest.raises(SystemExit):
        n.use("C5", "GND", "y")


def test_netcheck_rejects_reused_hole():
    n = make_proto.Netcheck()
    n.use("A5", "+5V", "x")
    with pytest.raises(SystemExit):
        n.use("A5", "+5V", "y")


def test_wire_label_search_is_bounded():
    d = make_proto.Drawing("t", "s")
    d._used["r"] = list(range(0, 5000, 5))   # every position taken
    d.wire("A1", "x", "#000", "r")           # must return, not loop forever


def test_um982_variant_is_the_default():
    d, n = make_proto.sensor_board()
    d2, n2 = make_proto.sensor_board("um982")
    assert n.strips == n2.strips
    assert n.strips["26L"] == "UM_RX" and n.strips["27L"] == "UM_TX" and n.strips["28L"] == "UM_PPS"


def test_lg580p_variant_nets():
    d, n = make_proto.sensor_board("lg580p")
    # SparkFun GPS-28019: RX2 in A26, TX2 in A27, PPS in A28, 5 V in A25, GND in A30
    assert n.strips["25L"] == "+5V" and n.strips["30L"] == "GND"
    assert n.strips["26L"] == "LG_RX" and n.strips["27L"] == "LG_TX" and n.strips["28L"] == "LG_PPS"
    assert "29L" not in n.strips                 # A29 left empty; strip only holds an adapter NC pin
    assert not any(v.startswith("UM_") for v in n.strips.values())
    # everything that isn't the GNSS hookup is identical to the UM982 build
    _, um = make_proto.sensor_board("um982")
    same = {k for k in um.strips if k not in ("25L", "26L", "27L", "28L", "29L", "30L")}
    assert all(n.strips[k] == um.strips[k] for k in same)


def test_unknown_variant_rejected():
    with pytest.raises(SystemExit):
        make_proto.sensor_board("zedf9p")


def test_lg580p_cli_writes_suffixed_files(tmp_path):
    r = subprocess.run([sys.executable, str(HERE / "make_proto.py"), str(tmp_path), "--variant", "lg580p"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "proto-sensor-board-lg580p.svg").exists()
    assert (tmp_path / "proto-sensor-board-lg580p-nets.txt").exists()
