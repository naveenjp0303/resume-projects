#!/usr/bin/env python3
"""Reconstructed induction motor classifier, runnable with only Python 3.10+.

This is an illustrative portfolio model, trained on synthetic windows and not
validated for equipment, safety decisions, or maintenance planning.
"""
import argparse
import csv
import json
from collections import deque
from math import exp, isfinite, sqrt
from random import Random
from statistics import mean

WINDOW = 12
SENSORS = ('vibration_mm_s', 'temperature_c', 'current_a', 'speed_rpm')
SCENARIOS = ('healthy', 'bearing', 'cooling', 'overload')


def synthesize(rng, scenario, index, amplitude=1.0, offset=(0, 0, 0, 0)):
    vibration = rng.gauss(1.9, 0.18)
    temperature = rng.gauss(49, 1.3)
    current = rng.gauss(8, 0.45)
    speed = rng.gauss(1460, 9)
    if scenario == 'bearing':
        vibration += (2.7 + index * 0.032) * amplitude
    elif scenario == 'cooling':
        temperature += (14 + index * 0.72) * amplitude
    elif scenario == 'overload':
        temperature += 6 * amplitude
        current += (4 + index * 0.045) * amplitude
        speed -= (108 + index * 0.52) * amplitude
    return tuple(value + bias for value, bias in zip(
        (vibration, temperature, current, speed), offset))


def features(window):
    if len(window) != WINDOW:
        raise ValueError(f'exactly {WINDOW} sensor readings are required')
    vibration, temp, current, speed = zip(*window)
    rms = lambda values: sqrt(mean(value * value for value in values))
    return (
        rms(vibration), mean(temp), (mean(temp[-4:]) - mean(temp[:4])) / 8,
        rms(current), mean(max(0.0, 1460 - value) for value in speed)
    )


def dataset(size, seed):
    rng = Random(seed)
    data = []
    for index in range(size):
        label = index % 2
        scenario = rng.choice(SCENARIOS[1:]) if label else 'healthy'
        offset = tuple(rng.gauss(0, sigma) for sigma in (0.25, 1.9, 0.6, 12))
        amplitude = rng.uniform(0.32, 1.3)
        start = rng.randrange(16)
        readings = [
            synthesize(rng, scenario, timestep, amplitude, offset)
            for timestep in range(start, start + WINDOW)
        ]
        data.append((features(readings), label))
    return data


def sigmoid(score):
    return 1 / (1 + exp(-max(-35, min(35, score))))


def train(rows):
    centers = tuple(mean(column) for column in zip(*(sample for sample, _ in rows)))
    deviations = tuple(
        sqrt(mean((sample[i] - center)**2 for sample, _ in rows)) or 1.0
        for i, center in enumerate(centers)
    )

    def normalize(sample):
        return tuple((v - c) / d for v, c, d in zip(sample, centers, deviations))

    normalized = [(normalize(sample), label) for sample, label in rows]
    bias = 0.0
    weights = [0.0] * len(centers)
    for _ in range(520):
        bias_gradient = 0.0
        gradients = [0.0] * len(weights)
        for sample, label in normalized:
            error = sigmoid(bias + sum(w * v for w, v in zip(weights, sample))) - label
            bias_gradient += error
            for i, value in enumerate(sample):
                gradients[i] += error * value
        bias -= 0.16 * bias_gradient / len(rows)
        weights = [w - 0.16 * (g / len(rows) + 0.007 * w)
                   for w, g in zip(weights, gradients)]

    return lambda sample: sigmoid(bias + sum(w * v for w, v in zip(weights, normalize(sample))))


def evaluate(predict, rows):
    counts = dict(tp=0, tn=0, fp=0, fn=0)
    for sample, label in rows:
        prediction = int(predict(sample) >= 0.5)
        counts[{(1, 1): 'tp', (0, 0): 'tn', (0, 1): 'fp', (1, 0): 'fn'}[
            label, prediction]] += 1
    counts['accuracy'] = round((counts['tp'] + counts['tn']) / len(rows), 4)
    return counts


def load_csv(path):
    out = deque(maxlen=WINDOW)
    with open(path, encoding='utf-8-sig', newline='') as handle:
        rows = csv.DictReader(handle)
        if not set(SENSORS).issubset(rows.fieldnames or ()):
            raise ValueError('CSV must include the four sensor columns: ' + ', '.join(SENSORS))
        for row in rows:
            values = tuple(float(row[key]) for key in SENSORS)
            if not all(isfinite(value) for value in values):
                raise ValueError('readings must be finite numbers')
            out.append(values)
    return list(out)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--csv', help='score the final 12 readings from a demo CSV export')
    cli.add_argument('--scenario', choices=SCENARIOS, default='healthy')
    cli.add_argument('--self-test', action='store_true', help='verify outcomes from fixed seeds')
    args = cli.parse_args()
    model = train(dataset(420, 0x28142F))
    test = evaluate(model, dataset(180, 0xD103AD))
    if args.self_test:
        assert test['accuracy'] > 0.83
        for case in SCENARIOS:
            rng = Random(81)
            readings = [synthesize(rng, case, i) for i in range(WINDOW)]
            score = model(features(readings))
            assert (score >= 0.75) == (case != 'healthy'), (case, score)
    try:
        rng = Random(81)
        samples = load_csv(args.csv) if args.csv else [
            synthesize(rng, args.scenario, i) for i in range(WINDOW)]
        score = model(features(samples))
    except (OSError, ValueError, TypeError) as error:
        cli.error(str(error))
    print(json.dumps({
        'training_data': 'synthetic and not field-validated',
        'holdout': test,
        'fault_score': round(score, 4),
        'demo_flagged': score >= 0.75,
    }, indent=2))


if __name__ == '__main__':
    main()
