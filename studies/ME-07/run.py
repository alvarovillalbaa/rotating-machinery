"""Reproducible computational pilot. Only --capture writes, once."""
import argparse
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    protocol = ROOT / "protocol.json"
    spec = json.loads(protocol.read_bytes())
    inputs = {path.name: digest(path) for path in ROOT.glob("ME-*.json")}
    require(inputs == spec.get("inputs_sha256", {}), "exchange fixture mismatch")
    result = {
        "id": spec["id"], "version": spec["version"], "evidence": spec["evidence"],
        "protocol_sha256": digest(protocol), "code_sha256": digest(Path(__file__)),
        "inputs_sha256": inputs, **experiment(),
    }
    output = ROOT / "result.json"
    data = encode(result)
    if args.capture:
        with output.open("x", encoding="utf-8") as file:
            file.write(data)
    else:
        require(output.read_bytes() == data.encode(), "result mismatch")
    print(encode(result["summary"]), end="")


MASS = 18
CONVERT = 2 * math.pi / 60
LOW, HIGH = 3000, 7000


def response(design, case):
    nominal_rpm, zeta = design
    stiffness, damping, eccentricity = case
    natural = nominal_rpm * CONVERT
    k = MASS * natural**2 * stiffness
    c = 2 * zeta * MASS * natural * damping

    def amplitude(rpm):
        w = rpm * CONVERT
        force = MASS * eccentricity * w**2
        return force / math.hypot(k - MASS*w*w, c*w)

    # Stationary point of the squared displacement as a function of omega^2.
    candidates = [LOW, HIGH]
    denominator = 2 * MASS * k - c*c
    if denominator > 0:
        rpm = math.sqrt(2 * k*k / denominator) / CONVERT
        if LOW < rpm < HIGH:
            candidates.append(rpm)
    peak, speed = max((amplitude(rpm), rpm) for rpm in candidates)
    critical = math.sqrt(k / MASS) / CONVERT
    margin = max(LOW - critical, critical - HIGH, 0)
    return peak, speed, margin


def sweep(design, case):
    rpm, ratio = design
    stiff, damp, offset = case
    wn = rpm * math.sqrt(stiff)
    z = ratio * damp / math.sqrt(stiff)
    # Independent dimensionless response form, 0.25 rpm grid.
    peak = 0
    for i in range(4*LOW, 4*HIGH + 1):
        r = (i / 4) / wn
        value = offset * r*r / math.sqrt((1 - r*r)**2 + (2*z*r)**2)
        peak = max(peak, value)
    return peak


def experiment():
    grid = [(8500, 0.02), (8100, 0.08), (7900, 0.13), (7500, 0.22)]
    base = (1, 1, 15)
    train = [(k, c, e) for k in (0.75, 1, 1.15) for c in (0.8, 1) for e in (10, 15)]
    test = [(k, c, e) for k in (0.65, 0.78, 0.94, 1.08) for c in (0.7, 0.9, 1.1) for e in (12, 21)]
    designs = {"nominal": min(grid, key=lambda x: response(x, base)[0]),
               "robust": min(grid, key=lambda x: max(response(x, s)[0] for s in train))}
    cases, summary = [], {}
    max_gap = 0
    for name, design in designs.items():
        values = []
        for case in test:
            peak, speed, margin = response(design, case)
            numeric = sweep(design, case)
            gap = abs(peak - numeric) / peak
            max_gap = max(max_gap, gap)
            values.append((peak, margin))
            cases.append({"arm": name, "case": case, "peak_um": peak, "speed_rpm": speed,
                          "margin_rpm": margin, "sweep_um": numeric})
        summary[name + "_rpm"], summary[name + "_zeta"] = design
        summary[name + "_worst_um"] = round(max(p for p, _ in values), 5)
        summary[name + "_critical_in_band"] = sum(m == 0 for _, m in values)
        summary[name + "_base_um"] = round(response(design, base)[0], 5)
    require(max_gap < 1e-5, "continuous optimum disagrees with sweep")
    require(response(grid[0], (1, 1, 0))[0] == 0, "zero excitation response")
    return {"summary": summary, "cases": cases,
            "checks": {"max_sweep_relative_error": max_gap, "zero_excitation": True}}



if __name__ == "__main__":
    main()
