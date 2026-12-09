from ZZUI import run
def _1():
    from ZYMEAS1 import do_count
    do_count()
def _2():
    from ZYMEAS1 import do_calc
    do_calc()
def _3():
    from ZYMEAS1 import do_sci
    do_sci()
def _4():
    from ZYMEAS1 import do_units
    do_units()
def _5():
    from ZYMEAS1 import do_dose
    do_dose()
def _6():
    from ZYMEAS1 import do_isotope
    do_isotope()
run('MEASURE', ['Count sig figs', 'Sig-fig calculator', 'Sci notation <-> decimal', 'Compound unit convert', 'Dosage by weight', 'Isotope average mass'], [_1, _2, _3, _4, _5, _6])
