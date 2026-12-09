from ZZUI import run
def _1():
    from ZYHEAT1 import do_q
    do_q()
def _2():
    from ZYHEAT1 import do_transfer
    do_transfer()
def _3():
    from ZYHEAT2 import do_coffee
    do_coffee()
def _4():
    from ZYHEAT2 import do_phase
    do_phase()
def _5():
    from ZYHEAT2 import do_lookup
    do_lookup()
run('HEAT', ['q = m c dT (any var)', 'Heat transfer, 2 objects', 'Coffee-cup dH', 'Phase change q = n dH', 'Specific heat / phase table'], [_1, _2, _3, _4, _5])
