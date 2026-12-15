"""Compute-only price scenarios. Values are USD and decimal tokens/parameters."""

import argparse
import math


RATES = {'h100-sxm':4.39, 'h200':5.29, 'b200':8.99, 'b300':9.29}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gpu',choices=RATES,default='b200')
    parser.add_argument('--hourly',type=float,help='Actual USD per GPU-hour quote')
    parser.add_argument('--budget',type=float,default=50)
    parser.add_argument('--gpus',type=int,default=8)
    parser.add_argument('--params-b',type=float,default=8,help='Dense parameter count in billions')
    parser.add_argument('--tokens-per-parameter',type=float,default=20)
    parser.add_argument('--tokens-per-sec-per-gpu',type=float,help='Measured end-to-end training throughput, divided by GPU count')
    args=parser.parse_args()
    rate=RATES[args.gpu] if args.hourly is None else args.hourly
    if args.gpus<1 or any(not math.isfinite(v) or v<=0 for v in (rate,args.budget,args.params_b,args.tokens_per_parameter)):
        parser.error('Use positive, finite inputs.')
    speed=args.tokens_per_sec_per_gpu
    if speed is None:
        if args.gpu!='b200':
            parser.error('Supply measured --tokens-per-sec-per-gpu for this hardware.')
        speed=30411*8/args.params_b
        print('Scenario uses the NVIDIA 8-GPU FP8 8B reference and an inverse-parameter extrapolation for other sizes.')
    if not math.isfinite(speed) or speed<=0:
        parser.error('Throughput must be positive and finite.')
    gpu_hours=args.budget/rate
    target=args.params_b*1e9*args.tokens_per_parameter
    print(f'Aggregate GPU-hours: {gpu_hours:,.2f}')
    print(f'Elapsed minutes on {args.gpus} GPUs: {60*gpu_hours/args.gpus:,.1f}')
    print(f'Budgeted training tokens: {gpu_hours*3600*speed:,.0f}')
    print(f'Reference tokens: {target:,.0f}')
    print(f'Reference compute charge: ${target/(3600*speed)*rate:,.0f}')
    print('Assumes the stated speed at the requested GPU count. Storage, startup, evaluation and retries use additional budget.')


if __name__=='__main__':
    main()
