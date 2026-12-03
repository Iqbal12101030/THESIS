# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
"""Inactive historical shoreline-adjustment variants, not part of the baseline."""
import math


class _LegacyJump(Exception):
    """Preserve the archived forward goto labels in AdjustShore_1234."""
    def __init__(self, label):
        self.label = label


def _legacy_index(index):
    if index < 0:
        raise IndexError("Negative CEM2D array index")
    return index


def _legacy_log(x):
    if x == 0:
        return -math.inf
    if x < 0:
        return math.nan
    return math.log(x)


def _negative_infinity(x):
    return x == -math.inf



def adjust_shore_1234(st, i):
    """Direct historical transcription of archived C# lines 13889–16680."""
    if st.FlowThroughCell[_legacy_index(i)] == 'L':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i - 1)]
    if st.FlowThroughCell[_legacy_index(i)] == 'C':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
        st.VolumeOut[_legacy_index(i)] = - st.ActualVolumeAcross[_legacy_index(i - 1)]
    if st.FlowThroughCell[_legacy_index(i)] == 'D':
        st.VolumeIn[_legacy_index(i)] = - st.ActualVolumeAcross[_legacy_index(i - 1)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
    if st.FlowThroughCell[_legacy_index(i)] == 'R':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i - 1)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
    DeltaArea = ( ( st.VolumeIn[_legacy_index(i)] - st.VolumeOut[_legacy_index(i)] ) / 100 )
    if DeltaArea != 0:
        firstDeltaArea = DeltaArea / ( (9000 // st.CellWidth) )
        block_Count = [0.0] * 200
        blockCount = 0
        blocks = 0
        block_Count[:] = [0.0] * len(block_Count)
        block_Count[_legacy_index(0)] = 0
        if math.isinf ( st.TElevationDomain[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] ) or _negative_infinity ( st.TElevationDomain[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] ):
            pass
        if st.numCells[_legacy_index(i)] <= 20:
            if st.direction[_legacy_index(i)] == 1:
                a = 0
                j = 1
                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                    a = 1
                if st.numCells[_legacy_index(i)] - a <= 0:
                    firstDeltaArea = 0
                else:
                    firstDeltaArea /= st.numCells[_legacy_index(i)] - a
                Count_1 = st.numCells[_legacy_index(i)] - a
                leftovers = 0
                z = a
                aa = a
                while aa < st.numCells[_legacy_index(i)]:
                    try:
                        if st.Y[_legacy_index(i)] + aa > st.ymax - 1 or st.Y[_legacy_index(i)] + aa < 0:
                            leftovers += abs ( firstDeltaArea )
                            raise _LegacyJump("get_out_1")
                        if st.X[_legacy_index(i)] < 0 or st.X[_legacy_index(i)] > st.pbEnd - 1:
                            stop = 1
                        if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + aa)] == 0:
                            st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + aa)] += firstDeltaArea
                        else:
                            leftovers += abs ( firstDeltaArea )
                    except _LegacyJump as jump:
                        if jump.label != "get_out_1":
                            raise
                    z += 1
                    aa += 1
                blocks = 0
                while Count_1 < 80:
                    xHolder = st.X[_legacy_index(i)] + blocks + 1
                    yHolder = st.Y[_legacy_index(i)] + st.numCells[_legacy_index(i)] - a
                    h = 0
                    c = 0
                    while c <= ( blocks + 1 ):
                        try:
                            if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                h += 1
                                raise _LegacyJump("y_out_1")
                            if xHolder < 0 or xHolder > st.pbEnd - 1:
                                if xHolder < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder > st.pbEnd - 1:
                                        xHolder = 0
                            if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                Count_1 += 1
                                h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_1":
                                raise
                        blockCount += 1
                        c += 1
                    yHolder = yHolder + h - 1
                    h = 1
                    d = 1
                    while d <= ( ( blocks + 1 ) * 2 ):
                        try:
                            if yHolder > st.ymax - 1 or yHolder < 0:
                                h += 1
                                raise _LegacyJump("y_out_2")
                            if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                if xHolder - h < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder - h > st.pbEnd - 1:
                                        xHolder = 0
                                h = 0
                            if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                Count_1 += 1
                                h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_2":
                                raise
                        blockCount += 1
                        d += 1
                    xHolder = xHolder - h + 1
                    h = 1
                    e = 1
                    while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                        try:
                            if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                h += 1
                                raise _LegacyJump("y_out_3")
                            if xHolder < 0 or xHolder > st.pbEnd - 1:
                                if xHolder < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder > st.pbEnd - 1:
                                        xHolder = 0
                            if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                Count_1 += 1
                                h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_3":
                                raise
                        blockCount += 1
                        e += 1
                    yHolder = yHolder - h + 1
                    h = 1
                    f = 1
                    while f <= ( blocks + 1 ) * 2:
                        try:
                            if yHolder > st.ymax - 1 or yHolder < 0:
                                h += 1
                                raise _LegacyJump("y_out_4")
                            if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                if xHolder + h < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder + h > st.pbEnd - 1:
                                        xHolder = 0
                                h = 0
                            if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                Count_1 += 1
                                h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_4":
                                raise
                        blockCount += 1
                        f += 1
                    xHolder = xHolder + h - 1
                    h = 1
                    g = 1
                    while g <= blocks + 1 + ( st.numCells[_legacy_index(i)] - a ) - 2:
                        try:
                            if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                h += 1
                                raise _LegacyJump("y_out_5")
                            if xHolder < 0 or xHolder > st.pbEnd - 1:
                                if xHolder < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder > st.pbEnd - 1:
                                        xHolder = 0
                            if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                Count_1 += 1
                                h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_5":
                                raise
                        blockCount += 1
                        g += 1
                    block_Count[_legacy_index(j)] = blockCount
                    blockCount += 1
                    j += 1
                    blocks += 1
                if ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers ) < 0:
                    posNeg = - 1
                else:
                    posNeg = 1
                extraDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                totalDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                A = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                P = 1
                t = blocks
                decayRate = ( _legacy_log ( A / P ) ) / t
                emptyflag = 0
                blockCount = 0
                j = 0
                blocks = 0
                while ( totalDeltaArea > 0 ) and ( emptyflag == 0 ):
                    xHolder = st.X[_legacy_index(i)] + blocks + 1
                    yHolder = st.Y[_legacy_index(i)] + st.numCells[_legacy_index(i)] - a
                    j += 1
                    h = 0
                    if blocks <= t:
                        extraDeltaArea = abs ( ( totalDeltaArea * decayRate ) / st.numCells[_legacy_index(i)] )
                    if extraDeltaArea == 0:
                        extraDeltaArea = totalDeltaArea
                    if ( math.isinf ( extraDeltaArea ) ) or ( _negative_infinity ( extraDeltaArea ) ):
                        pass
                    c = 0
                    while c <= ( blocks + 1 ):
                        try:
                            if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                h += 1
                                raise _LegacyJump("y_out_1a")
                            if xHolder < 0 or xHolder > st.pbEnd - 1:
                                if xHolder < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder > st.pbEnd - 1:
                                        xHolder = 0
                            if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                if totalDeltaArea <= extraDeltaArea:
                                    st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += totalDeltaArea * posNeg
                                    totalDeltaArea = 0
                                    emptyflag = 1
                                    h += 1
                                    break
                                else:
                                    st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += extraDeltaArea * posNeg
                                    totalDeltaArea -= extraDeltaArea
                                    h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_1a":
                                raise
                        blockCount += 1
                        c += 1
                    if totalDeltaArea <= 0:
                        emptyflag = 1
                        break
                    yHolder = yHolder + h - 1
                    h = 1
                    d = 1
                    while d <= ( ( blocks + 1 ) * 2 ):
                        try:
                            if yHolder > st.ymax - 1 or yHolder < 0:
                                h += 1
                                raise _LegacyJump("y_out_2a")
                            if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                if xHolder - h < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder - h > st.pbEnd - 1:
                                        xHolder = 0
                                h = 0
                            if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                if totalDeltaArea <= extraDeltaArea:
                                    st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                    totalDeltaArea = 0
                                    emptyflag = 1
                                    h += 1
                                    break
                                else:
                                    st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                    totalDeltaArea -= extraDeltaArea
                                    h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_2a":
                                raise
                        blockCount += 1
                        d += 1
                    if totalDeltaArea <= 0:
                        emptyflag = 1
                        break
                    xHolder = xHolder - h + 1
                    h = 1
                    e = 1
                    while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                        try:
                            if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                h += 1
                                raise _LegacyJump("y_out_3a")
                            if xHolder < 0 or xHolder > st.pbEnd - 1:
                                if xHolder < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder > st.pbEnd - 1:
                                        xHolder = 0
                            if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                if totalDeltaArea <= extraDeltaArea:
                                    st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += totalDeltaArea * posNeg
                                    totalDeltaArea = 0
                                    emptyflag = 1
                                    h += 1
                                    break
                                else:
                                    st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += extraDeltaArea * posNeg
                                    totalDeltaArea -= extraDeltaArea
                                    h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_3a":
                                raise
                        blockCount += 1
                        e += 1
                    if totalDeltaArea <= 0:
                        emptyflag = 1
                        break
                    yHolder = yHolder - h + 1
                    h = 1
                    f = 1
                    while f <= ( blocks + 1 ) * 2:
                        try:
                            if yHolder > st.ymax - 1 or yHolder < 0:
                                h += 1
                                raise _LegacyJump("y_out_4a")
                            if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                if xHolder + h < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder + h > st.pbEnd - 1:
                                        xHolder = 0
                                h = 0
                            if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                if totalDeltaArea <= extraDeltaArea:
                                    st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                    totalDeltaArea = 0
                                    emptyflag = 1
                                    h += 1
                                    break
                                else:
                                    st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                    totalDeltaArea -= extraDeltaArea
                                    h += 1
                            else:
                                h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_4a":
                                raise
                        blockCount += 1
                        f += 1
                    if totalDeltaArea <= 0:
                        emptyflag = 1
                        break
                    xHolder = xHolder + h - 1
                    h = 1
                    g = 1
                    while g <= blocks + 1 + ( st.numCells[_legacy_index(i)] - a ) - 2:
                        try:
                            if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                h += 1
                                raise _LegacyJump("y_out_5a")
                            if xHolder < 0 or xHolder > st.pbEnd - 1:
                                if xHolder < 0:
                                    xHolder = st.pbEnd - 1
                                else:
                                    if xHolder > st.pbEnd - 1:
                                        xHolder = 0
                            if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                if totalDeltaArea <= extraDeltaArea:
                                    st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += totalDeltaArea * posNeg
                                    totalDeltaArea = 0
                                    emptyflag = 1
                                    h += 1
                                    break
                                else:
                                    st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += extraDeltaArea * posNeg
                                    totalDeltaArea -= extraDeltaArea
                                    h += 1
                        except _LegacyJump as jump:
                            if jump.label != "y_out_5a":
                                raise
                        blockCount += 1
                        g += 1
                    if totalDeltaArea <= 0:
                        emptyflag = 1
                        break
                    blocks += 1
            else:
                if st.direction[_legacy_index(i)] == 5:
                    a = 0
                    j = 1
                    if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                        a = 1
                    if st.numCells[_legacy_index(i)] - a <= 0:
                        firstDeltaArea = 0
                    else:
                        firstDeltaArea /= st.numCells[_legacy_index(i)] - a
                    Count_1 = st.numCells[_legacy_index(i)] - a
                    leftovers = 0
                    z = a
                    aa = a
                    while aa < st.numCells[_legacy_index(i)]:
                        try:
                            if st.Y[_legacy_index(i)] - aa > st.ymax - 1 or st.Y[_legacy_index(i)] - aa < 0:
                                leftovers += abs ( firstDeltaArea )
                                raise _LegacyJump("get_out_2")
                            if st.X[_legacy_index(i)] < 0 or st.X[_legacy_index(i)] > st.pbEnd - 1:
                                stop = 1
                            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - aa)] == 0:
                                st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - aa)] += firstDeltaArea
                            else:
                                leftovers += abs ( firstDeltaArea )
                        except _LegacyJump as jump:
                            if jump.label != "get_out_2":
                                raise
                        z += 1
                        aa += 1
                    blockCount = 0
                    blocks = 0
                    while Count_1 < 80:
                        xHolder = st.X[_legacy_index(i)] + blocks + 1
                        yHolder = st.Y[_legacy_index(i)] - a
                        h = 0
                        c = 0
                        while c <= ( blocks + 1 ):
                            try:
                                if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_6")
                                if xHolder < 0 or xHolder > st.pbEnd - 1:
                                    if xHolder < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder > st.pbEnd - 1:
                                            xHolder = 0
                                if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                    Count_1 += 1
                                    h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_6":
                                    raise
                            blockCount += 1
                            c += 1
                        yHolder = yHolder + h - 1
                        h = 1
                        d = 1
                        while d <= ( ( blocks + 1 ) * 2 ):
                            try:
                                if yHolder > st.ymax - 1 or yHolder < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_7")
                                if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                    if xHolder - h < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder - h > st.pbEnd - 1:
                                            xHolder = 0
                                    h = 0
                                if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                    Count_1 += 1
                                    h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_7":
                                    raise
                            blockCount += 1
                            d += 1
                        xHolder = xHolder - h + 1
                        h = 1
                        e = 1
                        while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                            try:
                                if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_8")
                                if xHolder < 0 or xHolder > st.pbEnd - 1:
                                    if xHolder < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder > st.pbEnd - 1:
                                            xHolder = 0
                                if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                    Count_1 += 1
                                    h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_8":
                                    raise
                            blockCount += 1
                            e += 1
                        yHolder = yHolder - h + 1
                        h = 1
                        f = 1
                        while f <= ( blocks + 1 ) * 2:
                            try:
                                if yHolder > st.ymax - 1 or yHolder < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_9")
                                if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                    if xHolder + h < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder + h > st.pbEnd - 1:
                                            xHolder = 0
                                    h = 0
                                if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                    Count_1 += 1
                                    h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_9":
                                    raise
                            blockCount += 1
                            f += 1
                        xHolder = xHolder + h - 1
                        h = 1
                        g = 1
                        while g <= blocks + 1 + ( st.numCells[_legacy_index(i)] - a ) - 2:
                            try:
                                if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_10")
                                if xHolder < 0 or xHolder > st.pbEnd - 1:
                                    if xHolder < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder > st.pbEnd - 1:
                                            xHolder = 0
                                if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                    Count_1 += 1
                                    h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_10":
                                    raise
                            blockCount += 1
                            g += 1
                        block_Count[_legacy_index(j)] = blockCount
                        blockCount += 1
                        j += 1
                        blocks += 1
                    if ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers ) < 0:
                        posNeg = - 1
                    else:
                        posNeg = 1
                    extraDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                    totalDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                    A = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                    P = 1
                    t = blocks
                    decayRate = ( _legacy_log ( A / P ) ) / t
                    emptyflag = 0
                    j = 0
                    blockCount = 0
                    blocks = 0
                    while ( totalDeltaArea > 0 ) and ( emptyflag == 0 ):
                        xHolder = st.X[_legacy_index(i)] + blocks + 1
                        yHolder = st.Y[_legacy_index(i)] - a
                        h = 0
                        j += 1
                        if blocks <= t:
                            extraDeltaArea = abs ( ( totalDeltaArea * decayRate ) / st.numCells[_legacy_index(i)] )
                        if extraDeltaArea == 0:
                            extraDeltaArea = totalDeltaArea
                        if ( math.isinf ( extraDeltaArea ) ) or ( _negative_infinity ( extraDeltaArea ) ):
                            pass
                        c = 0
                        while c <= ( blocks + 1 ):
                            try:
                                if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_6a")
                                if xHolder < 0 or xHolder > st.pbEnd - 1:
                                    if xHolder < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder > st.pbEnd - 1:
                                            xHolder = 0
                                if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                    if totalDeltaArea <= extraDeltaArea:
                                        st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += totalDeltaArea * posNeg
                                        totalDeltaArea = 0
                                        emptyflag = 1
                                        h += 1
                                        break
                                    else:
                                        st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += extraDeltaArea * posNeg
                                        totalDeltaArea -= extraDeltaArea
                                        h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_6a":
                                    raise
                            blockCount += 1
                            c += 1
                        if totalDeltaArea <= 0:
                            emptyflag = 1
                            break
                        yHolder = yHolder + h - 1
                        h = 1
                        d = 1
                        while d <= ( ( blocks + 1 ) * 2 ):
                            try:
                                if yHolder > st.ymax - 1 or yHolder < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_7a")
                                if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                    if xHolder - h < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder - h > st.pbEnd - 1:
                                            xHolder = 0
                                    h = 0
                                if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                    if totalDeltaArea <= extraDeltaArea:
                                        st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                        totalDeltaArea = 0
                                        emptyflag = 1
                                        h += 1
                                        break
                                    else:
                                        st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                        totalDeltaArea -= extraDeltaArea
                                        h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_7a":
                                    raise
                            blockCount += 1
                            d += 1
                        if totalDeltaArea <= 0:
                            emptyflag = 1
                            break
                        xHolder = xHolder - h + 1
                        h = 1
                        e = 1
                        while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                            try:
                                if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_8a")
                                if xHolder < 0 or xHolder > st.pbEnd - 1:
                                    if xHolder < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder > st.pbEnd - 1:
                                            xHolder = 0
                                if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                    if totalDeltaArea <= extraDeltaArea:
                                        st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += totalDeltaArea * posNeg
                                        totalDeltaArea = 0
                                        emptyflag = 1
                                        h += 1
                                        break
                                    else:
                                        st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - e)] += extraDeltaArea * posNeg
                                        totalDeltaArea -= extraDeltaArea
                                        h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_8a":
                                    raise
                            blockCount += 1
                            e += 1
                        if totalDeltaArea <= 0:
                            emptyflag = 1
                            break
                        yHolder = yHolder - h + 1
                        h = 1
                        f = 1
                        while f <= ( blocks + 1 ) * 2:
                            try:
                                if yHolder > st.ymax - 1 or yHolder < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_9a")
                                if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                    if xHolder + h < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder + h > st.pbEnd - 1:
                                            xHolder = 0
                                    h = 0
                                if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                    if totalDeltaArea <= extraDeltaArea:
                                        st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                        totalDeltaArea = 0
                                        emptyflag = 1
                                        h += 1
                                        break
                                    else:
                                        st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                        totalDeltaArea -= extraDeltaArea
                                        h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_9a":
                                    raise
                            blockCount += 1
                            f += 1
                        if totalDeltaArea <= 0:
                            emptyflag = 1
                            break
                        xHolder = xHolder + h - 1
                        h = 1
                        g = 1
                        while g <= blocks + 1 + ( st.numCells[_legacy_index(i)] - a ) - 2:
                            try:
                                if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                    h += 1
                                    raise _LegacyJump("y_out_10a")
                                if xHolder < 0 or xHolder > st.pbEnd - 1:
                                    if xHolder < 0:
                                        xHolder = st.pbEnd - 1
                                    else:
                                        if xHolder > st.pbEnd - 1:
                                            xHolder = 0
                                if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                    if totalDeltaArea <= extraDeltaArea:
                                        st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += totalDeltaArea * posNeg
                                        totalDeltaArea = 0
                                        emptyflag = 1
                                        h += 1
                                        break
                                    else:
                                        st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += extraDeltaArea * posNeg
                                        totalDeltaArea -= extraDeltaArea
                                        h += 1
                                else:
                                    h += 1
                            except _LegacyJump as jump:
                                if jump.label != "y_out_10a":
                                    raise
                            blockCount += 1
                            g += 1
                        if totalDeltaArea <= 0:
                            emptyflag = 1
                            break
                        blocks += 1
                else:
                    if st.direction[_legacy_index(i)] == 3:
                        a = 0
                        j = 1
                        leftovers = 0
                        if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                            a = 1
                        if st.numCells[_legacy_index(i)] - a <= 0:
                            firstDeltaArea = 0
                        else:
                            firstDeltaArea /= st.numCells[_legacy_index(i)] - a
                        Count_1 = st.numCells[_legacy_index(i)] - a
                        z = a
                        aa = a
                        while aa < st.numCells[_legacy_index(i)]:
                            try:
                                if st.Y[_legacy_index(i)] > st.ymax - 1 or st.Y[_legacy_index(i)] < 0:
                                    leftovers += abs ( firstDeltaArea )
                                    raise _LegacyJump("get_out_3")
                                if st.X[_legacy_index(i)] + z < 0 or st.X[_legacy_index(i)] + z > st.pbEnd - 1:
                                    if st.X[_legacy_index(i)] + z < 0:
                                        z = st.pbEnd - 1
                                    else:
                                        if st.X[_legacy_index(i)] + z > st.pbEnd - 1:
                                            z = 0
                                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + z)][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                                    st.Volume[_legacy_index(st.X[_legacy_index(i)] + z)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                                else:
                                    leftovers += abs ( firstDeltaArea )
                            except _LegacyJump as jump:
                                if jump.label != "get_out_3":
                                    raise
                            z += 1
                            aa += 1
                        blocks = 0
                        while Count_1 < 80:
                            xHolder = st.X[_legacy_index(i)] + st.numCells[_legacy_index(i)] - a
                            yHolder = st.Y[_legacy_index(i)] + blocks + 1
                            h = 1
                            c = 0
                            while c < ( ( blocks + 1 ) + st.numCells[_legacy_index(i)] - a - 1 ):
                                try:
                                    if yHolder > st.ymax - 1 or yHolder < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_11")
                                    if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                        if xHolder - h < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder - h > st.pbEnd - 1:
                                                xHolder = 0
                                        h = 0
                                    if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                        Count_1 += 1
                                        h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_11":
                                        raise
                                blockCount += 1
                                c += 1
                            xHolder = xHolder - h + 1
                            h = 1
                            d = 1
                            while d <= ( blocks + 1 ) * 2:
                                try:
                                    if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_12")
                                    if xHolder < 0 or xHolder > st.pbEnd - 1:
                                        if xHolder < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder > st.pbEnd - 1:
                                                xHolder = 0
                                    if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                        Count_1 += 1
                                        h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_12":
                                        raise
                                blockCount += 1
                                d += 1
                            yHolder = yHolder - h + 1
                            h = 1
                            e = 1
                            while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                                try:
                                    if yHolder > st.ymax - 1 or yHolder < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_13")
                                    if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                        if xHolder + h < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder + h > st.pbEnd - 1:
                                                xHolder = 0
                                        h = 0
                                    if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                        Count_1 += 1
                                        h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_13":
                                        raise
                                blockCount += 1
                                e += 1
                            xHolder = xHolder + h - 1
                            h = 1
                            f = 1
                            while f <= ( blocks + 1 ) * 2:
                                try:
                                    if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_14")
                                    if xHolder < 0 or xHolder > st.pbEnd - 1:
                                        if xHolder < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder > st.pbEnd - 1:
                                                xHolder = 0
                                    if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                        Count_1 += 1
                                        h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_14":
                                        raise
                                blockCount += 1
                                f += 1
                            yHolder = yHolder + h - 1
                            h = 1
                            g = 1
                            while g <= blocks + 1:
                                try:
                                    if yHolder > st.ymax - 1 or yHolder < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_15")
                                    if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                        if xHolder - h < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder - h > st.pbEnd - 1:
                                                xHolder = 0
                                        h = 0
                                    if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                        Count_1 += 1
                                        h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_15":
                                        raise
                                blockCount += 1
                                g += 1
                            block_Count[_legacy_index(j)] = blockCount
                            blockCount += 1
                            j += 1
                            blocks += 1
                        if ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers ) < 0:
                            posNeg = - 1
                        else:
                            posNeg = 1
                        extraDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                        totalDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                        A = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                        P = 1
                        t = blocks
                        decayRate = ( _legacy_log ( A / P ) ) / t
                        emptyflag = 0
                        j = 0
                        blocks = 0
                        while ( totalDeltaArea > 0 ) and ( emptyflag == 0 ):
                            xHolder = st.X[_legacy_index(i)] + st.numCells[_legacy_index(i)] - a
                            yHolder = st.Y[_legacy_index(i)] + blocks + 1
                            j += 1
                            if blocks <= t:
                                extraDeltaArea = abs ( ( totalDeltaArea * decayRate ) / st.numCells[_legacy_index(i)] )
                            if extraDeltaArea == 0:
                                extraDeltaArea = totalDeltaArea
                            if ( math.isinf ( extraDeltaArea ) ) or ( _negative_infinity ( extraDeltaArea ) ):
                                pass
                            h = 1
                            c = 0
                            while c < ( ( blocks + 1 ) + st.numCells[_legacy_index(i)] - a - 1 ):
                                try:
                                    if yHolder > st.ymax - 1 or yHolder < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_11a")
                                    if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                        if xHolder - h < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder - h > st.pbEnd - 1:
                                                xHolder = 0
                                        h = 0
                                    if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                        if totalDeltaArea <= extraDeltaArea:
                                            st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                            totalDeltaArea = 0
                                            emptyflag = 1
                                            h += 1
                                            break
                                        else:
                                            st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                            totalDeltaArea -= extraDeltaArea
                                            h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_11a":
                                        raise
                                blockCount += 1
                                c += 1
                            xHolder = xHolder - h + 1
                            h = 1
                            if totalDeltaArea <= 0:
                                emptyflag = 1
                                break
                            d = 1
                            while d <= ( blocks + 1 ) * 2:
                                try:
                                    if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_12a")
                                    if xHolder < 0 or xHolder > st.pbEnd - 1:
                                        if xHolder < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder > st.pbEnd - 1:
                                                xHolder = 0
                                    if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                        if totalDeltaArea <= extraDeltaArea:
                                            st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += totalDeltaArea * posNeg
                                            totalDeltaArea = 0
                                            emptyflag = 1
                                            h += 1
                                            break
                                        else:
                                            st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += extraDeltaArea * posNeg
                                            totalDeltaArea -= extraDeltaArea
                                            h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_12a":
                                        raise
                                blockCount += 1
                                d += 1
                            yHolder = yHolder - h + 1
                            h = 1
                            if totalDeltaArea <= 0:
                                emptyflag = 1
                                break
                            e = 1
                            while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                                try:
                                    if yHolder > st.ymax - 1 or yHolder < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_13a")
                                    if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                        if xHolder + h < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder + h > st.pbEnd - 1:
                                                xHolder = 0
                                        h = 0
                                    if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                        if totalDeltaArea <= extraDeltaArea:
                                            st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                            totalDeltaArea = 0
                                            emptyflag = 1
                                            h += 1
                                            break
                                        else:
                                            st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                            totalDeltaArea -= extraDeltaArea
                                            h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_13a":
                                        raise
                                blockCount += 1
                                e += 1
                            xHolder = xHolder + h - 1
                            h = 1
                            if totalDeltaArea <= 0:
                                emptyflag = 1
                                break
                            f = 1
                            while f <= ( blocks + 1 ) * 2:
                                try:
                                    if st.counter == 6:
                                        stop = 1
                                    if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_14a")
                                    if xHolder < 0 or xHolder > st.pbEnd - 1:
                                        if xHolder < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder > st.pbEnd - 1:
                                                xHolder = 0
                                    if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                        if totalDeltaArea <= extraDeltaArea:
                                            st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += totalDeltaArea * posNeg
                                            totalDeltaArea = 0
                                            emptyflag = 1
                                            h += 1
                                            break
                                        else:
                                            st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += extraDeltaArea * posNeg
                                            totalDeltaArea -= extraDeltaArea
                                            h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_14a":
                                        raise
                                blockCount += 1
                                f += 1
                            yHolder = yHolder + h - 1
                            h = 1
                            if totalDeltaArea <= 0:
                                emptyflag = 1
                                break
                            g = 1
                            while g <= blocks + 1:
                                try:
                                    if yHolder > st.ymax - 1 or yHolder < 0:
                                        h += 1
                                        raise _LegacyJump("y_out_15a")
                                    if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                        if xHolder - h < 0:
                                            xHolder = st.pbEnd - 1
                                        else:
                                            if xHolder - h > st.pbEnd - 1:
                                                xHolder = 0
                                        h = 0
                                    if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                        if totalDeltaArea <= extraDeltaArea:
                                            st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                            totalDeltaArea = 0
                                            emptyflag = 1
                                            h += 1
                                            break
                                        else:
                                            st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                            totalDeltaArea -= extraDeltaArea
                                            h += 1
                                    else:
                                        h += 1
                                except _LegacyJump as jump:
                                    if jump.label != "y_out_15a":
                                        raise
                                blockCount += 1
                                g += 1
                            if totalDeltaArea <= 0:
                                emptyflag = 1
                                break
                            blocks += 1
                    else:
                        if st.direction[_legacy_index(i)] == 7:
                            a = 0
                            j = 1
                            leftovers = 0
                            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                                a = 1
                            if st.numCells[_legacy_index(i)] - a <= 0:
                                firstDeltaArea = 0
                            else:
                                firstDeltaArea /= st.numCells[_legacy_index(i)] - a
                            Count_1 = st.numCells[_legacy_index(i)] - a
                            z = a
                            aa = a
                            while aa < st.numCells[_legacy_index(i)]:
                                try:
                                    if st.Y[_legacy_index(i)] > st.ymax - 1 or st.Y[_legacy_index(i)] < 0:
                                        leftovers += abs ( firstDeltaArea )
                                        raise _LegacyJump("get_out_4")
                                    if st.X[_legacy_index(i)] - z < 0 or st.X[_legacy_index(i)] - z > st.pbEnd - 1:
                                        if st.X[_legacy_index(i)] - z < 0:
                                            z = st.pbEnd - 1
                                        else:
                                            if st.X[_legacy_index(i)] - z > st.pbEnd - 1:
                                                z = 0
                                    if st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - z)][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                                        st.Volume[_legacy_index(st.X[_legacy_index(i)] - z)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                                    else:
                                        leftovers += abs ( firstDeltaArea )
                                except _LegacyJump as jump:
                                    if jump.label != "get_out_4":
                                        raise
                                z += 1
                                aa += 1
                            blocks = 0
                            while Count_1 < 80:
                                xHolder = st.X[_legacy_index(i)] - a
                                yHolder = st.Y[_legacy_index(i)] + blocks + 1
                                h = 0
                                c = 0
                                while c < ( ( blocks + 1 ) + st.numCells[_legacy_index(i)] - a - 1 ):
                                    try:
                                        if yHolder > st.ymax - 1 or yHolder < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_11")
                                        if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                            if xHolder - h < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder - h > st.pbEnd - 1:
                                                    xHolder = 0
                                            h = 0
                                        if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                            Count_1 += 1
                                            h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_11":
                                            raise
                                    blockCount += 1
                                    c += 1
                                xHolder = xHolder - h + 1
                                h = 1
                                d = 1
                                while d <= ( blocks + 1 ) * 2:
                                    try:
                                        if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_12")
                                        if xHolder < 0 or xHolder > st.pbEnd - 1:
                                            if xHolder < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder > st.pbEnd - 1:
                                                    xHolder = 0
                                        if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                            Count_1 += 1
                                            h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_12":
                                            raise
                                    blockCount += 1
                                    d += 1
                                yHolder = yHolder - h + 1
                                h = 1
                                e = 1
                                while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                                    try:
                                        if yHolder > st.ymax - 1 or yHolder < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_13")
                                        if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                            if xHolder + h < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder + h > st.pbEnd - 1:
                                                    xHolder = 0
                                            h = 0
                                        if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                            Count_1 += 1
                                            h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_13":
                                            raise
                                    blockCount += 1
                                    e += 1
                                xHolder = xHolder + h - 1
                                h = 1
                                f = 1
                                while f <= ( blocks + 1 ) * 2:
                                    try:
                                        if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_14")
                                        if xHolder < 0 or xHolder > st.pbEnd - 1:
                                            if xHolder < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder > st.pbEnd - 1:
                                                    xHolder = 0
                                        if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                            Count_1 += 1
                                            h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_14":
                                            raise
                                    blockCount += 1
                                    f += 1
                                yHolder = yHolder + h - 1
                                h = 1
                                g = 1
                                while g <= blocks + 1:
                                    try:
                                        if yHolder > st.ymax - 1 or yHolder < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_15")
                                        if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                            if xHolder - h < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder - h > st.pbEnd - 1:
                                                    xHolder = 0
                                            h = 0
                                        if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                            Count_1 += 1
                                            h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_15":
                                            raise
                                    blockCount += 1
                                    g += 1
                                block_Count[_legacy_index(j)] = blockCount
                                blockCount += 1
                                j += 1
                                blocks += 1
                            if ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers ) < 0:
                                posNeg = - 1
                            else:
                                posNeg = 1
                            extraDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                            totalDeltaArea = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                            A = abs ( DeltaArea - ( firstDeltaArea * st.numCells[_legacy_index(i)] - a ) + leftovers )
                            P = 1
                            t = blocks
                            decayRate = ( _legacy_log ( A / P ) ) / t
                            if st.counter == 555 and i == 119:
                                pass
                            emptyflag = 0
                            j = 0
                            blocks = 0
                            while ( totalDeltaArea > 0 ) and ( emptyflag == 0 ):
                                xHolder = st.X[_legacy_index(i)] - a
                                yHolder = st.Y[_legacy_index(i)] + blocks + 1
                                j += 1
                                if blocks <= t:
                                    extraDeltaArea = abs ( ( totalDeltaArea * decayRate ) / st.numCells[_legacy_index(i)] )
                                if extraDeltaArea == 0:
                                    extraDeltaArea = totalDeltaArea
                                if ( math.isinf ( extraDeltaArea ) ) or ( _negative_infinity ( extraDeltaArea ) ):
                                    pass
                                h = 0
                                c = 0
                                while c < ( ( blocks + 1 ) + st.numCells[_legacy_index(i)] - a - 1 ):
                                    try:
                                        if yHolder > st.ymax - 1 or yHolder < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_11a")
                                        if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                            if xHolder - h < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder - h > st.pbEnd - 1:
                                                    xHolder = 0
                                            h = 0
                                        if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                            if totalDeltaArea <= extraDeltaArea:
                                                st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                                totalDeltaArea = 0
                                                emptyflag = 1
                                                h += 1
                                                break
                                            else:
                                                st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                                totalDeltaArea -= extraDeltaArea
                                                h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_11a":
                                            raise
                                    blockCount += 1
                                    c += 1
                                xHolder = xHolder - h + 1
                                h = 1
                                if totalDeltaArea <= 0:
                                    emptyflag = 1
                                    break
                                d = 1
                                while d <= ( blocks + 1 ) * 2:
                                    try:
                                        if yHolder - h > st.ymax - 1 or yHolder - h < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_12a")
                                        if xHolder < 0 or xHolder > st.pbEnd - 1:
                                            if xHolder < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder > st.pbEnd - 1:
                                                    xHolder = 0
                                        if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder - h)] == 0:
                                            if totalDeltaArea <= extraDeltaArea:
                                                st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += totalDeltaArea * posNeg
                                                totalDeltaArea = 0
                                                emptyflag = 1
                                                h += 1
                                                break
                                            else:
                                                st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder - h)] += extraDeltaArea * posNeg
                                                totalDeltaArea -= extraDeltaArea
                                                h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_12a":
                                            raise
                                    blockCount += 1
                                    d += 1
                                yHolder = yHolder - h + 1
                                h = 1
                                if totalDeltaArea <= 0:
                                    emptyflag = 1
                                    break
                                e = 1
                                while e < ( ( ( blocks + 1 ) * 2 ) + st.numCells[_legacy_index(i)] - a ):
                                    try:
                                        if yHolder > st.ymax - 1 or yHolder < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_13a")
                                        if xHolder + h < 0 or xHolder + h > st.pbEnd - 1:
                                            if xHolder + h < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder + h > st.pbEnd - 1:
                                                    xHolder = 0
                                            h = 0
                                        if st.AboveWater[_legacy_index(xHolder + h)][_legacy_index(yHolder)] == 0:
                                            if totalDeltaArea <= extraDeltaArea:
                                                st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                                totalDeltaArea = 0
                                                emptyflag = 1
                                                h += 1
                                                break
                                            else:
                                                st.Volume[_legacy_index(xHolder + h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                                totalDeltaArea -= extraDeltaArea
                                                h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_13a":
                                            raise
                                    blockCount += 1
                                    e += 1
                                xHolder = xHolder + h - 1
                                h = 1
                                if totalDeltaArea <= 0:
                                    emptyflag = 1
                                    break
                                f = 1
                                while f <= ( blocks + 1 ) * 2:
                                    try:
                                        if yHolder + h > st.ymax - 1 or yHolder + h < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_14a")
                                        if xHolder < 0 or xHolder > st.pbEnd - 1:
                                            if xHolder < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder > st.pbEnd - 1:
                                                    xHolder = 0
                                        if st.AboveWater[_legacy_index(xHolder)][_legacy_index(yHolder + h)] == 0:
                                            if totalDeltaArea <= extraDeltaArea:
                                                st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += totalDeltaArea * posNeg
                                                totalDeltaArea = 0
                                                emptyflag = 1
                                                h += 1
                                                break
                                            else:
                                                st.Volume[_legacy_index(xHolder)][_legacy_index(yHolder + h)] += extraDeltaArea * posNeg
                                                totalDeltaArea -= extraDeltaArea
                                                h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_14a":
                                            raise
                                    blockCount += 1
                                    f += 1
                                yHolder = yHolder + h - 1
                                h = 1
                                if totalDeltaArea <= 0:
                                    emptyflag = 1
                                    break
                                g = 1
                                while g <= blocks + 1:
                                    try:
                                        if yHolder > st.ymax - 1 or yHolder < 0:
                                            h += 1
                                            raise _LegacyJump("y_out_15a")
                                        if xHolder - h < 0 or xHolder - h > st.pbEnd - 1:
                                            if xHolder - h < 0:
                                                xHolder = st.pbEnd - 1
                                            else:
                                                if xHolder - h > st.pbEnd - 1:
                                                    xHolder = 0
                                            h = 0
                                        if st.AboveWater[_legacy_index(xHolder - h)][_legacy_index(yHolder)] == 0:
                                            if totalDeltaArea <= extraDeltaArea:
                                                st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += totalDeltaArea * posNeg
                                                totalDeltaArea = 0
                                                emptyflag = 1
                                                h += 1
                                                break
                                            else:
                                                st.Volume[_legacy_index(xHolder - h)][_legacy_index(yHolder)] += extraDeltaArea * posNeg
                                                totalDeltaArea -= extraDeltaArea
                                                h += 1
                                        else:
                                            h += 1
                                    except _LegacyJump as jump:
                                        if jump.label != "y_out_15a":
                                            raise
                                    blockCount += 1
                                    g += 1
                                if totalDeltaArea <= 0:
                                    emptyflag = 1
                                    break
                                blocks += 1
        else:
            if DeltaArea > 0 and st.numCells[_legacy_index(i)] > 20:
                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                    if st.direction[_legacy_index(i)] == 1:
                        st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                    else:
                        if st.direction[_legacy_index(i)] == 2:
                            st.Volume[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                        else:
                            if st.direction[_legacy_index(i)] == 3:
                                st.Volume[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                            else:
                                if st.direction[_legacy_index(i)] == 4:
                                    st.Volume[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                else:
                                    if st.direction[_legacy_index(i)] == 5:
                                        st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                    else:
                                        if st.direction[_legacy_index(i)] == 6:
                                            st.Volume[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                        else:
                                            if st.direction[_legacy_index(i)] == 7:
                                                st.Volume[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                                            else:
                                                if st.direction[_legacy_index(i)] == 8:
                                                    st.Volume[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                    st.numCells[_legacy_index(i)] -= 1
                else:
                    st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                    st.numCells[_legacy_index(i)] -= 1
                s = 0
                extraDeltaArea = DeltaArea - firstDeltaArea
                totalDeltaArea = DeltaArea - firstDeltaArea
                A = DeltaArea - firstDeltaArea
                P = 1
                t = st.numCells[_legacy_index(i)]
                if st.numCells[_legacy_index(i)] <= 0:
                    st.numCells[_legacy_index(i)] = 1
                    t = 1
                decayRate = _legacy_log ( A / P ) / t
                if st.direction[_legacy_index(i)] == 1:
                    j = 0
                    while j < st.numCells[_legacy_index(i)]:
                        extraDeltaArea = totalDeltaArea * decayRate
                        if j == st.numCells[_legacy_index(i)] - 1:
                            st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] += totalDeltaArea
                        else:
                            st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] += extraDeltaArea
                        totalDeltaArea -= extraDeltaArea
                        j += 1
                else:
                    if st.direction[_legacy_index(i)] == 3:
                        xHolder = st.X[_legacy_index(i)]
                        j = 0
                        while j < st.numCells[_legacy_index(i)]:
                            extraDeltaArea = totalDeltaArea * decayRate
                            if xHolder + s > st.pbEnd - 1:
                                xHolder = 0
                                s = 0
                            if j == st.numCells[_legacy_index(i)] - 1:
                                st.Volume[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] += totalDeltaArea
                                s += 1
                            else:
                                st.Volume[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] += extraDeltaArea
                                s += 1
                            totalDeltaArea -= extraDeltaArea
                            j += 1
                    else:
                        if st.direction[_legacy_index(i)] == 5:
                            j = 0
                            while j < st.numCells[_legacy_index(i)]:
                                extraDeltaArea = totalDeltaArea * decayRate
                                if j == st.numCells[_legacy_index(i)] - 1:
                                    st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] += totalDeltaArea
                                else:
                                    st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] += extraDeltaArea
                                totalDeltaArea -= extraDeltaArea
                                j += 1
                        else:
                            if st.direction[_legacy_index(i)] == 7:
                                xHolder = st.X[_legacy_index(i)]
                                j = 0
                                while j < st.numCells[_legacy_index(i)]:
                                    extraDeltaArea = totalDeltaArea * decayRate
                                    if xHolder - s < 0:
                                        xHolder = st.pbEnd - 1
                                        s = 0
                                    if j == st.numCells[_legacy_index(i)] - 1:
                                        st.Volume[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] += totalDeltaArea
                                    else:
                                        st.Volume[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] += extraDeltaArea
                                        s += 1
                                    totalDeltaArea -= extraDeltaArea
                                    j += 1
            else:
                if DeltaArea < 0 and st.numCells[_legacy_index(i)] > 20:
                    st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                    st.numCells[_legacy_index(i)] -= 1
                    s = 0
                    extraDeltaArea = abs ( DeltaArea - firstDeltaArea )
                    totalDeltaArea = abs ( DeltaArea - firstDeltaArea )
                    A = abs ( DeltaArea - firstDeltaArea )
                    P = 1
                    t = st.numCells[_legacy_index(i)]
                    if st.numCells[_legacy_index(i)] <= 0:
                        st.numCells[_legacy_index(i)] = 1
                        t = 1
                    decayRate = _legacy_log ( A / P ) / t
                    if st.direction[_legacy_index(i)] == 1:
                        j = 0
                        while j < st.numCells[_legacy_index(i)]:
                            extraDeltaArea = totalDeltaArea * decayRate
                            if j == st.numCells[_legacy_index(i)] - 1:
                                st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] -= extraDeltaArea
                            else:
                                st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] -= extraDeltaArea
                            totalDeltaArea -= extraDeltaArea
                            j += 1
                    else:
                        if st.direction[_legacy_index(i)] == 3:
                            xHolder = st.X[_legacy_index(i)]
                            j = 0
                            while j < st.numCells[_legacy_index(i)]:
                                extraDeltaArea = totalDeltaArea * decayRate
                                if xHolder + s > st.pbEnd - 1:
                                    xHolder = 0
                                    s = 0
                                if j == st.numCells[_legacy_index(i)] - 1:
                                    st.Volume[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] -= totalDeltaArea
                                    s += 1
                                else:
                                    st.Volume[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] -= extraDeltaArea
                                    s += 1
                                totalDeltaArea -= extraDeltaArea
                                j += 1
                        else:
                            if st.direction[_legacy_index(i)] == 5:
                                j = 0
                                while j < st.numCells[_legacy_index(i)]:
                                    extraDeltaArea = totalDeltaArea * decayRate
                                    if j == st.numCells[_legacy_index(i)] - 1:
                                        st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] -= totalDeltaArea
                                    else:
                                        st.Volume[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] -= extraDeltaArea
                                    totalDeltaArea -= extraDeltaArea
                                    j += 1
                            else:
                                if st.direction[_legacy_index(i)] == 7:
                                    xHolder = st.X[_legacy_index(i)]
                                    j = 0
                                    while j < st.numCells[_legacy_index(i)]:
                                        extraDeltaArea = totalDeltaArea * decayRate
                                        if xHolder - s < 0:
                                            xHolder = st.pbEnd - 1
                                            s = 0
                                        if j == st.numCells[_legacy_index(i)] - 1:
                                            st.Volume[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] -= totalDeltaArea
                                        else:
                                            st.Volume[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] -= extraDeltaArea
                                            s += 1
                                        totalDeltaArea -= extraDeltaArea
                                        j += 1
        if math.isinf ( st.TElevationDomain[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] ) or _negative_infinity ( st.TElevationDomain[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] ):
            pass
    if math.isinf ( st.TElevationDomain[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] ) or _negative_infinity ( st.TElevationDomain[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] ):
        pass


def adjust_shore_part2(st, i):
    """Direct historical transcription of archived C# lines 16681–17617."""
    if st.FlowThroughCell[_legacy_index(i)] == 'L':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i - 1)]
    if st.FlowThroughCell[_legacy_index(i)] == 'C':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
        st.VolumeOut[_legacy_index(i)] = - st.ActualVolumeAcross[_legacy_index(i - 1)]
    if st.FlowThroughCell[_legacy_index(i)] == 'D':
        st.VolumeIn[_legacy_index(i)] = - st.ActualVolumeAcross[_legacy_index(i - 1)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
    if st.FlowThroughCell[_legacy_index(i)] == 'R':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i - 1)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
    DeltaArea = ( st.VolumeIn[_legacy_index(i)] - st.VolumeOut[_legacy_index(i)] ) / ( st.CellWidth * st.CellWidth )
    if st.HaveSinks == 1:
        Sx = 0
        while Sx < len(st.SinkX):
            if st.X[_legacy_index(i)] == st.SinkX[_legacy_index(Sx)]:
                DeltaArea = 0
            Sx += 1
    CellCount = 0
    averageChange = abs ( DeltaArea / st.MaxDist )
    shortShoreface = 10
    if DeltaArea != 0:
        if DeltaArea > 0:
            if st.numCells[_legacy_index(i)] < shortShoreface:
                firstDeltaArea = DeltaArea / st.MaxDist
                A2 = abs ( DeltaArea - firstDeltaArea )
                P2 = 1
                t2 = st.MaxDist
            else:
                firstDeltaArea = DeltaArea / st.numCells[_legacy_index(i)]
                A2 = abs ( DeltaArea - firstDeltaArea )
                P2 = 1
                t2 = st.numCells[_legacy_index(i)]
            if st.numCells[_legacy_index(i)] <= 1:
                st.numCells[_legacy_index(i)] = 2
                t2 = 1
            decayRate1 = ( _legacy_log ( A2 / P2 ) ) / t2
            jj = 0
            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                if st.direction[_legacy_index(i)] == 1:
                    if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] == 0:
                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                else:
                    if st.direction[_legacy_index(i)] == 2:
                        if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] == 0:
                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                    else:
                        if st.direction[_legacy_index(i)] == 3:
                            if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                        else:
                            if st.direction[_legacy_index(i)] == 4:
                                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] == 0:
                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                            else:
                                if st.direction[_legacy_index(i)] == 5:
                                    if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] == 0:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                else:
                                    if st.direction[_legacy_index(i)] == 6:
                                        if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] == 0:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                    else:
                                        if st.direction[_legacy_index(i)] == 7:
                                            if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                                        else:
                                            if st.direction[_legacy_index(i)] == 8:
                                                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] == 0:
                                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                st.numCells[_legacy_index(i)] -= 1
                jj = 2
            else:
                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                st.numCells[_legacy_index(i)] -= 1
                jj = 1
            s = 0
            extraDeltaArea = DeltaArea - firstDeltaArea
            totalDeltaArea = DeltaArea - firstDeltaArea
            A = DeltaArea - firstDeltaArea
            P = 1
            if st.numCells[_legacy_index(i)] < shortShoreface:
                t = st.MaxDist - jj
            else:
                t = st.numCells[_legacy_index(i)] - jj
            decayRate = ( _legacy_log ( A / P ) ) / t
            if st.direction[_legacy_index(i)] == 1:
                j = jj
                while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                    extraDeltaArea = totalDeltaArea * decayRate
                    if st.Y[_legacy_index(i)] + j >= st.ymax:
                        st.lost += totalDeltaArea
                        totalDeltaArea = 0
                    else:
                        if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] < averageChange:
                            if totalDeltaArea < extraDeltaArea:
                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] += totalDeltaArea
                                totalDeltaArea = 0
                                extraDeltaArea = 0
                            else:
                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] += extraDeltaArea
                    totalDeltaArea -= extraDeltaArea
                    j += 1
            else:
                if st.direction[_legacy_index(i)] == 3:
                    xHolder = st.X[_legacy_index(i)]
                    j = jj
                    while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                        extraDeltaArea = totalDeltaArea * decayRate
                        if xHolder + s > st.pbEnd - 1:
                            xHolder = 0
                            s = 0
                        else:
                            if st.AboveWater[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange:
                                if totalDeltaArea < extraDeltaArea:
                                    st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] += totalDeltaArea
                                    totalDeltaArea = 0
                                    extraDeltaArea = 0
                                else:
                                    st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] += extraDeltaArea
                                s += 1
                        totalDeltaArea -= extraDeltaArea
                        j += 1
                    if totalDeltaArea > 0:
                        k = 1
                        j = st.numCells[_legacy_index(i)]
                        while j < st.MaxDist and totalDeltaArea > 0:
                            extraDeltaArea = totalDeltaArea * decayRate
                            if st.Y[_legacy_index(i)] + k >= st.ymax:
                                st.lost += totalDeltaArea
                                totalDeltaArea = 0
                            else:
                                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] < averageChange:
                                    if totalDeltaArea < extraDeltaArea:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += totalDeltaArea
                                        totalDeltaArea = 0
                                        extraDeltaArea = 0
                                    else:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += extraDeltaArea
                            k += 1
                            totalDeltaArea -= extraDeltaArea
                            j += 1
                else:
                    if st.direction[_legacy_index(i)] == 5:
                        j = jj
                        while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                            extraDeltaArea = totalDeltaArea * decayRate
                            if st.Y[_legacy_index(i)] - j >= st.ymax:
                                st.lost += totalDeltaArea
                                totalDeltaArea = 0
                            else:
                                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] < averageChange:
                                    if totalDeltaArea < extraDeltaArea:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] += totalDeltaArea
                                        totalDeltaArea = 0
                                        extraDeltaArea = 0
                                    else:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] += extraDeltaArea
                            totalDeltaArea -= extraDeltaArea
                            j += 1
                    else:
                        if st.direction[_legacy_index(i)] == 7:
                            xHolder = st.X[_legacy_index(i)]
                            j = jj
                            while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                                extraDeltaArea = totalDeltaArea * decayRate
                                if xHolder - s < 0:
                                    xHolder = st.pbEnd - 1
                                    s = 0
                                else:
                                    if st.AboveWater[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange:
                                        if totalDeltaArea < extraDeltaArea:
                                            st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] += totalDeltaArea
                                            totalDeltaArea = 0
                                            extraDeltaArea = 0
                                        else:
                                            st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] += extraDeltaArea
                                        s += 1
                                totalDeltaArea -= extraDeltaArea
                                j += 1
                            if totalDeltaArea > 0:
                                k = 1
                                j = st.numCells[_legacy_index(i)]
                                while j < st.MaxDist and totalDeltaArea > 0:
                                    extraDeltaArea = totalDeltaArea * decayRate
                                    if st.Y[_legacy_index(i)] + k >= st.ymax:
                                        st.lost += totalDeltaArea
                                        totalDeltaArea = 0
                                    else:
                                        if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] < averageChange:
                                            if totalDeltaArea < extraDeltaArea:
                                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] = + totalDeltaArea
                                                totalDeltaArea = 0
                                                extraDeltaArea = 0
                                            else:
                                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += extraDeltaArea
                                    k += 1
                                    totalDeltaArea -= extraDeltaArea
                                    j += 1
        else:
            if DeltaArea < 0:
                averageChange = averageChange * - 1
                if st.numCells[_legacy_index(i)] < shortShoreface:
                    firstDeltaArea = DeltaArea / st.MaxDist
                    A3 = abs ( DeltaArea - firstDeltaArea )
                    P3 = 1
                    t3 = st.MaxDist
                else:
                    firstDeltaArea = DeltaArea / st.numCells[_legacy_index(i)]
                    A3 = abs ( DeltaArea - firstDeltaArea )
                    P3 = 1
                    t3 = st.numCells[_legacy_index(i)]
                if st.numCells[_legacy_index(i)] <= 1:
                    st.numCells[_legacy_index(i)] = 2
                    t3 = 1
                decayRate1 = ( _legacy_log ( A3 / P3 ) ) / t3
                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] > averageChange:
                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                st.numCells[_legacy_index(i)] -= 1
                s = 0
                extraDeltaArea = abs ( DeltaArea - firstDeltaArea )
                totalDeltaArea = abs ( DeltaArea - firstDeltaArea )
                A = abs ( DeltaArea - firstDeltaArea )
                P = 1
                if st.numCells[_legacy_index(i)] < shortShoreface:
                    t = st.MaxDist - 1
                else:
                    t = st.numCells[_legacy_index(i)] - 1
                decayRate = _legacy_log ( A / P ) / t
                if st.direction[_legacy_index(i)] == 1:
                    j = 0
                    while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                        extraDeltaArea = totalDeltaArea * decayRate
                        if st.Y[_legacy_index(i)] + j >= st.ymax:
                            st.lost += totalDeltaArea
                            totalDeltaArea = 0
                        else:
                            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] > averageChange:
                                if totalDeltaArea < extraDeltaArea:
                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] -= totalDeltaArea
                                    totalDeltaArea = 0
                                    extraDeltaArea = 0
                                else:
                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] -= extraDeltaArea
                        totalDeltaArea -= extraDeltaArea
                        j += 1
                else:
                    if st.direction[_legacy_index(i)] == 3:
                        xHolder = st.X[_legacy_index(i)]
                        j = 0
                        while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                            extraDeltaArea = totalDeltaArea * decayRate
                            if xHolder + s > st.pbEnd - 1:
                                xHolder = 0
                                s = 0
                            else:
                                if st.AboveWater[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] > averageChange:
                                    if totalDeltaArea < extraDeltaArea:
                                        st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] -= totalDeltaArea
                                        totalDeltaArea = 0
                                        extraDeltaArea = 0
                                    else:
                                        st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] -= extraDeltaArea
                                    s += 1
                            totalDeltaArea -= extraDeltaArea
                            j += 1
                        if totalDeltaArea > 0:
                            k = 1
                            j = st.numCells[_legacy_index(i)]
                            while j < st.MaxDist and totalDeltaArea > 0:
                                extraDeltaArea = totalDeltaArea * decayRate
                                if st.Y[_legacy_index(i)] + k >= st.ymax:
                                    st.lost += totalDeltaArea
                                    totalDeltaArea = 0
                                else:
                                    if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] > averageChange:
                                        if totalDeltaArea < extraDeltaArea:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= totalDeltaArea
                                            totalDeltaArea = 0
                                            extraDeltaArea = 0
                                        else:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= extraDeltaArea
                                k += 1
                                totalDeltaArea -= extraDeltaArea
                                j += 1
                    else:
                        if st.direction[_legacy_index(i)] == 5:
                            j = 0
                            while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                                extraDeltaArea = totalDeltaArea * decayRate
                                if st.Y[_legacy_index(i)] - j >= st.ymax:
                                    st.lost += totalDeltaArea
                                    totalDeltaArea = 0
                                else:
                                    if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] > averageChange:
                                        if totalDeltaArea < extraDeltaArea:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] -= totalDeltaArea
                                            totalDeltaArea = 0
                                            extraDeltaArea = 0
                                        else:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] -= extraDeltaArea
                                totalDeltaArea -= extraDeltaArea
                                j += 1
                        else:
                            if st.direction[_legacy_index(i)] == 7:
                                xHolder = st.X[_legacy_index(i)]
                                j = 0
                                while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                                    extraDeltaArea = totalDeltaArea * decayRate
                                    if xHolder - s < 0:
                                        xHolder = st.pbEnd - 1
                                        s = 0
                                    else:
                                        if st.AboveWater[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] > averageChange:
                                            if totalDeltaArea < extraDeltaArea:
                                                st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] -= totalDeltaArea
                                                totalDeltaArea = 0
                                                extraDeltaArea = 0
                                            else:
                                                st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] -= extraDeltaArea
                                            s += 1
                                    totalDeltaArea -= extraDeltaArea
                                    j += 1
                                if totalDeltaArea > 0:
                                    k = 1
                                    j = st.numCells[_legacy_index(i)]
                                    while j < st.MaxDist and totalDeltaArea > 0:
                                        extraDeltaArea = totalDeltaArea * decayRate
                                        if st.Y[_legacy_index(i)] + k >= st.ymax:
                                            st.lost += totalDeltaArea
                                            totalDeltaArea = 0
                                        else:
                                            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] > averageChange:
                                                if totalDeltaArea < extraDeltaArea:
                                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= totalDeltaArea
                                                    totalDeltaArea = 0
                                                    extraDeltaArea = 0
                                                else:
                                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= extraDeltaArea
                                        k += 1
                                        totalDeltaArea -= extraDeltaArea
                                        j += 1


def adjust_shore_reduce_pertcent1(st, i):
    """Direct historical transcription of archived C# lines 17618–18239."""
    if st.FlowThroughCell[_legacy_index(i)] == 'L':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i - 1)]
    if st.FlowThroughCell[_legacy_index(i)] == 'C':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
        st.VolumeOut[_legacy_index(i)] = - st.ActualVolumeAcross[_legacy_index(i - 1)]
    if st.FlowThroughCell[_legacy_index(i)] == 'D':
        st.VolumeIn[_legacy_index(i)] = - st.ActualVolumeAcross[_legacy_index(i - 1)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
    if st.FlowThroughCell[_legacy_index(i)] == 'R':
        st.VolumeIn[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i - 1)]
        st.VolumeOut[_legacy_index(i)] = st.ActualVolumeAcross[_legacy_index(i)]
    DeltaArea = ( ( st.VolumeIn[_legacy_index(i)] - st.VolumeOut[_legacy_index(i)] ) / ( st.CellWidth * st.CellWidth ) ) / 100
    if st.X[_legacy_index(i)] == 1000 and st.Y[_legacy_index(i)] > 250 and st.hit == 0:
        SandOut_File_s = open("OUTPUT_FILES/SandOut_start.out", "a")
        SandOut_File_s.write(" ".join(str(v) for v in (st.counter, st.DirectionAcrossBorder[i], st.X[i], st.Y[i], st.VolumeIn[i] / (st.CellWidth * st.CellWidth), st.VolumeOut[i] / (st.CellWidth * st.CellWidth), DeltaArea, st.VolumeAcrossBorder[i], st.ActualVolumeAcross[i])) + "\n")
        SandOut_File_s.close()
        st.hit = 1
    if st.HaveSinks == 1:
        Sx = 0
        while Sx < len(st.SinkX):
            if st.X[_legacy_index(i)] == st.SinkX[_legacy_index(Sx)]:
                DeltaArea = 0
            Sx += 1
    CellCount = 0
    averageChange = 10
    shortShoreface = 100
    if DeltaArea != 0:
        if DeltaArea > 0:
            firstDeltaArea = DeltaArea / 80
            if st.numCells[_legacy_index(i)] <= 1:
                st.numCells[_legacy_index(i)] = 2
            jj = 0
            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 1:
                if st.direction[_legacy_index(i)] == 1:
                    if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] == 0:
                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                else:
                    if st.direction[_legacy_index(i)] == 2:
                        if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] == 0:
                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                    else:
                        if st.direction[_legacy_index(i)] == 3:
                            if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                        else:
                            if st.direction[_legacy_index(i)] == 4:
                                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] == 0:
                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] + 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                            else:
                                if st.direction[_legacy_index(i)] == 5:
                                    if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] == 0:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                else:
                                    if st.direction[_legacy_index(i)] == 6:
                                        if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] == 0:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] - 1)] += firstDeltaArea
                                    else:
                                        if st.direction[_legacy_index(i)] == 7:
                                            if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                                        else:
                                            if st.direction[_legacy_index(i)] == 8:
                                                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] == 0:
                                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)] - 1)][_legacy_index(st.Y[_legacy_index(i)] + 1)] += firstDeltaArea
                st.numCells[_legacy_index(i)] -= 1
                jj = 2
            else:
                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] < averageChange and st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] == 0:
                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                st.numCells[_legacy_index(i)] -= 1
                jj = 1
            s = 0
            extraDeltaArea = DeltaArea - firstDeltaArea
            totalDeltaArea = DeltaArea - firstDeltaArea
            A = DeltaArea - firstDeltaArea
            P = 1
            if st.numCells[_legacy_index(i)] < shortShoreface:
                t = st.MaxDist - jj
            else:
                t = st.numCells[_legacy_index(i)] - jj
            decayRate = firstDeltaArea / 20
            previousDA = firstDeltaArea
            if st.direction[_legacy_index(i)] == 1:
                j = jj
                while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                    extraDeltaArea = previousDA - decayRate
                    if st.Y[_legacy_index(i)] + j >= st.ymax:
                        st.lost += totalDeltaArea
                        totalDeltaArea = 0
                    else:
                        if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] < averageChange:
                            if totalDeltaArea < extraDeltaArea:
                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] += totalDeltaArea
                                totalDeltaArea = 0
                                extraDeltaArea = 0
                            else:
                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] += extraDeltaArea
                    totalDeltaArea -= extraDeltaArea
                    previousDA = extraDeltaArea
                    j += 1
            else:
                if st.direction[_legacy_index(i)] == 3:
                    xHolder = st.X[_legacy_index(i)]
                    j = jj
                    while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                        extraDeltaArea = previousDA - decayRate
                        if xHolder + s > st.pbEnd - 1:
                            xHolder = 0
                            s = 0
                        else:
                            if st.AboveWater[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange:
                                if totalDeltaArea < extraDeltaArea:
                                    st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] += totalDeltaArea
                                    totalDeltaArea = 0
                                    extraDeltaArea = 0
                                else:
                                    st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] += extraDeltaArea
                                s += 1
                        totalDeltaArea -= extraDeltaArea
                        previousDA = extraDeltaArea
                        j += 1
                    if totalDeltaArea > 0:
                        k = 1
                        j = st.numCells[_legacy_index(i)]
                        while j < st.MaxDist and totalDeltaArea > 0:
                            extraDeltaArea = previousDA - decayRate
                            if st.Y[_legacy_index(i)] + k >= st.ymax:
                                st.lost += totalDeltaArea
                                totalDeltaArea = 0
                            else:
                                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] < averageChange:
                                    if totalDeltaArea < extraDeltaArea:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += totalDeltaArea
                                        totalDeltaArea = 0
                                        extraDeltaArea = 0
                                    else:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += extraDeltaArea
                            k += 1
                            totalDeltaArea -= extraDeltaArea
                            previousDA = extraDeltaArea
                            j += 1
                else:
                    if st.direction[_legacy_index(i)] == 5:
                        j = jj
                        while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                            extraDeltaArea = previousDA - decayRate
                            if st.Y[_legacy_index(i)] - j >= st.ymax:
                                st.lost += totalDeltaArea
                                totalDeltaArea = 0
                            else:
                                if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] < averageChange:
                                    if totalDeltaArea < extraDeltaArea:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] += totalDeltaArea
                                        totalDeltaArea = 0
                                        extraDeltaArea = 0
                                    else:
                                        st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] += extraDeltaArea
                            totalDeltaArea -= extraDeltaArea
                            previousDA = extraDeltaArea
                            j += 1
                    else:
                        if st.direction[_legacy_index(i)] == 7:
                            xHolder = st.X[_legacy_index(i)]
                            j = jj
                            while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                                extraDeltaArea = previousDA - decayRate
                                if xHolder - s < 0:
                                    xHolder = st.pbEnd - 1
                                    s = 0
                                else:
                                    if st.AboveWater[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] < averageChange:
                                        if totalDeltaArea < extraDeltaArea:
                                            st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] += totalDeltaArea
                                            totalDeltaArea = 0
                                            extraDeltaArea = 0
                                        else:
                                            st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] += extraDeltaArea
                                        s += 1
                                totalDeltaArea -= extraDeltaArea
                                previousDA = extraDeltaArea
                                j += 1
                            if totalDeltaArea > 0:
                                k = 1
                                j = st.numCells[_legacy_index(i)]
                                while j < st.MaxDist and totalDeltaArea > 0:
                                    extraDeltaArea = previousDA - decayRate
                                    if st.Y[_legacy_index(i)] + k >= st.ymax:
                                        st.lost += totalDeltaArea
                                        totalDeltaArea = 0
                                    else:
                                        if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] < averageChange:
                                            if totalDeltaArea < extraDeltaArea:
                                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += totalDeltaArea
                                                totalDeltaArea = 0
                                                extraDeltaArea = 0
                                            else:
                                                st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] += extraDeltaArea
                                    k += 1
                                    totalDeltaArea -= extraDeltaArea
                                    previousDA = extraDeltaArea
                                    j += 1
        else:
            if DeltaArea < 0:
                averageChange = averageChange * - 1
                firstDeltaArea = DeltaArea / 80
                if st.numCells[_legacy_index(i)] <= 1:
                    st.numCells[_legacy_index(i)] = 2
                if st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] > averageChange:
                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)])] += firstDeltaArea
                st.numCells[_legacy_index(i)] -= 1
                s = 0
                extraDeltaArea = abs ( DeltaArea + firstDeltaArea )
                totalDeltaArea = abs ( DeltaArea + firstDeltaArea )
                A = abs ( DeltaArea + firstDeltaArea )
                P = 1
                if st.numCells[_legacy_index(i)] < shortShoreface:
                    t = st.MaxDist - 1
                else:
                    t = st.numCells[_legacy_index(i)] - 1
                decayRate = abs ( firstDeltaArea / 20 )
                previousDA = abs ( firstDeltaArea )
                if st.direction[_legacy_index(i)] == 1:
                    j = 0
                    while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                        extraDeltaArea = previousDA - decayRate
                        if st.Y[_legacy_index(i)] + j >= st.ymax:
                            st.lost += totalDeltaArea
                            totalDeltaArea = 0
                        else:
                            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] > averageChange:
                                if totalDeltaArea < extraDeltaArea:
                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] -= totalDeltaArea
                                    totalDeltaArea = 0
                                    extraDeltaArea = 0
                                else:
                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + j)] -= extraDeltaArea
                        totalDeltaArea -= extraDeltaArea
                        previousDA = extraDeltaArea
                        j += 1
                else:
                    if st.direction[_legacy_index(i)] == 3:
                        xHolder = st.X[_legacy_index(i)]
                        j = 0
                        while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                            extraDeltaArea = previousDA - decayRate
                            if xHolder + s > st.pbEnd - 1:
                                xHolder = 0
                                s = 0
                            else:
                                if st.AboveWater[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] > averageChange:
                                    if totalDeltaArea < extraDeltaArea:
                                        st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] -= totalDeltaArea
                                        totalDeltaArea = 0
                                        extraDeltaArea = 0
                                    else:
                                        st.VolumeChange[_legacy_index(xHolder + s)][_legacy_index(st.Y[_legacy_index(i)])] -= extraDeltaArea
                                    s += 1
                            totalDeltaArea -= extraDeltaArea
                            previousDA = extraDeltaArea
                            j += 1
                        if totalDeltaArea > 0:
                            k = 1
                            j = st.numCells[_legacy_index(i)]
                            while j < st.MaxDist and totalDeltaArea > 0:
                                extraDeltaArea = previousDA - decayRate
                                if st.Y[_legacy_index(i)] + k >= st.ymax:
                                    st.lost += totalDeltaArea
                                    totalDeltaArea = 0
                                else:
                                    if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] > averageChange:
                                        if totalDeltaArea < extraDeltaArea:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= totalDeltaArea
                                            totalDeltaArea = 0
                                            extraDeltaArea = 0
                                        else:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= extraDeltaArea
                                k += 1
                                totalDeltaArea -= extraDeltaArea
                                previousDA = extraDeltaArea
                                j += 1
                    else:
                        if st.direction[_legacy_index(i)] == 5:
                            j = 0
                            while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                                extraDeltaArea = previousDA - decayRate
                                if st.Y[_legacy_index(i)] - j >= st.ymax:
                                    st.lost += totalDeltaArea
                                    totalDeltaArea = 0
                                else:
                                    if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] > averageChange:
                                        if totalDeltaArea < extraDeltaArea:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] -= totalDeltaArea
                                            totalDeltaArea = 0
                                            extraDeltaArea = 0
                                        else:
                                            st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] - j)] -= extraDeltaArea
                                totalDeltaArea -= extraDeltaArea
                                previousDA = extraDeltaArea
                                j += 1
                        else:
                            if st.direction[_legacy_index(i)] == 7:
                                xHolder = st.X[_legacy_index(i)]
                                j = 0
                                while j < st.numCells[_legacy_index(i)] and totalDeltaArea > 0:
                                    extraDeltaArea = previousDA - decayRate
                                    if xHolder - s < 0:
                                        xHolder = st.pbEnd - 1
                                        s = 0
                                    else:
                                        if st.AboveWater[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] == 0 and st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] > averageChange:
                                            if totalDeltaArea < extraDeltaArea:
                                                st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] -= totalDeltaArea
                                                totalDeltaArea = 0
                                                extraDeltaArea = 0
                                            else:
                                                st.VolumeChange[_legacy_index(xHolder - s)][_legacy_index(st.Y[_legacy_index(i)])] -= extraDeltaArea
                                            s += 1
                                    totalDeltaArea -= extraDeltaArea
                                    previousDA = extraDeltaArea
                                    j += 1
                                if totalDeltaArea > 0:
                                    k = 1
                                    j = st.numCells[_legacy_index(i)]
                                    while j < st.MaxDist and totalDeltaArea > 0:
                                        extraDeltaArea = previousDA - decayRate
                                        if st.Y[_legacy_index(i)] + k >= st.ymax:
                                            st.lost += totalDeltaArea
                                            totalDeltaArea = 0
                                        else:
                                            if st.AboveWater[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] == 0 and st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] > averageChange:
                                                if totalDeltaArea < extraDeltaArea:
                                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= totalDeltaArea
                                                    totalDeltaArea = 0
                                                    extraDeltaArea = 0
                                                else:
                                                    st.VolumeChange[_legacy_index(st.X[_legacy_index(i)])][_legacy_index(st.Y[_legacy_index(i)] + k)] -= extraDeltaArea
                                        k += 1
                                        totalDeltaArea -= extraDeltaArea
                                        previousDA = extraDeltaArea
                                        j += 1
