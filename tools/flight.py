"""Create one continuous 175 s camera path for the web player and Blender."""
import json
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import gaussian_filter1d

RATE=8
# Keep the authored spline times and retime only the camera samples.
SOURCE_PERIOD=192
PERIOD=175
def make():
    path=np.array(json.load(open('public/paths.json'))['paths'][0])[:,[0,2,1]]
    # A little smoothing only, retaining the walking route in plan.
    pos=gaussian_filter1d(path,1.45,axis=0)
    pos[:,1]=gaussian_filter1d(path[:,1],3.8)
    dx,dy,dz=np.gradient(gaussian_filter1d(path,6.,axis=0),axis=0).T
    azimuth=np.unwrap(np.arctan2(dx,-dz))
    azimuth-=azimuth[1100]//(np.pi*2)*np.pi*2
    slope=np.arctan2(dy,np.hypot(dx,dz))
    # Slow down at the storefronts. Waypoints use the exact walking route.
    marks=np.array([[19,1000],[23,1080],[27,1133],[31,1167],[35,1195],
      [42,1247],[51,1314],[58,1360],[66,1412],[73,1458],[80,1505],
      [88,1560],[96,1619],[103,1660],[111,1713],[119,1765],[123,1794],[125,1803]])
    route=PchipInterpolator(*marks.T)
    # Slight pans towards selected signs; do not spin to follow a passing door.
    glances=[(1179,-21,13,11),(1220,0,12,10),(1322,-16,8,12),
      (1379,17,5,9),(1402,-22,8,10),(1444,22,6,12),(1492,17,5,12),
      (1541,20,5,11),(1607,-21,6,12),(1641,21,7,12),(1694,-12,9,12),(1745,14,5,12)]
    # Surveyed crests in model coordinates (metres NGF) at 23.5, 30,
    # 42 and 56.5 seconds are 12.0, 15.7, 25.3 and 21.0 m. Ease over
    # them in absolute altitude, then follow the rising street above the signs.
    arches=np.array([[19,13.8,-11],[23.5,16.0,-30],[26,16.9,-24],
        [29.8,19.5,-36],[33.4,17.6,-36],[36,20.5,-18],
        [39.5,28.1,-21],[41.9,29.9,-39],[44.5,27.6,-52],
        [49.1,18.7,-42],[52,20.5,-25],[56.4,25.5,-39],
        [59.3,22.8,-48],[63,16.3,-37],[66,15.1,-32]])
    overflight=CubicSpline(arches[:,0],arches[:,1:],bc_type='clamped')
    heights=np.array([[1380,7.25],[1418,7.28],[1458,6.93],[1509,7.12],
        [1546,7.48],[1580,7.0],[1617,7.2],[1653,6.94],[1702,7.68],
        [1735,7.4],[1767,7.13],[1803,7.48]])
    altitude=PchipInterpolator(*heights.T,extrapolate=False)
    def street(t):
        f=float(route(t));i=int(f);w=f-i
        interp=lambda a:(1-w)*a[i]+w*a[i+1]
        x,y,z=interp(pos)
        height=altitude(max(f,heights[0,0]))
        roof_y,roof_pitch=overflight(min(t,66))
        mix=np.clip((t-61)/5,0,1)
        mix=mix*mix*(3-2*mix)
        y=roof_y*(1-mix)+(y+height)*mix
        yaw=interp(azimuth)
        # Move to the open side at the two long iron brackets near the gate.
        lateral=.44*np.exp(-.5*((f-1264)/8.8)**2)+.37*np.exp(-.5*((f-1332)/8.7)**2)
        x+=lateral*np.cos(yaw);z+=lateral*np.sin(yaw)
        street_pitch=interp(slope)*.54+np.arctan2(2.35-height,7.6)
        tilt=np.deg2rad(roof_pitch)*(1-mix)+street_pitch*mix
        for k,pan,pitch,radius in glances:
            amp=np.exp(-.5*((f-k)/radius)**2)
            yaw+=np.deg2rad(pan)*amp
            tilt+=np.deg2rad(pitch*.58 if k==1220 else -pitch*.69)*amp
        # Blend into the northward climb at the foot of the Grand Degré.
        y+=.29*max(0,t-120)**2
        yaw+=.18*max(0,t-122)**2/9
        tilt+=.155*max(0,t-120)
        return np.array([x,y,z,x+7*np.sin(yaw),y+7*np.tan(tilt),z-7*np.cos(yaw),65.5])
    air=np.array(json.load(open('data/aerial.json')))
    # Join splines by matching both position and derivative at each transition.
    route_end=124
    spline_times=np.r_[np.arange(136,192,4),192,196,200,204,207,209.5,211]
    controls=np.vstack([air[10:],air[:2],[11,20,302,0,52,0,39],
      [-4,15,227,0,44,36,44],[-13,13.1,182,-3,24,98,52],
      [-12,13.5,160,-5,11.4,137,61],street(19)])
    def normalized(q):
        q=np.asarray(q);v=q[3:6]-q[:3];d=np.linalg.norm(v)
        return np.r_[q[:3],v/d,q[6]]
    a=np.array([normalized(q) for q in controls])
    rise_t=[route_end,126,128,131,134,136]
    rise=np.array([normalized(q) for q in [street(route_end),
      [100,41,-36,93,45,-54,62],[101,59,-46,69,67,-65,58],
      [109,91,-67,29,87,-43,53],[94,121,-91,5,94,-14,50],air[10]]])
    start=(normalized(street(route_end))-normalized(street(route_end-.01)))*100
    joint=(a[1]-rise[-2])/6
    end=(normalized(street(19+.01))-normalized(street(19)))*100
    ascent=CubicSpline(rise_t,rise,bc_type=((1,start),(1,joint)))
    outer=CubicSpline(spline_times,a,bc_type=((1,joint),(1,end)))
    def sample(t):
        if 19<=t<route_end:return normalized(street(t))
        if route_end<=t<136:return ascent(t)
        return outer(t if t>=136 else t+SOURCE_PERIOD)
    times=np.linspace(0,SOURCE_PERIOD,PERIOD*RATE,endpoint=False)
    points=np.array([sample(t) for t in times])
    points[:,3:6]=gaussian_filter1d(points[:,3:6],1.9*PERIOD/SOURCE_PERIOD,axis=0,mode='wrap')
    points[:,3:6]*=10/np.linalg.norm(points[:,3:6],axis=1)[:,None]
    points[:,3:6]+=points[:,:3]
    assert np.isfinite(points).all()
    with open('data/flight.json','w') as f:
        json.dump(points.round(6).tolist(),f,separators=(',',':'))
    print('Flight keys',len(points),'rate',RATE,'seconds',PERIOD)
if __name__=='__main__':make()
