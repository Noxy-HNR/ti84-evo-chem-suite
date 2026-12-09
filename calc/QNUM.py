from ZZUI import run
def _1():
    from ZYQNUM1 import do_check
    do_check()
def _2():
    from ZYQNUM1 import do_sets
    do_sets()
def _3():
    from ZYQNUM1 import do_count
    do_count()
def _4():
    from ZYQNUM1 import do_config
    do_config()
def _5():
    from ZYQNUM1 import do_atom
    do_atom()
def _6():
    from ZYQNUM2 import do_en
    do_en()
def _7():
    from ZYQNUM2 import do_polar
    do_polar()
def _8():
    from ZYQNUM2 import do_photon
    do_photon()
def _9():
    from ZYQNUM3 import do_hline
    do_hline()
run('QNUM', ['Check n,l,ml,ms', 'All sets for subshell', 'Max e- for n,l,ml,ms', 'Config -> element', 'Atom/ion/isotope facts', 'Trend: EN, size, IE', 'Bond polarity dEN', 'Photon: lambda nu E', 'H atom line (Rydberg)'], [_1, _2, _3, _4, _5, _6, _7, _8, _9])
