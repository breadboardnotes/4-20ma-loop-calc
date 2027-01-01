"""Checks the module against the published tables in the article."""
from loop import (
    adc_step, shunt_table, differential_step, max_loop_resistance,
    max_cable_metres, counts_to_milliamps, raw_counts,
)

failures = 0


def check(name, got, expected, tol=0.006):
    global failures
    ok = abs(got - expected) <= tol
    if not ok:
        failures += 1
    print(f"{'pass' if ok else 'FAIL'}: {name} = {got} (expected {expected})")


# The Uno's own converter, 10 bits, 5 V reference.
check("step, 10-bit 5 V (mV)", adc_step(5.0, 10) * 1000, 4.883)
for shunt, counts in ((100, 328), (150, 492), (165, 541)):
    row = shunt_table(shunt, 5.0, 10)
    check(f"{shunt} ohm counts", row["counts_over_span"], counts, tol=0)
row = shunt_table(165, 5.0, 10)
check("165 ohm volts at 4 mA", row["v_at_4ma"], 0.660)
check("165 ohm volts at 20 mA", row["v_at_20ma"], 3.300)
check("165 ohm uA per count", row["amps_per_count"] * 1e6, 29.59, tol=0.02)

# The ADS1115 at +/-4.096 V, 16 bits.
check("ADS1115 step (uV)", differential_step(4.096, 16) * 1e6, 125.0, tol=0.01)
for shunt, counts, microamps in ((100, 12800, 1.25), (165, 21120, 0.76), (250, 32000, 0.50)):
    counts_span = round((0.016 * shunt) / differential_step(4.096, 16))
    check(f"ADS1115 {shunt} ohm counts", counts_span, counts, tol=0)
    check(f"ADS1115 {shunt} ohm uA per count", 16000 / counts_span, microamps, tol=0.01)

# Supply budget: 24 V supply, 12 V transmitter, 250 ohm shunt, 0.5 mm2 copper.
loop = max_loop_resistance(24.0, 12.0, 250)
check("loop ohms, 250 ohm shunt", loop, 350.0, tol=1.0)
check("cable metres, 250 ohm shunt", max_cable_metres(loop), 4861, tol=5)
loop165 = max_loop_resistance(24.0, 12.0, 165)
# The article rounds this one to "about 6,000 metres".
check("cable metres, 165 ohm shunt", max_cable_metres(loop165), 6041.67, tol=0.1)

# Calibration counts printed by the article's C++ program.
check("raw at 4 mA", raw_counts(5.0, 10, 165, 0.004), 135, tol=0)
check("raw at 20 mA", raw_counts(5.0, 10, 165, 0.020), 676, tol=0)
check("midpoint mA", counts_to_milliamps(405, 135, 676), 11.985, tol=0.001)

raise SystemExit(1 if failures else 0)
