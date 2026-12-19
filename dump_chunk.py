"""Usage: python dump_chunk.py <id> <start_idx> <end_idx>  -> prints 'idx|mm:ss|arabic'"""
import json, sys
i, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sys.stdout.reconfigure(encoding='utf-8')
for k, s in enumerate(json.load(open(f'lectures/{i}.ar.json', encoding='utf-8'))['segments'][a:b], a):
    print(f"{k}|{int(s['s'])//60}:{int(s['s'])%60:02d}|{s['ar']}")
