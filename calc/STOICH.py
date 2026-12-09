from ZZUI import run
def _1():
    from ZYSTOI1 import do_balance
    do_balance()
def _2():
    from ZYSTOI1 import do_check
    do_check()
def _3():
    from ZYSTOI1 import do_limiting
    do_limiting()
def _4():
    from ZYSTOI1 import do_molarity
    do_molarity()
def _5():
    from ZYSTOI1 import do_dilution
    do_dilution()
def _6():
    from ZYSTOI1 import do_density
    do_density()
def _7():
    from ZYSTOI2 import do_convert
    do_convert()
def _8():
    from ZYSTOI2 import do_react
    do_react()
run('STOICH', ['Balance equation', 'Check if balanced', 'Limiting / % yield / gas', 'Molarity (any var)', 'Dilution M1V1=M2V2', 'Density d=m/V', 'Unit / prefix convert', 'Moles A -> B, soln, gas'], [_1, _2, _3, _4, _5, _6, _7, _8])
