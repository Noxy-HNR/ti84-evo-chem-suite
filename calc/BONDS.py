from ZZUI import run
def _1():
    from ZYBOND1 import do_enthalpy
    do_enthalpy()
def _2():
    from ZYBOND1 import do_born
    do_born()
def _3():
    from ZYBOND1 import do_rank
    do_rank()
def _4():
    from ZYBOND1 import do_lookup
    do_lookup()
run('BONDS', ['dH from bond energies', 'Born-Haber cycle', 'Rank bond length/energy', 'Look up a bond energy'], [_1, _2, _3, _4])
