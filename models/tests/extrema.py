"""Validation-only companion. Original qualifier JSON is the aggregate authority."""
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import subprocess
import sys

from mpmath import mp
import qualify_interval as interval
import qualify_beta as beta
import qualify_incidence as incidence
import qualify_scores as scores

REVISION = "0539524ecc2123fa800ee60420e3f2696a129af7"


# Frozen wire inputs, in qualifier order. Labels are manifest keys.
STREAMS = {
    "interval": (834, "67f56b0c316a755ae0c923be274c609a482c79eea62b760d7fea222ef4d1af21"),
    "beta": (12135, "6ed72b4f25f30bd9a70daf434a7ae8f0f4b025863e62fc4f2013642ec9289119"),
    "incidence": (243, "7e8a3738b4f31e66b51833da6bc91dc38bb7dff83b6d2f73aed6ea675e37bd15"),
    "scores": (261, "7460caa6cab0d5e6824d6becb7e1877273a46fb923202233a15e5a2305494e0e"),
}


def digest(text):
    return sha256(text.encode("ascii")).hexdigest()


def probe_lines(probe, inputs):
    data = "".join(inputs).encode("ascii")
    output = subprocess.check_output([probe], input=data).decode("ascii")
    return zip(inputs, output.splitlines(), strict=True)


class Evidence:
    def __init__(self, family):
        self.family = family
        self.streams = {}
        self.winners = {}
        self.special = {}

    def stream(self, name, lines):
        self.streams[name] = dict(count=len(lines), sha256=digest("".join(lines)))

    def record(self, metric, error, case, observed, reference, criterion, units, slot):
        # Compare the reported precision, preserving the first tie (including zero).
        if metric in self.winners and error <= self.winners[metric]["error"]:
            return
        partition, index, payload = case
        self.winners[metric] = dict(family=self.family, generator=REVISION,
            partition=partition, index=index, metric=metric, slot=slot,
            input_sha256=digest(payload), input=payload if len(payload) < 512 else None,
            observed=str(observed), reference=str(reference), error=error,
            criterion=criterion, units=units, status=0)

    def finish(self, expected):
        actual = {key: w["error"] for key, w in self.winners.items()}
        assert actual == expected, (actual, expected)
        return dict(streams=self.streams, witnesses=self.winners, special=self.special)


def intervals(probe, report):
    e = Evidence("interval")
    cases = [(group, n, k, a, method, side) for group, n, k, a in interval.grids()
             for method, side in product(range(2), range(3))]
    lines = [f"{method} {k} {n} {a.hex()} {side}\n" for _, n, k, a, method, side in cases]
    coverage = [f"{m} {k} 20 {(.05).hex()} 0\n" for m, k in product(range(2), range(21))]
    e.stream("grid", lines[:750])
    e.stream("challenge", lines[750:])
    e.stream("coverage", coverage)
    e.stream("all", lines + coverage)
    expected = {}
    for i, (payload, line) in enumerate(probe_lines(probe, lines)):
        group, n, k, alpha, method, side = cases[i]
        partition = group + ("_cp" if method else "_wilson")
        case = partition, i, payload
        status, left, right = line.split()
        assert status == "0"
        tail = alpha/2 if side == 0 else alpha
        for lower, value in ((True, float.fromhex(left)), (False, float.fromhex(right))):
            if (lower and (side == 2 or not k)) or (not lower and (side == 1 or k == n)):
                continue
            slot = "lower" if lower else "upper"
            prefix = f"{partition}.{slot}."
            for key, metric in report[partition][slot].items():
                expected[prefix+key] = metric
            if method:
                lo, hi = interval.cp_reference(n, k, tail, lower)
                safe = lo if lower else hi
                rule = "outward bracket; opposite endpoint distance <= 2^-38 + ulp"
                with localcontext() as ctx:
                    ctx.prec = 50
                    if n <= 10:
                        q = interval.rational_tail(n, k, value, lower)
                        mass = Decimal(q.numerator)/Decimal(q.denominator)
                    else:
                        mass = interval.tail_and_slope(n, k, Decimal(value), lower)[0]
                    residual = float(abs(mass - Decimal(tail)))
                for key, error, units in (("abs", residual, "probability"),
                                          ("relative", residual/tail, "ratio")):
                    e.record(prefix+"max_tail_"+key, error, case, mass, Decimal(tail),
                             "diagnostic; "+rule, units, slot)
            else:
                safe = interval.wilson_ref(n, k, tail, lower, 50)
                rule = "absolute <= 2^-45"
            e.record(prefix+"max_endpoint_abs", abs(value-safe), case, value.hex(),
                     safe.hex(), rule, "probability", slot)
            steps = abs(interval.encoding(value)-interval.encoding(safe))
            e.record(prefix+"max_endpoint_grid_steps", steps, case, value.hex(),
                     safe.hex(), "diagnostic; "+rule, "binary64 steps", slot)
    assert len(expected) == 24
    return e.finish(expected)


def challenges():
    # The original challenge list is local to main. Reconstruct its public protocol.
    yield math.nextafter(.5, 1), math.nextafter(1e6, 0), 499999, 500001, 9999, 12
    yield 1., .5, 0, 0, 3581, 0
    yield .5, 1., 0, 0, 3581, 3581
    yield 3.7, 112.1, 7, 15, 2000, 1800
    yield .75, 37.25, 3, 99, 9981, 33
    with mp.workprec(192):
        root = mp.findroot(lambda b: beta.reference(1, b, 1000, 1000, 192)[0]
                           + 1075*mp.log(2), (100, 300))
    for shift in (-1e-8, 0, 1e-8):
        yield 1., float(root)+shift, 0, 0, 1000, 1000


def beta_lines(cases):
    return [f"{a.hex()} {b.hex()} {x} {y} {n} {k}\n" for a,b,x,y,n,k in cases]


def predictions(probe, report):
    e = Evidence("beta")
    expected = {}
    all_lines = []
    for part, cases in (("grid", list(beta.grid())), ("challenge", list(challenges()))):
        lines = beta_lines(cases)
        e.stream(part, lines)
        all_lines.extend(lines)
        for key, value in report[part].items():
            if key.startswith("max_"):
                if key == "max_subnormal_grid_steps" and not report[part]["subnormal"]:
                    assert value == 0
                    e.special[part+"."+key] = "inapplicable"
                else:
                    expected[part+"."+key] = value
        for i, (payload, line) in enumerate(probe_lines(probe, lines)):
            a,b,x,y,n,k = cases[i]
            case = part, i, payload
            status, pmf, logp, mean, variance, state, *_ = line.split()
            if status == "3":
                e.special["midpoint"] = [i, payload, status]
                continue
            assert status == "0"
            ref = beta.reference(a+x, b+y, n, k, 192)
            with mp.workprec(192):
                for j, (name, val) in enumerate(zip(("log", "mean", "variance"),
                                                    (logp, mean, variance))):
                    if j and not ref[j]:
                        continue
                    err = abs(mp.mpf(float.fromhex(val))-ref[j])
                    key = name + ("_relative" if j else "_abs")
                    e.record(part+".max_"+key, float(err/ref[j] if j else err), case,
                             val, ref[j], "2^-47" if j else "2^-30", "ratio" if j else "nat", name)
                mass = mp.exp(ref[0])
                value = float.fromhex(pmf)
                if state == "3":
                    e.special.setdefault(part+".rounded_zero", [i, payload, line])
                elif state == "2":
                    steps = abs(round(value/beta.ETA)-round(float(mass)/beta.ETA))
                    e.record(part+".max_subnormal_grid_steps", steps, case, pmf, mass,
                             "abs <= 2^-29 mass + eta", "binary64 steps", "pmf")
                elif n:
                    e.record(part+".max_normal_relative", float(abs(mp.mpf(value)-mass)/mass),
                             case, pmf, mass, "2^-29", "ratio", "pmf")
    for j, (a,b,n) in enumerate(((2.,3.,10), (1.,1.,10), (1.,5.,10000))):
        lines = beta_lines((a,b,0,0,n,k) for k in range(n+1))
        part = f"normalization.{j}"
        e.stream(part, lines)
        all_lines.extend(lines)
        values = []
        for _, line in probe_lines(probe, lines):
            status, pmf, *_ = line.split()
            assert status == "0"
            values.append(float.fromhex(pmf))
        total = math.fsum(values)
        expected[part] = report["normalization_abs"][j]
        e.record(part, abs(total-1), (part, j, "".join(lines)), total, 1,
                 "2^-29", "probability", "sum")
    e.stream("all", all_lines)
    assert report["grid"]["calls"] == 2104 and report["challenge"]["calls"] == 7
    assert report["challenge"]["ambiguous_rejected"] == 1
    assert len(expected) == 12
    return e.finish(expected)


def risks(probe, report):
    e = Evidence("incidence")
    ordered = sha256()
    expected = {"tier": report["max_decimal_tier_difference"]}
    for i, (name,n,cutoff,horizon,rows) in enumerate(incidence.cases()):
        payload = f"{n} {cutoff} {horizon} {len(rows)}\n" + "".join(
            f"{t} {d} {o} {c}\n" for t,d,o,c in rows)
        ordered.update(payload.encode())
        case = name, i, payload
        fields = subprocess.check_output([probe], input=payload.encode()).decode().split()
        if fields[0] != "0":
            assert fields[1:] == ["1"]
            continue
        assert len(fields) == 11
        if len(rows) <= 100:
            truth = incidence.formula(n, horizon, rows, Fraction)
        else:
            coarse = incidence.decimal_reference(n, horizon, rows, 30)
            fine = incidence.decimal_reference(n, horizon, rows, 60)
            with localcontext() as ctx:
                ctx.prec = 60
                for slot, x, y in zip("SF", coarse, fine):
                    e.record("tier", float(abs(x-y)), case, x, y, "<1e-21", "probability", slot)
            truth = tuple(map(Fraction, fine))
        for j, ref in enumerate(truth):
            slot = "SF"[j]
            lo, value, hi = [Fraction(float.fromhex(x)) for x in fields[4+4*j:7+4*j]]
            error = abs(value-ref)
            for metric, magnitude in (("absolute_error", error), ("enclosure_width", hi-lo),
                                      ("relative_error", error/ref if ref else None)):
                if magnitude is None:
                    continue
                key = slot+"."+metric
                expected[key] = report["max_"+metric+"_S_F"][j]
                e.record(key, float(magnitude), case, fields[3+4*j:7+4*j], ref,
                         "containment; width <= 2g/(1-g), g=(12m+8)u",
                         "ratio" if metric == "relative_error" else "probability", slot)
    assert i == 242 and ordered.hexdigest() == report["input_sha256"]
    e.streams["all"] = dict(count=i+1, sha256=ordered.hexdigest())
    return e.finish(expected)


def paired(probe, report):
    e = Evidence("scores")
    grid = list(scores.cases())
    lines = [f"{n} {len(pattern)}\n" + "".join(" ".join(map(str,r))+"\n" for r in pattern)
             for n, pattern in grid]
    e.stream("all", lines)
    assert e.streams["all"]["sha256"] == report["sha256"]
    assert len(grid) == 261 and sum(n for n,_ in grid) == 5052298
    for i, (payload, line) in enumerate(probe_lines(probe, lines)):
        n, pattern = grid[i]
        case = "all", i, payload
        scores.verify(n, pattern, line, dict(weight_abs=0, tier=0))
        rows = []
        weights = [Fraction()] * 8
        for j, (a,b,w,y,ha,hb,label,delay) in enumerate(pattern):
            weight = Fraction(w)*((n-1-j)//len(pattern)+1)
            visible = label and not delay
            both = ha and hb
            paired_row = visible and both
            flags = (1,label,visible,ha,hb,both,paired_row,paired_row and w > 0)
            for k, flag in enumerate(flags):
                if flag:
                    weights[k] += weight
            if paired_row and weight:
                rows.append((a,b,y,weight))
        fields = line.split()
        for j, weight in enumerate(weights):
            actual = float(fields[2*j+1])
            e.record("weight_abs", float(abs(Fraction(actual)-weight)), case, actual,
                     weight, "W*2^-51", "weight", j)
        W = weights[-1]
        if not W:
            continue
        x = sum(w*(Fraction(a)-y)**2 for a,b,y,w in rows)/W
        z = sum(w*(Fraction(b)-y)**2 for a,b,y,w in rows)/W
        logs = scores.log_reference(rows, W, 200)
        coarse = scores.log_reference(rows, W, 100)
        for offset, rule, refs in ((20,"brier",(x,z,x-z)), (30,"log",logs)):
            for j, ref in enumerate(refs):
                start = offset + j*3
                state, mean, radius = fields[start:start+3]
                if state != "1":
                    e.special.setdefault("state."+state, [i, payload, line])
                    continue
                key = rule+"ABD"[j]
                units = "nat" if rule == "log" else "squared probability"
                if rule == "log":
                    e.record("tier", float(abs(ref-coarse[j])), case, coarse[j], ref,
                             float(radius)/10, units, key)
                    error = abs(mp.mpf(float(mean))-ref)
                else:
                    error = abs(Fraction(float(mean))-ref)
                e.record(key, float(error), case, mean, ref, radius, units, key)
                if n == 1:
                    e.record(key+"_leaf", float(error), case, mean, ref, radius, units, key)
                if j < 2 and ref:
                    e.record(key+"_relative", float(error/abs(ref)), case, mean, ref,
                             "absolute radius "+radius, "ratio", key)
    assert len(report["maxima"]) == 18
    return e.finish(report["maxima"])


FAMILIES = dict(interval=intervals, beta=predictions, incidence=risks, scores=paired)


def verify(saved, fresh):
    if saved != fresh:
        raise ValueError("witness, stream or partition mismatch")


def controls(fresh):
    import copy
    key = next(iter(fresh["witnesses"]))
    for field in ("input", "index", "metric", "input_sha256", "error"):
        bad = copy.deepcopy(fresh)
        bad["witnesses"][key][field] = "corrupt"
        try:
            verify(bad, fresh)
        except ValueError:
            continue
        raise AssertionError(field)
    bad = copy.deepcopy(fresh)
    bad["streams"].popitem()
    try:
        verify(bad, fresh)
    except ValueError:
        pass
    else:
        raise AssertionError("missing stream")
    e = Evidence("tie")
    for i in (0,1):
        e.record("zero", 0, ("tie",i,"x"), 1, 1, 0, "exact", "x")
    assert e.finish({"zero":0})["witnesses"]["zero"]["index"] == 0


def main():
    if not __debug__:
        raise RuntimeError("assertions required")
    family, probe, directory, *selected = sys.argv[1:]
    root = Path(directory)
    report = json.loads((root / (family+".json")).read_text())
    path = root / (family+"-witness.json")
    fresh = FAMILIES[family](probe, report)
    count, sha = STREAMS[family]
    assert fresh["streams"]["all"] == dict(count=count, sha256=sha)
    if selected:
        verify(json.loads(path.read_text()), fresh)
        print(json.dumps(fresh["witnesses"][selected[0]], indent=2))
    else:
        controls(fresh)
        path.write_text(json.dumps(fresh, indent=2, allow_nan=False)+"\n", encoding="ascii")
        print(family, len(fresh["witnesses"]), fresh["streams"])


if __name__ == "__main__":
    main()
