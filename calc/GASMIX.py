from ZZUI import run
def _1():
    from ZYGASM1 import do_water
    do_water()
def _2():
    from ZYGASM1 import do_fraction
    do_fraction()
def _3():
    from ZYGASM1 import do_dalton
    do_dalton()
run('GASMIX', ['Gas collected over water', 'Mole fraction + partial P', 'Partial P -> total + x'], [_1, _2, _3])
