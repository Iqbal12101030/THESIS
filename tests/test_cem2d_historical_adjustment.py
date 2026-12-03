"""Python-only regression checks for CEM2D historical adjustment."""
import copy
from pathlib import Path
from types import SimpleNamespace
import unittest
from test_cem2d_core import ROOT
from cem2d_python import legacy_adjustment as l

METHODS={
    "AdjustShore_1234":l.adjust_shore_1234,
    "AdjustShore_Part2":l.adjust_shore_part2,
    "AdjustShore_reducePertcent1":l.adjust_shore_reduce_pertcent1,
}

def state(direction, n, flow, wet, edge=False, sink=False):
    width=height=64
    s=dict(pbEnd=width,ymax=height,CellWidth=100,MaxDist=30,
           counter=0,hit=0,lost=0.0,HaveSinks=int(sink),SinkX=[32],
           X=[30,1 if edge else 32,34],Y=[32,2 if edge else 32,32],
           numCells=[0,n,0],direction=[0,direction,0],
           FlowThroughCell=["?",flow,"?"],DirectionAcrossBorder=["r"]*3,
           ActualVolumeAcross=[150000.0,85000.0,0.0],
           VolumeAcrossBorder=[150000.0,85000.0,0.0],
           VolumeIn=[0.0]*3,VolumeOut=[0.0]*3)
    s["AboveWater"]=[[0]*height for _ in range(width)]
    if wet:
        x,y=s["X"][1],s["Y"][1]
        s["AboveWater"][x][y]=1
    s["Volume"]=[[100000.0]*height for _ in range(width)]
    s["VolumeChange"]=[[0.0]*height for _ in range(width)]
    s["TElevationDomain"]=[[5.0]*height for _ in range(width)]
    return s

def cases():
    for name in METHODS:
        for direction in (1,3,5,7):
            for n in (8,24):
                for flow in ("C","D"):
                    yield state(direction,n,flow,False),name
                    yield state(direction,n,flow,True),name
        for direction in (2,4,6,8):
            yield state(direction,24,"C",True),name
        yield state(1,8,"C",True,sink=True),name
        # Trigger the oldest routine's actual forward jumps at a domain edge.
        yield state(5,8,"C",False,edge=True),name

def run_python(state,name):
    s=SimpleNamespace(**copy.deepcopy(state))
    error = None
    try:
        METHODS[name](s,1)
    except IndexError:
        error = 'IndexOutOfRange'
    return dict(vars(s), __error=error)

class HistoricalAdjustmentTests(unittest.TestCase):
    def test_python_cases(self):
        for i,(s,name) in enumerate(cases()):
            with self.subTest(case=i,name=name):
                result=run_python(s,name)
                expected_error = 'IndexOutOfRange' if s['Y'][1]==2 and name!='AdjustShore_1234' else None
                self.assertEqual(result['__error'],expected_error)

if __name__=="__main__":
    unittest.main()
