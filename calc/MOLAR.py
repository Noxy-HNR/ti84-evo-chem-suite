from ZZUI import run
def _1():
    from ZYMOLA1 import do_mass
    do_mass()
def _2():
    from ZYMOLA1 import do_percent
    do_percent()
def _3():
    from ZYMOLA1 import do_convert
    do_convert()
def _4():
    from ZYMOLA1 import do_valence
    do_valence()
def _5():
    from ZYMOLA1 import do_ox
    do_ox()
def _6():
    from ZYMOLA1 import do_ionic
    do_ionic()
def _7():
    from ZYMOLA1 import do_name
    do_name()
run('MOLAR', ['Molar mass', '% composition', 'grams <-> moles', 'Total valence e-', 'Oxidation states', 'Ionic formula / 2 elems', 'Name / ionic or molec.'], [_1, _2, _3, _4, _5, _6, _7])
