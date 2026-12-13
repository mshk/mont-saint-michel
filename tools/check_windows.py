"""Checks estimated shop elevations before exporting to Blender."""
import json
from math import isfinite
from collections import Counter
from window_fit import PATTERNS

def check():
    walls=json.load(open('data/window-layouts.json'))
    shops=json.load(open('data/shops.json'))
    refs={p.source for p in PATTERNS}
    ids={r['id'] for r in shops if r['name'] in refs}
    all_bays=[b for r in walls for b in r['bays']]
    assert len(set(all_bays))==len(all_bays)
    assert not set(all_bays)&ids
    assert all(r['id'] in all_bays or r['id'] in ids for r in shops)
    totals=Counter()
    for r in walls:
        openings=r['openings']
        if not openings:
            assert r['source'] is None
            continue
        assert r['source'] in refs
        totals[r['source']]+=len(openings)
        for q in openings:
            assert all(isfinite(c) for c in q['center'])
            edge=q['w']*1.005+.15 if q['shutter'] else q['w']/2+.19
            assert edge<q['x']<r['width']-edge
            high=q['sill']+q['h']+(.64 if q['transom'] else 0)+.15
            assert q['sill']>=r['ground']+3.56 and high<q['roof']
            for t in openings:
                if q is t:continue
                dx=abs(t['x']-q['x'])
                if q['level']==t['level']:
                    assert q['sill']==t['sill']
                    assert dx>q['w']+.15
                    if q['shutter']:assert dx>edge*2
                if t['level']>q['level'] and dx<.01:assert high<t['sill']-.15
            if q['level']>0:assert any(t['x']==q['x'] and t['level']==0 for t in openings)
    print('Main openings by reference:',totals)
    print('Buildings:',len(set(r['building'] for r in walls if r['openings'])))
    print('Estimated shop fronts:',len([s for s in shops if any(s['id'] in r['bays'] and r['openings'] for r in walls)]))
if __name__=='__main__':check()
