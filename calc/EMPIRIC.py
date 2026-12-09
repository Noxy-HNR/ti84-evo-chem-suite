from ZZUI import run
def _1():
    from ZYEMPI1 import do_masses
    do_masses()
def _2():
    from ZYEMPI1 import do_combustion
    do_combustion()
def _3():
    from ZYEMPI1 import do_molecular
    do_molecular()
run('EMPIRIC', ['From grams or %', 'Combustion analysis', 'Molecular from empirical'], [_1, _2, _3])
