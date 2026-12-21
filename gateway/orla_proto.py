"""ORLA-AP v0.1 — implementação Python (lado gateway / estação terrestre).

Espelha firmware/lib/orla_proto. Especificação: docs/04-protocolo-orla-ap-v0.1.md
SPDX-License-Identifier: Apache-2.0
"""
from __future__ import annotations

import math
import struct
from dataclasses import dataclass, field

VERSION = 0
ADDR_GATEWAY, ADDR_UNASSIGNED, ADDR_BROADCAST = 0x00, 0xFE, 0xFF
HDR_LEN, CRC_LEN, MAX_PAYLOAD = 6, 2, 64

T_BEACON, T_DATA, T_STATUS, T_JOIN_REQ, T_CMD, T_ACK = range(1, 7)
F_ACK_REQ, F_RETX = 0x01, 0x02


class OrlaError(ValueError):
    pass


def crc16(data: bytes) -> int:
    """CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF)."""
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


@dataclass
class Frame:
    type: int
    src: int
    dst: int
    seq: int
    payload: bytes = b""
    flags: int = 0

    def encode(self) -> bytes:
        if not 1 <= self.type <= 15 or not 0 <= self.flags <= 3:
            raise OrlaError("tipo/flags inválidos")
        if len(self.payload) > MAX_PAYLOAD:
            raise OrlaError("payload demasiado longo")
        hdr = struct.pack(">BBBHB", (VERSION << 6) | (self.type << 2) | self.flags,
                          self.src, self.dst, self.seq & 0xFFFF, len(self.payload))
        body = hdr + self.payload
        return body + struct.pack(">H", crc16(body))

    @classmethod
    def decode(cls, raw: bytes) -> "Frame":
        if len(raw) < HDR_LEN + CRC_LEN:
            raise OrlaError("trama curta")
        b0, src, dst, seq, ln = struct.unpack(">BBBHB", raw[:HDR_LEN])
        if ln > MAX_PAYLOAD or len(raw) != HDR_LEN + ln + CRC_LEN:
            raise OrlaError("comprimento inconsistente")
        if crc16(raw[:-2]) != struct.unpack(">H", raw[-2:])[0]:
            raise OrlaError("CRC inválido")
        if b0 >> 6 != VERSION:
            raise OrlaError("versão desconhecida")
        t = (b0 >> 2) & 0x0F
        if not T_BEACON <= t <= T_ACK:
            raise OrlaError("tipo desconhecido")
        return cls(t, src, dst, seq, raw[HDR_LEN:HDR_LEN + ln], b0 & 0x03)


# (nome, formato struct, escala, unidade) — a ordem define o bit da máscara
MEAS_FIELDS = [
    ("temp_water", "h", 0.01, "°C"),
    ("pressure", "H", 1.0, "mbar"),
    ("conductivity", "H", 1.0, "µS/cm"),
    ("ph", "H", 0.001, "pH"),
    ("do", "H", 0.01, "mg/L"),
    ("turbidity", "H", 0.1, "NTU"),
    ("light", "H", None, "lux"),          # 10000*log10(lux+1)
    ("accel", "hhh", 1.0, "mg"),
    ("vbat", "H", 0.001, "V"),
    ("status", "H", None, "bits"),
    ("temp_int", "h", 0.01, "°C"),
    ("rh_int", "H", 0.01, "%HR"),
]
STATUS_BITS = {0x0001: "LEAK", 0x0002: "LOW_BATT", 0x0004: "SENSOR_FAULT", 0x0008: "CLOCK_UNSYNC",
               0x0010: "STORAGE_ERR", 0x0020: "RH_HIGH", 0x0040: "MOVED"}


def encode_meas(t_unix: int, values: dict) -> bytes:
    """values em unidades físicas (ex.: {'temp_water': 14.23, 'pressure': 6043})."""
    mask, body = 0, b""
    for i, (name, fmt, scale, _) in enumerate(MEAS_FIELDS):
        if name not in values:
            continue
        mask |= 1 << i
        v = values[name]
        if name == "light":
            raw = (round(10000 * math.log10(v + 1)),)
        elif name == "status":
            raw = (int(v),)
        elif name == "accel":
            raw = tuple(round(a / scale) for a in v)
        else:
            raw = (round(v / scale),)
        body += struct.pack(">" + fmt, *raw)
    out = struct.pack(">IH", t_unix, mask) + body
    if len(out) > MAX_PAYLOAD:
        raise OrlaError("registo demasiado longo")
    return out


def decode_meas(p: bytes) -> dict:
    rec, used = decode_meas_one(p)
    if used != len(p):
        raise OrlaError("bytes em excesso")
    return rec


def decode_meas_multi(p: bytes) -> list[dict]:
    """Payload DATA com 1..N registos concatenados."""
    out, pos = [], 0
    while pos < len(p):
        rec, used = decode_meas_one(p[pos:])
        out.append(rec)
        pos += used
    return out


def decode_meas_one(p: bytes) -> tuple[dict, int]:
    if len(p) < 6:
        raise OrlaError("registo curto")
    t, mask = struct.unpack(">IH", p[:6])
    if mask >> len(MEAS_FIELDS):
        raise OrlaError("bits de máscara reservados")
    out: dict = {"t_unix": t}
    pos = 6
    for i, (name, fmt, scale, _) in enumerate(MEAS_FIELDS):
        if not mask & (1 << i):
            continue
        n = struct.calcsize(">" + fmt)
        if pos + n > len(p):
            raise OrlaError("registo truncado")
        raw = struct.unpack(">" + fmt, p[pos:pos + n])
        pos += n
        if name == "light":
            out[name] = 10 ** (raw[0] / 10000) - 1
        elif name == "status":
            out[name] = [s for bit, s in STATUS_BITS.items() if raw[0] & bit]
        elif name == "accel":
            out[name] = [r * scale for r in raw]
        else:
            out[name] = raw[0] * scale
    return out, pos


@dataclass
class Beacon:
    gw_time: int
    cycle_s: int
    slot_ds: int
    n_slots: int
    join_slots: int
    acks: list = field(default_factory=list)   # [(node, base_seq, bitmap)]

    def encode(self) -> bytes:
        if len(self.acks) > 8:
            raise OrlaError("máximo 8 entradas de ACK por beacon")
        out = struct.pack(">IHBBBBB", self.gw_time, self.cycle_s, self.slot_ds, self.n_slots,
                          self.join_slots, 0, len(self.acks))
        for node, base, bm in self.acks:
            out += struct.pack(">BHH", node, base & 0xFFFF, bm & 0xFFFF)
        return out

    @classmethod
    def decode(cls, p: bytes) -> "Beacon":
        if len(p) < 11:
            raise OrlaError("beacon curto")
        t, cyc, slot, ns, js, _, na = struct.unpack(">IHBBBBB", p[:11])
        if na > 8 or len(p) != 11 + 5 * na:
            raise OrlaError("beacon inconsistente")
        acks = [struct.unpack(">BHH", p[11 + 5 * i:16 + 5 * i]) for i in range(na)]
        return cls(t, cyc, slot, ns, js, acks)


class AckTracker:
    """Lado GW: ACK cumulativo + seletivo por nó, deduplicação e deteção de lacunas definitivas.

    base = 1.º seq em falta (todos os anteriores recebidos); bitmap bit i => base+1+i recebido.
    Se o nó já entregou registos mais de `window` posições à frente de uma lacuna, a lacuna é dada como
    abandonada pelo nó (fica na flash da garrafa) e registada em `gaps` para pedido posterior.
    """

    def __init__(self, window: int = 16):
        self.window = window
        self.base: dict[int, int] = {}            # nó -> 1.º seq em falta (contagem absoluta, sem wrap)
        self.received: dict[int, set[int]] = {}   # seqs absolutos recebidos >= base
        self.last_abs: dict[int, int] = {}
        self.gaps: dict[int, list[int]] = {}

    def _abs(self, node: int, seq16: int) -> int:
        """Converte seq de 16 bits em contagem absoluta (escolhe o valor mais próximo do último visto)."""
        ref = self.last_abs.get(node, seq16)
        cand = (ref & ~0xFFFF) | seq16
        for c in (cand - 0x10000, cand + 0x10000):
            if abs(c - ref) < abs(cand - ref):
                cand = c
        return cand

    def on_data(self, node: int, seq16: int) -> bool:
        """Devolve True se o registo é novo (não duplicado)."""
        a = self._abs(node, seq16)
        self.last_abs[node] = max(a, self.last_abs.get(node, a))
        base = self.base.setdefault(node, a)
        s = self.received.setdefault(node, set())
        if a < base or a in s:
            return False
        s.add(a)
        while base in s:                        # avança o ACK cumulativo
            s.discard(base)
            base += 1
        while s and max(s) - base > self.window:  # lacuna abandonada pelo nó
            self.gaps.setdefault(node, []).append(base)
            base += 1
            while base in s:
                s.discard(base)
                base += 1
        self.base[node] = base
        return True

    def ack(self, node: int) -> tuple[int, int] | None:
        if node not in self.base:
            return None
        base = self.base[node]
        bm = 0
        for a in self.received.get(node, ()):
            off = a - base
            if 1 <= off <= self.window:
                bm |= 1 << (off - 1)
        return base & 0xFFFF, bm
