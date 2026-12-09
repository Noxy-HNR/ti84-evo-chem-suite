from ZZUI import run
def _1():
    from ZYGAS1 import do_ideal
    do_ideal()
def _2():
    from ZYGAS1 import do_molar
    do_molar()
def _3():
    from ZYGAS1 import do_density
    do_density()
def _4():
    from ZYGAS1 import do_combined
    do_combined()
def _5():
    from ZYGAS1 import do_speeds
    do_speeds()
def _6():
    from ZYGAS1 import do_fraction
    do_fraction()
def _7():
    from ZYGAS1 import do_ratio
    do_ratio()
def _8():
    from ZYGAS1 import do_graham
    do_graham()
def _9():
    from ZYGAS1 import do_rms
    do_rms()
run('GAS', ['PV = nRT (any var)', 'Molar mass of gas', 'Gas density', 'Combined gas law', 'MB speeds vmp/avg/rms', 'Speed at % of peak', 'f(v)/f(peak) at v', 'Graham effusion', 'v_rms <-> T or M'], [_1, _2, _3, _4, _5, _6, _7, _8, _9])
