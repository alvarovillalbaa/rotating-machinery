# ME-07 · Rotor support uncertainty

**Can robust shaft support tuning reduce peak unbalance across tolerances?**

The nominal and minimax choices coincided at **7500 rpm nominal natural speed and 0.22 damping ratio**. The largest displacement increased from 30.36 µm at the base input to **61.88 µm** across held-out cases. Half the 24 held-out scenarios had an undamped natural speed in the operating band, even though the displacement objective was minimized.

## What was measured

A single 18 kg lateral mode is driven by synchronous eccentricity. Four assumed support designs trade stiffness and damping without changing mass. The amplitude is the rotating unbalance force divided by the dynamic stiffness magnitude. A closed-form stationary point and both endpoints determine the continuous maximum over 3000–7000 rpm. The reported margin is the distance of the undamped natural speed from that interval. Inside the interval it is zero.

Training crosses three stiffness factors, two damping factors and two eccentricities. The challenge grid uses four new stiffness factors, three damping factors and two offsets. Each case lists these factors and offset in µm. A second nondimensional calculation at 0.25 rpm spacing differed by at most 3.49 × 10⁻⁹ relative. The zero-offset response is checked as well.

All support choices are assumptions. The model omits gyroscopic coupling, housing compliance, temperature evolution and nonlinear bearings. The next design screen should constrain critical-speed margin directly and retain infeasible outcomes.

## Scope and reproducibility

The [ROSS forced-response reference](https://ross.readthedocs.io/en/latest/references/generated/rotor/ross.Rotor.run_forced_response.html) describes a richer modeling route. The pilot uses its own one-mode frequency response.
All values are explicit study assumptions or synthetic outputs. Held-out conditions were excluded from selection. They were visible to the author.

[Study protocol](protocol.json) · [Calculation](run.py) · [First result and case records](result.json)

Run `python3.12 -B run.py --verify` in this directory. The standard-library runner recomputes the cases and checks exact JSON bytes, including source, protocol and input hashes. The original runtime was CPython 3.12.14. A different math library can change the last digits. Preserve any discrepancy for investigation. The capture option uses exclusive creation to protect the initial record.
