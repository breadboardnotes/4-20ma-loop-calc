# 4-20 mA loop arithmetic

The three calculations behind reading an industrial 4-20 mA sensor with a
microcontroller, in plain Python:

- **Choosing the shunt**: volts at 4 mA and 20 mA, the size of one ADC step,
  and how many counts the 16 mA span covers on a given converter.
- **The supply budget**: what is left for the cable after the transmitter's
  minimum voltage and the shunt's drop, and how many metres that buys.
- **Two-point calibration**: counts in, milliamps out.

```
$ python3 -c "from loop import shunt_table; print(shunt_table(165, 5.0, 10))"
{'shunt_ohms': 165, 'v_at_4ma': 0.66, 'v_at_20ma': 3.3, 'adc_step_v': 0.0048828125,
 'amps_per_count': 2.957487985212569e-05, 'counts_over_span': 541}
```

Why the count matters: on a 10-bit converter with a 5 V reference, one count
is 4.883 mV, so 165 ohms gives 541 counts across the whole 16 mA span and no
more. A 250 ohm shunt, the classic industrial choice, puts 5.000 V on the pin
at 20 mA and leaves no headroom at all.

`python3 test_loop.py` checks every figure against the published tables and
exits non-zero if one drifts.

The article this came from, with the wiring, the ground loop and the sketch:
[Arduino 4-20 mA input: shunt, resolution and wiring](https://breadboardnotes.blogspot.com/2027/01/arduino-4-20-ma-input-shunt-resolution.html)

MIT licensed.
