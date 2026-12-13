"""Fit a repeated window group to each contiguous shop elevation.

Reference spacing and heights are model-space estimates from the five
photo-guided elevations in model.documented, not on-site measurements.
"""
from dataclasses import dataclass
from math import floor,log
from statistics import median

@dataclass(frozen=True)
class Pattern:
    name: str
    source: str
    wall: str
    bay: float            # spacing between groups in the reference
    members: int
    step: float           # spacing within a group
    w: float
    h: float
    sill: float
    pitch: float
    depth: float          # typical street to eaves height
    panes: tuple
    fanlight: bool=False

PATTERNS=(
 Pattern('poulard','La Mère Poulard','stone',2.80,1,0,1.23,2.04,3.74,3.26,13.0,(2,3)),
 Pattern('pierre','Auberge Saint-Pierre','stone',2.67,1,0,1.01,1.76,3.87,2.83,9.50,(2,3)),
 Pattern('vieille','La Vieille Auberge','stone',3.48,1,0,1.13,1.85,3.68,2.83,6.80,(2,3)),
 Pattern('sirene','La Sirène','timber',3.82,3,1.05,.805,1.04,4.23,2.58,11.55,(4,4),True),
 Pattern('pierre-pair','Auberge Saint-Pierre','timber',3.32,2,.965,.757,1.63,4.25,2.85,9.97,(1,2)),
 Pattern('mouton-pair','Le Mouton Blanc','timber',3.12,2,.94,.71,1.36,4.03,2.51,8.64,(3,5)),
 Pattern('mouton','Le Mouton Blanc','slate',4.36,3,1.27,.76,1.52,3.73,2.75,9.00,(2,4))
)

def runs(bays):
    """Group adjoining shopfronts. Never continue across a corner or a gap."""
    batch=[]
    for b in bays:
        if batch and (b['j']!=batch[-1]['j']+1 or b['wall']!=batch[-1]['wall']):
            yield batch
            batch=[]
        batch.append(b)
    if batch:
        yield batch

def select(wall,width,height,n):
    candidates=[]
    for pat in PATTERNS:
        if pat.wall!=wall:
            continue
        for groups in range(1,max(2,round(width/1.8)+1)):
            span=width/groups
            # Scale the reference group as a unit, leaving timber posts intact.
            scale=max(.84,min(1.06,span/pat.bay))
            if (pat.members-1)*pat.step*scale+pat.w*scale+.51>span:
                continue
            error=2.7*log(span/pat.bay)**2+1.7*log(height/pat.depth)**2
            error+=.03*abs(groups-n)/n
            candidates.append((error,pat,groups,scale))
    if not candidates: # a narrow slate return can accommodate a pair or a single
        pat=next(p for p in PATTERNS if p.wall==wall)
        return pat,1,.9,2 if width>=2.5 else 1
    _,pat,groups,scale=min(candidates,key=lambda c:c[0])
    return pat,groups,scale,pat.members

def fit(bays):
    width=sum(b['width'] for b in bays)
    grounds=[b['ground'] for b in bays]
    height=median(b['limit']-b['ground'] for b in bays)
    pat,groups,scale,members=select(bays[0]['wall'],width,height,len(bays))
    # Level sills even on a sloping road. Leave room for projecting cornices.
    base=max(max(grounds)+3.57,median(grounds)+pat.sill)
    span=width/groups
    space=median(b['limit'] for b in bays)-base-.23
    rise=pat.h+(.64 if pat.fanlight else 0)
    # A small change in storey height is preferable to clipping the top floor.
    levels=max(1,min(5,1+floor((space-rise*.89)/(pat.pitch*.94))))
    pitch=pat.pitch if levels==1 else max(.94*pat.pitch,min(1.04*pat.pitch,(space-rise)/(levels-1)))
    return pat,groups,span,scale,members,base,pitch

def layout(bays,roof):
    pat,groups,span,scale,members,base,pitch=fit(bays)
    units=[]
    for k in range(groups):
        mid=(k+.5)*span
        centers=[mid+(j-(members-1)*.5)*pat.step*scale for j in range(members)]
        for level in range(6):
            sill=base+level*pitch
            # Check both jambs separately, including sloping gables.
            w=pat.w*scale*(.93 if level>=2 and pat.wall=='stone' else 1)
            top=min(roof(x+side*(w*.5+.19)) for x in centers for side in [-1,1])-.33
            transom=pat.fanlight and top-sill>=pat.h+.64
            nominal=pat.h*(.90 if level>=2 or (level and pat.name=='mouton') else 1.)
            h=min(nominal,top-sill-(.64 if transom else 0))
            if h<nominal*.83:
                break
            for x in centers:
                shutter=(pat.name in ('vieille','pierre') and span>2.07*w+.5)
                units.append(dict(x=x,sill=sill,w=w,h=h,level=level,transom=transom,shutter=shutter))
    return pat,units
