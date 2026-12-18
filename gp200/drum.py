"""Drum Live (Goaltoday Mod 0.8.1+): codec de patrones y utilidades.

Formato del patrón (compatible con DrumBank.cs del editor de Goaltoday):
  - palabras u16 little-endian
  - word < 0x8000      -> avanzar `word` ticks
  - word >= 0x8000     -> golpe: voz = (word >> 8) & 0x7F, valor = word & 0xFF
  - 0xFFFF             -> fin de patrón (el último avance antes del fin completa la duración)
  - opcional (patrones re-temporizados): palabra extra 0xDAxx = compás (bit 4 = corchea, bits 0-3 = pulsos)
"""
from __future__ import annotations

import struct

VOICES = [0, 1, 2, 3, 4, 5, 6, 8, 9]
VOICE_NAMES = ["E-Kick", "Kick", "Rim / Snare", "E-Snare", "Clap", "Snare", "Hi-Hat cerrado", "Hi-Hat abierto", "Ride"]
CAPACITY = 400          # bytes por patrón en RAM
MAX_HITS_PER_TICK = 4
MAX_BARS = 16
STEP_TICKS = 30         # 1/16 de nota


def beat_ticks(unit: int) -> int:
    return 60 if unit == 8 else 120


def meter_accepts(beats: int, unit: int, ticks: int) -> bool:
    if not (1 <= beats <= 12) or unit not in (4, 8):
        return False
    bar = beat_ticks(unit) * beats
    return 0 < ticks <= MAX_BARS * bar and ticks % bar == 0


def decode_pattern(raw: bytes) -> dict:
    data = bytes(raw)
    meter = None
    if len(data) >= 6 and data[-1] == 0xDA and (data[-2] & 0xE0) == 0:
        meter = {"beats": data[-2] & 15, "unit": 8 if data[-2] & 16 else 4}
        data = data[:-2]
    if len(data) < 4 or len(data) & 1 or struct.unpack_from("<H", data, len(data) - 2)[0] != 0xFFFF:
        raise ValueError("Patrón de batería inválido.")
    hits = []
    tick = 0
    for pos in range(0, len(data) - 2, 2):
        (word,) = struct.unpack_from("<H", data, pos)
        if word < 0x8000:
            if word == 0 or tick + word > 32767:
                raise ValueError("Patrón de batería inválido.")
            tick += word
            continue
        voice, value = (word >> 8) & 0x7F, word & 0xFF
        if voice not in VOICES or value > 127:
            raise ValueError("Patrón de batería inválido.")
        hits.append({"tick": tick, "voice": voice, "value": value})
    if tick == 0 or (hits and hits[-1]["tick"] >= tick):
        raise ValueError("Patrón de batería inválido.")
    if meter and not meter_accepts(meter["beats"], meter["unit"], tick):
        raise ValueError("Patrón de batería inválido.")
    return {"duration": tick, "hits": hits, "meter": meter}


def encode_pattern(pattern: dict) -> bytes:
    duration = int(pattern["duration"])
    if not (1 <= duration <= 32767):
        raise ValueError("Duración de patrón inválida.")
    hits = sorted(
        ({"tick": int(h["tick"]), "voice": int(h["voice"]), "value": int(h["value"])} for h in pattern.get("hits", [])),
        key=lambda h: h["tick"],
    )
    per_tick: dict[int, int] = {}
    out = bytearray()
    prev = 0
    for h in hits:
        if not (0 <= h["tick"] < duration) or h["voice"] not in VOICES or not (0 <= h["value"] <= 127):
            raise ValueError("Golpe fuera de rango.")
        per_tick[h["tick"]] = per_tick.get(h["tick"], 0) + 1
        if per_tick[h["tick"]] > MAX_HITS_PER_TICK:
            raise ValueError("Máximo 4 golpes simultáneos por tick.")
        if h["tick"] > prev:
            out += struct.pack("<H", h["tick"] - prev)
        out += struct.pack("<H", 0x8000 | (h["voice"] << 8) | h["value"])
        prev = h["tick"]
    out += struct.pack("<H", duration - prev)
    out += b"\xff\xff"
    meter = pattern.get("meter")
    if meter:
        if not meter_accepts(int(meter["beats"]), int(meter["unit"]), duration):
            raise ValueError("Compás/duración inválidos.")
        out += struct.pack("<H", 0xDA00 | (16 if int(meter["unit"]) == 8 else 0) | int(meter["beats"]))
    if len(out) > CAPACITY:
        raise ValueError(f"El patrón excede {CAPACITY} bytes.")
    return bytes(out)
