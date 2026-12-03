# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
"""Inactive optional scientific routines; do not enable in the baseline timestep."""
import math
from .model import PI, _grid_at, _raise_positive, rand_zero_to_one

def find_nearest_beach(s, j):
    s.MinDistanceToBeach[j] = s.BigDistanceToBeach
    full = s.counter % s.TimeToSweepFullBeach == 0
    start = 0 if full else max(0, s.ClosestBeach[j] - s.LookDist)
    stop = s.TotalBeachCells + 1 if full else min(s.TotalBeachCells, s.ClosestBeach[j] + s.LookDist)
    for i in range(start, stop):
        dy = (s.Y[i]-s.YRock[j]-1)*s.CellWidth if s.Y[i]!=s.YRock[j] else s.CellWidth
        dx = abs(s.X[i]-s.XRock[j])*s.CellWidth
        s.DistanceToBeach[j] = math.sqrt(dx*dx+dy*dy)
        if s.DistanceToBeach[j] < s.MinDistanceToBeach[j]:
            s.MinDistanceToBeach[j] = s.DistanceToBeach[j]
            s.ClosestBeach[j] = i


def weather_rock(s, j):
    x,y = s.XRock[j],s.YRock[j]
    rock,sand,kind = s.PercentFullRock,s.PercentFullSand,s.TypeOfRock[x][y]
    rate = 0.0
    if kind in ("s","f") and s.MinDistanceToBeach[j]/s.CellWidth <= s.NoWeathering:
        rate = (s.SlowWeatherCoeff if kind=="s" else s.FastWeatherCoeff)*math.exp(-s.MinDistanceToBeach[j]/s.CellWidth)
    amount = s.AmountWeathered[j] = ((rate*s.TimeStepValue)/365)/s.CellWidth
    cliff = s.CliffHeight/s.DepthShoreface
    if rock[x][y]>=amount:
        rock[x][y]-=amount
        sand[x][y]+=amount+amount*cliff*(1-s.PercentFineFast)
        if rock[x][y]<s.MaxFillCell:
            s.AllRock[x][y]=0
    elif rock[x][y]<amount:
        bx,by=s.XRockBehind[j],s.YRockBehind[j]
        if rock[x][y]+rock[bx][by]>=amount:
            s.AllRock[bx][by]=0
            rest=amount-rock[x][y]
            rock[bx][by]-=rest
            sand[bx][by]+=rest+rest*cliff*(1-s.CurrentPercentFine)
            sand[x][y]+=rock[x][y]+rock[x][y]*cliff*(1-s.CurrentPercentFine)
            rock[x][y]=0.0
        else:
            raise ValueError("Original PauseRun: insufficient rock")
    if sand[x][y]<0:
        sand[x][y]=0.0
    if amount>0 and kind=="f":
        sand[s.X[s.ClosestBeach[j]]][s.Y[s.ClosestBeach[j]]]-=s.PercentFineFast*amount
    if amount>0 and kind=="s":
        sand[s.X[s.ClosestBeach[j]]][s.Y[s.ClosestBeach[j]]]-=s.PercentFineSlow*amount


def rock_calculations(s):
    s.CurrentPercentFine=0
    for j in range(s.TotalRockCells+1):
        find_nearest_beach(s,j)
        weather_rock(s,j)
        kind=s.TypeOfRock[s.XRock[j]][s.YRock[j]]
        if kind=="f":
            s.CurrentPercentFine=s.PercentFineFast
        elif kind=="s":
            s.CurrentPercentFine=s.PercentFineSlow
        else:
            raise ValueError("Original Rock Calculation dialog: unknown rock type")
        # RemoveFines is empty in the original source.


def _slope(angle):
    if angle==0.0:
        return 0.00001
    if abs(angle)==90.0:
        return 9999.9
    return abs(math.tan(angle))


def _next_intercept(x,y,slope,xsign):
    ny=math.ceil(y)-1
    nx=math.floor(x)+1 if xsign>0 else math.ceil(x-1)
    xd=x+(y-ny)*slope*xsign
    dd=_raise_positive((xd-x)*(xd-x)+(ny-y)*(ny-y),0.5)
    ys=y-abs(nx-x)/slope
    ds=_raise_positive((nx-x)*(nx-x)+(ys-y)*(ys-y),0.5)
    if dd<ds:
        return xd,ny,math.floor(xd),ny-1
    return nx,ys,nx+(xsign-1)//2,math.floor(ys)


def get_overwash_depth(s,xin,yin,xinfl,yinfl,ishore):
    wet=s.AboveWater
    if s.OWType==0:
        yd=yin
        depth=_grid_at(s.TElevationCS,xin,yd)
        while depth<0 and yd>0:
            depth=_grid_at(s.TElevationCS,xin,yd)
            yd-=1
        return 6.0 if depth==s.DepthShoreface else depth
    if s.OWType!=1:
        raise ValueError("Original PauseRun: invalid OWType")
    x,y=xinfl,yinfl
    slope=_slope(s.SurroundingAngle[ishore])
    sign=1 if s.SurroundingAngle[ishore]>0 else -1
    back=False
    xt=yt=0
    while not back and 1<x<s.pbEnd and y>1:
        x,y,xt,yt=_next_intercept(x,y,slope,sign)
        if _grid_at(wet,xt,yt)>0:
            back=True
    bi=-1
    for i in range(2,s.TotalBeachCells-1):
        if s.Y[i]==yt and s.X[i]==xt:
            bi=i
            break
    if not back:
        depth=s.DepthShoreface
    else:
        dy=yinfl-yt-wet[xt][yt]
        dx=xinfl-xt-0.5
        distance=_raise_positive(dy*dy+dx*dx,0.5)
        if bi==-1:
            depth=distance/2*s.ShorefaceSlope*s.CellWidth
        else:
            angle=0.0
            for j in range(-1,2):
                angle+=s.SurroundingAngle[bi+j]
            angle/=5
            if abs(angle)>PI/4.0:
                angle=PI/4.0
            sine=math.sin(PI/2.0-abs(s.SurroundingAngle[ishore]+angle))
            depth=distance*sine/(1+sine)
    return max(s.OWMinDepth,min(s.DepthShoreface,depth))


def do_overwash(s,xfrom,yfrom,xto,yto,xintto,yintto,widthin,ishore):
    depth=get_overwash_depth(s,xto,yto,xintto,yintto,ishore)
    need=s.MaxOver if depth==s.DepthShoreface else (s.CritBWidth-widthin)/s.CellWidth/(1-depth/s.DepthShoreface)
    if need<=s.MaxOver:
        shore=need*depth/s.DepthShoreface
        bb=need
    else:
        shore=s.MaxOver*depth/s.DepthShoreface
        bb=s.MaxOver
    s.Volume[xto][yto]+=bb*s.CellWidth*s.DepthShelf[xto][yto]
    s.Volume[xfrom][yfrom]-=shore*s.CellWidth*s.DepthShelf[xfrom][yfrom]


def check_overwash(s,icheck):
    a=s.SurroundingAngle[icheck]
    slope,sign=_slope(a),1 if a>0 else -1
    wet=s.AboveWater
    ix,iy=s.X[icheck],s.Y[icheck]
    if _grid_at(wet,ix,iy-1)==1 or (_grid_at(wet,ix-1,iy)==1 and _grid_at(wet,ix+1,iy)==1):
        yin,xin=iy+wet[ix][iy],ix+0.5
    elif _grid_at(wet,ix-1,iy)==1:
        yin,xin=iy+0.5,ix+wet[ix][iy]
    elif _grid_at(wet,ix+1,iy)==1:
        yin,xin=iy+0.5,ix+1.0-wet[ix][iy]
    else:
        return
    x,y=xin,yin
    distance=0.0
    all_beach=False
    def width(xint,yint):
        return s.CellWidth*_raise_positive((yint-yin)*(yint-yin)+(xint-xin)*(xint-xin),0.5)
    while distance<s.CritBWidth and 0<x<s.pbEnd and y>1:
        x,y,xt,yt=_next_intercept(x,y,slope,sign)
        distance=_raise_positive((y-yin)*(y-yin)+(x-xin)*(x-xin),0.5)*s.CellWidth
        if xt>=0 and yt>=0 and wet[xt][yt]==1:
            all_beach=True
        # AllBeach is an int array; C# char 'n' is numeric 110.
        if xt>=0 and yt>=0 and s.AllBeach[xt][yt]==ord("n") and all_beach:
            return
        if xt>=0 and yt>=0 and s.AllBeach[xt][yt]==0 and all_beach:
            if _grid_at(wet,xt,yt+1)==1:
                yi=yt+1-wet[xt][yt]
                xi=xin+(yin-yi)*sign*slope
                measured=s.CritBWidth if xi>xt+1.0 or xi<xt else width(xi,yi)
            elif _grid_at(wet,xt-1,yt)==1:
                xi=xt+wet[xt][yt]
                yi=yin-abs(xin-xi)/slope
                measured=s.CritBWidth if yi<yt else width(xi,yi)
            elif _grid_at(wet,xt+1,yt)==1:
                xi=xt+1-wet[xt][yt]
                yi=yin-abs(xin-xi)/slope
                measured=s.CritBWidth if yi<yt else width(xi,yi)
            elif _grid_at(wet,xt,yt-1)==1:
                yi=yt+wet[xt][yt]
                xi=xin+(yin-yi)*sign*slope
                measured=s.CritBWidth if xi>xt+1.0 or xi<xt else width(xi,yi)
            elif wet[xt][yt]>0:
                xi,yi=x,y
                measured=width(xi,yi)
            else:
                xi,yi=x,y
                measured=s.CritBWidth-s.CellWidth
            distance=measured
            if measured<s.CritBWidth:
                do_overwash(s,ix,iy,xt,yt,xi,yi,measured,icheck)
                s.OWflag=1
                return


def check_overwash_sweep(s,draw=rand_zero_to_one):
    sign=draw()*2>1
    s.OWflag=0
    for i in range(s.TotalBeachCells-1):
        ii=i if sign else s.TotalBeachCells-1-i
        if abs(s.SurroundingAngle[ii])<s.OverwashLimit/(180/PI) and s.InShadow[ii]=="n":
            check_overwash(s,ii)
