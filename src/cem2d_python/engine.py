# Derived from CEM2D v1.1, copyright 2019 Chloe Leach (GNU GPL v3).
# License: ../../references/cem2d-v1.1/LICENSE-GPL-3.0.txt
"""Simulation scheduling, reporting, restart input and iteration counters."""
import math
from . import model


def advance_wave_cycle(s, draw=model.rand_zero_to_one, report=None):
    """Headless numerical portion of original CEMmain().

    Return False on its shoreline-search early return or final step.
    GUI events and application restart/exit are not reproduced. An optional
    report(event, state) callback preserves output scheduling.
    """
    from pathlib import Path
    if report is not None and s.counter == 0:
        report("results", s)
    draw()  # Original CEMmain discards one random draw before wave selection.
    if s.autorestart == 1 and s.counter == 0:
        s.WaveIn = 0
        values = Path(f"INPUT_FILES/UA_WaveClimate/UA_WC_Run_{s.Restart_count}.txt").read_text().replace(",", " ").split()
        s.Asym, s.Highness = float(values[0]), 1-float(values[1])
    s.WaveAngle = model.find_wave_angle(s, draw)
    if report is not None and s.Wavedata == "y":
        report("wave", s)
    for _ in range(math.ceil(s.Duration)):
        if not model.advance_morphology(s, draw):
            return False
        if report is not None:
            if s.counter == 0:
                report("image", s)
            if s.counter % s.Resuldata_freq == 0:
                report("results", s)
            if ((s.counter % s.SaveFrequency == 0 and s.counter > s.StartSavingAt)
                    or s.counter == s.StopAfter) and s.SaveImage == 1:
                report("image", s)
            if (s.counter == 0 or s.counter % s.SaveFrequency == 0) and s.SaveDEM == 1:
                report("dem", s)
        s.counter += 1
        s.cycle += s.time_factor/60
        s.time_factor = 86400.0
        if s.cycle >= s.save_time:
            s.save_time += s.saveinterval
        s.hit = 0
        if s.counter == s.StopAfter+1:
            return False
    return True
