from ZZUI import run
def _1():
    from ZYSIGM1 import do_condensed
    do_condensed()
def _2():
    from ZYSIGM1 import do_formula
    do_formula()
run('SIGMAPI', ['Condensed structure', 'Formula + rings (DoU)'], [_1, _2])
