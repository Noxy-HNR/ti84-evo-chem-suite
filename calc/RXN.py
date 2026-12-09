from ZZUI import run
def _1():
    from ZYRXN1 import do_predict
    do_predict()
def _2():
    from ZYRXN1 import do_given
    do_given()
def _3():
    from ZYRXN1 import do_mix
    do_mix()
def _4():
    from ZYRXN1 import do_soluble
    do_soluble()
def _5():
    from ZYRXN1 import do_activity
    do_activity()
def _6():
    from ZYRXN1 import do_acid
    do_acid()
def _7():
    from ZYRXN1 import do_redox
    do_redox()
def _8():
    from ZYRXN1 import do_type
    do_type()
run('RXN', ['Predict products', 'Ionic eqns, given products', 'Mix solutions: ppt?', 'Solubility of a compound', 'Activity series', 'Acid: protic / strong', 'Redox: ox/red + agents', 'Reaction type'], [_1, _2, _3, _4, _5, _6, _7, _8])
