"""Find the closest characterized gm/Id point at a specified PVT and length."""
import argparse
import csv
import json
import math
from pathlib import Path


def estimate(rows, kind, length, target, current, corner='tt', temp=27, supply=3.3):
    if not all(math.isfinite(x) and x > 0 for x in (target, current)):
        raise ValueError('Expected positive finite gm/Id and current')
    candidates = [r for r in rows if r['type'] == kind and r['corner'] == corner
                  and float(r['l_um']) == length and float(r['temp_C']) == temp
                  and float(r['vdd_V']) == supply]
    values = [float(r['gm_id_invV']) for r in candidates]
    if not values or not min(values) <= target <= max(values):
        raise ValueError('No characterized point or target outside the sampled gm/Id range')
    best = min(candidates, key=lambda r: abs(float(r['gm_id_invV']) - target))
    return dict(best, estimated_width_um=current/float(best['id_uA_um']), target_current_uA=current)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('kind', choices=['n', 'p'])
    parser.add_argument('--length', type=float, default=1)
    parser.add_argument('--gm-id', type=float, required=True)
    parser.add_argument('--current-ua', type=float, required=True)
    parser.add_argument('--corner', default='tt')
    parser.add_argument('--temp', type=float, default=27)
    parser.add_argument('--supply', type=float, default=3.3)
    args = parser.parse_args()
    path = Path(__file__).parent / 'build/dc/gm_id.csv'
    if not path.exists():
        parser.error('Run make characterize first')
    with path.open() as stream:
        try:
            result = estimate(csv.DictReader(stream), args.kind, args.length, args.gm_id,
                              args.current_ua, args.corner, args.temp, args.supply)
        except ValueError as error:
            parser.error(str(error))
    print(json.dumps(result, indent=2))
