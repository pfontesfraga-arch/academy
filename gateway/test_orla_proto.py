"""Testes de interoperabilidade Python <-> C (vetores gerados pelo firmware). Executar: python3 -m pytest gateway -q"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import orla_proto as op  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_crc_check_value():
    assert op.crc16(b"123456789") == 0x29B1


def test_frame_roundtrip_and_bitflips():
    f = op.Frame(op.T_DATA, 0x12, op.ADDR_GATEWAY, 0xBEEF, b"ORLA!", op.F_ACK_REQ)
    raw = f.encode()
    assert op.Frame.decode(raw) == f
    for i in range(len(raw) * 8):
        bad = bytearray(raw)
        bad[i // 8] ^= 1 << (i % 8)
        try:
            op.Frame.decode(bytes(bad))
            assert False, "inversão de bit não detetada"
        except op.OrlaError:
            pass


def test_meas_roundtrip():
    vals = {"temp_water": -1.52, "pressure": 6043, "conductivity": 52000, "accel": [-12, 3, -1001],
            "vbat": 3.581, "status": 0x0020, "light": 1234.0}
    p = op.encode_meas(1798243200, vals)
    d = op.decode_meas(p)
    assert abs(d["temp_water"] + 1.52) < 1e-9 and d["pressure"] == 6043 and d["status"] == ["RH_HIGH"]
    assert abs(d["light"] - 1234.0) / 1234.0 < 1e-3


def test_beacon_roundtrip():
    b = op.Beacon(1798243200, 900, 40, 8, 2, [(1, 100, 0x000F), (7, 65530, 0x0101)])
    assert len(b.encode()) == 21
    assert op.Beacon.decode(b.encode()) == op.Beacon(1798243200, 900, 40, 8, 2, [(1, 100, 15), (7, 65530, 257)])


def test_c_python_vectors():
    """Compila o gerador de vetores C e confirma que o Python descodifica bytes idênticos."""
    exe = os.path.join(ROOT, "firmware", "build", "vectors")
    src = [os.path.join(ROOT, "firmware", p) for p in
           ("lib/orla_proto/orla_proto.c", "tests/vectors.c")]
    subprocess.check_call(["gcc", "-std=c99", "-I", os.path.join(ROOT, "firmware/lib/orla_proto"), *src, "-o", exe])
    lines = subprocess.check_output([exe], text=True).split()
    frame_hex, = lines
    f = op.Frame.decode(bytes.fromhex(frame_hex))
    assert f.type == op.T_DATA and f.src == 3 and f.seq == 42
    d = op.decode_meas(f.payload)
    assert d["t_unix"] == 1798243200 and abs(d["temp_water"] - 14.23) < 1e-9 and d["pressure"] == 1532
    py = op.Frame(op.T_DATA, 3, 0, 42, op.encode_meas(1798243200, {"temp_water": 14.23, "pressure": 1532, "vbat": 3.6}))
    assert py.encode().hex() == frame_hex


def test_ack_tracker_cumulative_and_gaps():
    t = op.AckTracker()
    for s in (65534, 65535, 1, 2):            # falta 0 (wrap de 16 bits)
        assert t.on_data(5, s)
    assert not t.on_data(5, 1)                # duplicado
    assert t.ack(5) == (0, 0b11)              # 1.º em falta = 0; bits => 1, 2
    t.on_data(5, 0)
    assert t.ack(5) == (3, 0)
    for s in range(4, 30):                    # 3 nunca chega: o nó abandonou-o
        t.on_data(5, s)
    assert t.gaps[5] == [65536 + 3]
    assert t.ack(5) == (30, 0)


def test_multi_record():
    p = op.encode_meas(100, {"temp_water": 15.0}) + op.encode_meas(400, {"temp_water": 14.9, "pressure": 2000})
    recs = op.decode_meas_multi(p)
    assert [r["t_unix"] for r in recs] == [100, 400] and recs[1]["pressure"] == 2000
