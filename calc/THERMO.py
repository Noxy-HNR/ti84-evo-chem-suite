from ZZUI import run
def _1():
    from ZYTHER1 import do_reaction
    do_reaction()
def _2():
    from ZYTHER1 import do_gibbs_t
    do_gibbs_t()
def _3():
    from ZYTHER1 import do_lookup
    do_lookup()
def _4():
    from ZYTHER2 import do_manual
    do_manual()
def _5():
    from ZYTHER2 import do_formation
    do_formation()
def _6():
    from ZYTHER2 import do_hess
    do_hess()
def _7():
    from ZYTHER2 import do_qmass
    do_qmass()
run('THERMO', ['dH dS dG of reaction', 'dG at another T + K', 'Look up a substance', 'dH from typed dHf values', 'Formation reaction', "Hess's law", 'q from dH + mass'], [_1, _2, _3, _4, _5, _6, _7])
