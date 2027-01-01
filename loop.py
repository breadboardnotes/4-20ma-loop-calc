"""The arithmetic behind a 4-20 mA input on a microcontroller.

Three sums, in the order they matter:

1. Choosing the shunt: how many volts it develops at 4 and 20 mA, the size of
   one ADC step, and how many counts the 16 mA span covers.
2. The supply budget: what is left for the cable once the transmitter's
   minimum and the shunt's drop are paid for, and how long that cable can be.
3. Two-point calibration: counts in, milliamps out, using the two counts you
   measured at 4 mA and 20 mA.

Every number in the article's tables comes out of these functions.
"""

I_MIN = 0.004   # amps, 4 mA
I_MAX = 0.020   # amps, 20 mA


def adc_step(vref: float, bits: int) -> float:
    """Volts per count for a single-ended ADC with this reference and width.

    A 10-bit converter splits the reference into 1024 steps, so 5 V is
    4.883 mV per count, not 5 mV.
    """
    return vref / (2 ** bits)


def shunt_table(shunt_ohms: float, vref: float, bits: int) -> dict:
    """Volts, step size and resolution for one shunt on one converter."""
    step = adc_step(vref, bits)
    v_min = I_MIN * shunt_ohms
    v_max = I_MAX * shunt_ohms
    span_counts = (v_max - v_min) / step
    counts = round(span_counts)
    return {
        "shunt_ohms": shunt_ohms,
        "v_at_4ma": round(v_min, 3),
        "v_at_20ma": round(v_max, 3),
        "adc_step_v": step,
        "amps_per_count": (I_MAX - I_MIN) / counts if counts else float("inf"),
        "counts_over_span": counts,
    }


def differential_step(full_scale_volts: float, bits: int) -> float:
    """Volts per count for a differential ADC such as the ADS1115.

    The part is quoted at a range of +/-4.096 V, so the whole span is twice
    that divided into 2**bits steps.
    """
    return (2 * full_scale_volts) / (2 ** bits)


def max_loop_resistance(supply_v: float, transmitter_min_v: float, shunt_ohms: float) -> float:
    """Ohms of cable the loop can still drive at 20 mA."""
    return (supply_v - transmitter_min_v - I_MAX * shunt_ohms) / I_MAX


def max_cable_metres(loop_ohms: float, ohms_per_metre_per_core: float = 0.036) -> float:
    """Metres of two-core cable, counting the outbound and return cores."""
    return loop_ohms / (2 * ohms_per_metre_per_core)


def counts_to_milliamps(counts: float, raw_at_4ma: float, raw_at_20ma: float) -> float:
    """Two-point calibration: interpolate between the measured endpoints."""
    span = raw_at_20ma - raw_at_4ma
    return (4.0 + (counts - raw_at_4ma) * 16.0 / span)


def raw_counts(vref: float, bits: int, shunt_ohms: float, amps: float) -> int:
    """The count an ideal converter returns for a given loop current."""
    return round(amps * shunt_ohms / adc_step(vref, bits))
