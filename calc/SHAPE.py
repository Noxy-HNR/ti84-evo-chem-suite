from ZZUI import run
def _1():
    from ZYSHAP1 import do_analyze
    do_analyze()
def _2():
    from ZYSHAP1 import do_forms
    do_forms()
def _3():
    from ZYSHAP1 import do_compare
    do_compare()
run('SHAPE', ['Analyze molecule/ion', 'All Lewis forms + FC', 'Compare polarity'], [_1, _2, _3])
