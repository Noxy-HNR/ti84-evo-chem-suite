# CHEM 1450 suite — TI-84 Evo

## Start here: `ASTART`

On the calculator, run **`ASTART`** (it sorts to the top of the file
list). Pick a topic; the bigger topics then ask for a group (Reactions:
Equations + products, Acids + redox, Moles + yield, Solutions). Then pick
the kind of question in plain words, such as "Reactant in solution".
ASTART opens the right program already on that step, and after that one
problem you land back on the same list. Every list fits one screen
(7 choices at most). Option `7` searches by a word (`redox`,
`dilution`, `Hess`...), listing tools with that word in their name first.

A printable 5 × 3 in index card, [`CHEATSHEET.html`](CHEATSHEET.html),
lists each program with the questions it answers plus the typing rules.
Open it in a browser and print at 100% (not "fit to page") on a 3 × 5
card, or print on letter paper and cut it out.

## What goes on the calculator

Send every `.py` file in the top folder: **38 files**. 17 are programs
(ASTART, 13 exam tools, and the graphical `PTABLE`, `RYDBERG` and
`LEWIS`); the 21 named `ZZ...` are support modules that sort to the
bottom of the list and are never run directly. If an older upload put
`ZZFORM.py` on the calculator, delete it: it has been split up.

`extras/` holds files that stay off the calculator during exams:
`SHELLCHK` (send once to probe the device, then delete), `DIAG` (a
drawing probe), and `ORBITAL`, `HYBRID` and `VSEPR`, whose content is
now covered by QNUM (orbital box diagrams) and SHAPE (VSEPR and
hybridization). They still work if you want them.

| Graphical program | What it is |
|---|---|
| `PTABLE.py` | Graphical periodic table, cursor navigation, element detail. |
| `RYDBERG.py` | Rydberg / photon-energy solver, worked out step by step. |
| `LEWIS.py` | Formula-driven Lewis structure builder with worksheet steps and resonance forms. |

PTABLE loads `ZZCHEM`, RYDBERG loads `ZZRYD` and LEWIS loads `ZZLEWB`;
each runs its own screen loop.

## Exam tools (shell programs)

Thirteen programs for the calculation-heavy exam questions. Unlike the
graphical tools above, these run in the Python **shell**: they use only
`print()` and `input()` and never touch `ti_draw`. You type a formula or
number, press ENTER, and the worked steps scroll by (they pause every 9
lines; press ENTER to continue). Every menu has `0 Exit`, and typing `q`
at any prompt goes back to the menu.

| Program | What it answers |
|---|---|
| `MOLAR` | Molar mass (handles `Fe2(CO3)3`, `(CH3)3COH`, hydrates), % composition, g ↔ mol, total valence e⁻, oxidation states, ionic formula from two ions or from two elements (Mg + N → Mg₃N₂), naming ionic and binary covalent compounds (N₂O₄ → dinitrogen tetroxide, and back), ionic vs molecular |
| `STOICH` | Balance an equation, check whether a given equation is balanced (atoms **and** charge), limiting reagent, theoretical and % yield, gas volume of a product, molarity solved for M, mass or volume, ion concentrations, dilution, density, unit/prefix conversion, and "known amount of A → moles, grams, solution volume or gas volume of B" |
| `GAS` | PV = nRT for any variable (mmHg, kPa, mL and °C converted), molar mass and density of a gas, combined gas law, Maxwell–Boltzmann speeds and the speed where f(v) is a given fraction of the peak, Graham's law, v_rms ↔ T or M with average kinetic energy |
| `EMPIRIC` | Empirical formula from grams or %, combustion analysis (O by difference), molecular formula from molar mass |
| `BONDS` | ΔH from bond energies (asks for each bond value, so you can type the ones from your sheet), heat for a given mass, Born–Haber cycle solved for any one unknown, bond length/strength ranking |
| `SIGMAPI` | σ and π counts plus each atom's hybridization from a condensed structure (`HC#CCH2CH2C#CH`), or σ/π from formula + ring count (ibuprofen) |
| `RXN` | Predict products (precipitation, gas-forming, neutralization, single replacement), molecular / total ionic / net ionic equations, precipitates when solutions are mixed, combustion products, solubility rules with the dissolution equation (Fe₂(SO₄)₃(s) → 2Fe³⁺(aq) + 3SO₄²⁻(aq)), activity series, mono/di/triprotic and strong/weak, which element is oxidized/reduced plus the oxidizing and reducing agents (equations or half-reactions), reaction type (precipitation, acid-base, combustion, gas evolution, redox, synthesis, decomposition) |
| `QNUM` | Check (n, l, mₗ, mₛ), list every set for a subshell, count electrons for given quantum numbers, configuration → element, atom/ion/isotope facts (protons, electrons, neutrons from `37Cl` or `Cl-37`, valence e⁻, shells, orbital box diagram, unpaired e⁻), ordering by electronegativity, atomic size or ionization energy, bond polarity, photon λ ↔ ν ↔ E with spectrum region |
| `SHAPE` | Lewis summary with formal charges, every alternative structure, VSEPR shape, electron geometry, hybridization and polarity. Handles odd-electron species (NO, NO₂) and expanded octets |
| `THERMO` | ΔH°, ΔS° and ΔG° of reaction from the course table of ΔH°f, ΔG°f and S° (365 entries), spontaneity, crossover temperature, ΔG at another T, K, heat for a given mass, standard formation reactions (elements as the course table lists them, e.g. C(s, graphite), S₈, P₄), Hess's law from step equations, q from a given ΔH and a mass (or the mass for a given q) |
| `MEASURE` | Count sig figs, a sig-fig calculator for mixed `+ − × ÷ ( )` (rule applied at each step), scientific notation ↔ decimal, compound units (g/cm³ → kg/m³, km/h → m/s), dosage by body weight (mg/kg × lb → mg → mL), isotope average mass and two-isotope abundances |
| `GASMIX` | Gas collected over water (P_gas = P_total − P_H₂O, then moles and mass), mole fractions and partial pressures from grams, moles or particle counts in a sketch, total pressure from partial pressures |
| `HEAT` | q = mcΔT for any variable, heat transfer between two objects (hot metal into water: solves an initial temperature, the final temperature, a mass or a c; "water rose 3 °C" can be typed as `d3`), coffee-cup ΔH, phase change q = nΔH, the course specific-heat / phase table |

### Which files each program needs

**Naming rule:** anything starting with `ZZ` is a shared support module,
never a program to run. The prefix also sorts them to the bottom of the
calculator's program list, out of the way.

The support code is cut into many small files on purpose. The calculator
compiles a whole file at once when it loads it, and the first upload hit
a MemoryError loading the old 42 KB `ZZFORM`. Now no support file is over
18 KB, each tool loads only the pieces it uses, and ASTART unloads its own
menus (`ZZMENU`) before it opens a tool.

| Program | Also needs |
|---|---|
| `ASTART` | ZZMENU, plus whatever the chosen tool needs |
| `MEASURE` | ZZNUM, ZZUI, ZZMEAS |
| `MOLAR` | ZZNUM, ZZUI, ZZELEM, ZZION, ZZNAME |
| `STOICH` | ZZNUM, ZZUI, ZZELEM, ZZEQN, ZZSTO, ZZGASL |
| `EMPIRIC` | ZZNUM, ZZUI, ZZELEM, ZZEMP |
| `GAS` | ZZNUM, ZZUI, ZZELEM, ZZGASL |
| `GASMIX` | ZZNUM, ZZUI, ZZELEM, ZZGASL, ZZSTO |
| `RXN` | ZZNUM, ZZUI, ZZELEM, ZZION, ZZEQN, ZZRXN |
| `QNUM` | ZZNUM, ZZUI, ZZELEM, ZZQN, ZZCHEM |
| `SHAPE` | ZZNUM, ZZUI, ZZELEM, ZZATOM |
| `SIGMAPI` | ZZNUM, ZZUI, ZZELEM, ZZBOND |
| `BONDS` | ZZNUM, ZZUI, ZZELEM, ZZEQN, ZZBOND |
| `HEAT` | ZZNUM, ZZUI, ZZELEM, ZZHEAT |
| `THERMO` | ZZNUM, ZZUI, ZZELEM, ZZEQN, ZZTHERM, ZZHESS |
| `PTABLE` / `RYDBERG` / `LEWIS` | ZZCHEM / ZZRYD / ZZLEWB |

Typing a short-form charge such as `NH4+` also loads `ZZION` on the spot,
so keep every file on the calculator.

Simplest option: send every `.py` file in the top folder (38 files).
The `tests/` and `extras/` folders stay on the computer.

### Typing on the calculator

- **Element symbols are case-sensitive**: `Co` is cobalt, `CO` is carbon monoxide.
- **On the Evo keypad** the `^` key types `**`; the tools read `**` as `^`, so `SO4**2-` works. For the reaction arrow you can type `:` instead of `->` (`CH4 + O2 : CO2 + H2O`). Other symbols (`#`, `=`, `>`) are in the `a A #` soft-key menu.
- **Charges** use `^`: `SO4^2-`, `Co^2+`. Short forms like `NH4+`, `Fe3+` and `SO42-` also work for a single ion. Inside an equation, always use `^`.
- **Equations** use `->` or `=` between the two sides: `H2SO4 + NaOH -> Na2SO4 + H2O`.
- **Units** follow the number: `760. mmHg`, `145 mL`, `50.0 C`, `5.24 mg`, `275 mL 0.725 M`.
- **Unknowns**: type `x` (or `?`).
- **Triple bonds**: `#`, or `~` / `%` if `#` is hard to reach. Double bonds use `=`. Write C=O groups in a chain as a branch: `CH3C(=O)OH`.
- **Sig figs come from what you type.** `50.` has 2, `50` has 1, `760.` has 3. Answers are rounded to match. Table values (bond energies, IE, EA) are treated as exact to the ones place.

### Known limits

- `SHAPE` handles one central atom. For chains (C₂H₆, H₂O₂) use `SIGMAPI`.
- `BONDS` defaults are the course bond-energy table (61 bonds). When a question supplies its own values (like the acetylene problem), type them at each prompt; ENTER keeps the table value.
- Solubility follows the course "General solubility rules" sheet (so CaF₂ is insoluble and Ca(OH)₂ soluble); pairs the course solubility *table* marks "slight" get a note. The activity series is the course list (Li … Pd, Au).
- Constants come from the course "Fundamental constants" sheet (R = 0.0820574 and 8.31446, h = 6.62607×10⁻³⁴, N_A = 6.02214×10²³). Units cover every SI prefix on the course prefix table plus lb, oz, ton, t, Da/u, in, ft, yd, mi, qt, fl oz (`floz`), gal, eV, cal, N, W, atm, torr, mmHg, bar, psi.
- `THERMO` uses the course table exactly as printed. A few entries look unusual next to other references (Ca²⁺(g) −1913.107, Cr³⁺(aq) −1971.0, SrCl₂ −1220.1 vs SrCO₃ −828.9, Al(OH)₃ ΔG°f −1147.25, Hg(s) −2.29, HBr(g) has no ΔH°f). They are kept because the answer keys use them; THERMO asks you to type a value the table leaves blank.
- `GASMIX` asks for the vapor pressure of water; no table is built in. A number typed without a unit means atm (pressure) and K (temperature), the same as `GAS`. Send the course vapor-pressure table and it can be added.
- Atomic size and ionization-energy ordering follow the periodic trend (position in the table). Pairs the trend can't decide are flagged, and the real IE exceptions (Be > B, N > O, Mg > Al, P > S) are printed as warnings.
- Formation reactions write sulfur as S₈ and phosphorus as P₄ because that is how the course table lists them; ALEKS sometimes writes S(s).
- Hess's law matches species by formula and state; if any equation leaves states off, states are ignored for all of them.
- `HEAT`: zinc and other metals not on the specific-heat sheet are asked for; problems give their c.
- The largest-dipole comparison in `SHAPE` is an estimate: polar shape plus largest ΔEN.

### Testing on the desktop

```
python tests/test_exam.py   # 184 checks: exam questions, course tables, review topics
python tests/test_ui.py     # drives all 14 programs (incl. ASTART) by keystroke
python tests/test_fuzz.py   # 1280 runs typing junk at every prompt: no tracebacks
python tests/lint_ti.py     # flags Python features TI's build lacks
```

`test_ui.py` runs each program exactly as the calculator would (importing
it runs it), feeds keystrokes to `input()`, and checks that answers appear,
that nothing crashes, and that no printed line is wider than 32 columns.
Add `-v` to see the full transcripts. `test_fuzz.py` answers every prompt
of every menu item with blanks, letters, `0`, `999`, `1e999` and so on;
each program must report the problem and return to its menu.

### First upload checklist

Send `extras/SHELLCHK.py` once and run it first. It needs no other files, and in about 30 seconds it
answers what the desktop cannot:

1. **Shell size.** The programs assume 32 columns and pause every 9
   lines. If the shell is smaller, change `WIDTH` in `ZZNUM.py` and
   `PAGE` in `ZZUI.py`. GAS's menu is 11 lines, so its title may
   scroll off.
2. **Float precision.** The rounding code is written to survive
   single-precision floats, but SHELLCHK reports which you have.
3. **Typing.** `input()` itself, lowercase letters, and the symbols
   `^ # ~ % [ ] : = - > ( )`. `x` works wherever `?` is asked for, and
   `~` or `%` work wherever `#` is.
4. **Memory.** The Evo's Python memory is about 190 KB when the app is
   freshly opened. Programs run earlier in the same session can keep
   memory in use, so if tools report out of memory, quit the Python app
   (2nd QUIT), reopen it and try again. Each tool now unloads its support
   files when you exit it. SHELLCHK loads each support file on its own and prints
   how much memory it used, then the largest load and the free memory
   at the start. Send those numbers back if any tool still reports
   out of memory. If one does, run that tool straight from the file
   list instead of through ASTART: ASTART frees its menus first, but
   its own small loop still stays in memory.

### About the file names

These are named in TI's 8-character uppercase style rather than
`chemistry_core.py` / `periodic_table.py` / `orbitals.py` /
`rydberg.py`. TI program names have historically been capped at eight
characters, and every working Evo program to hand follows that
(`PERIODIC.py`, and your own `PTABLE`/`ORBITAL`/`RYDBERG`). I could not
find the Evo's naming rule stated anywhere in TI's published
documentation, so this is the conservative choice, not a verified one.

If the Evo does accept long lowercase names, renaming is safe: the only
coupling is the line `from ZZCHEM import *` at the top of each
program. Rename the file and that line together.

## Controls

**PTABLE**

    LEFT/RIGHT   previous / next atomic number
    UP/DOWN      move up or down the column
    ENTER        element detail
    CLEAR        exit

    In detail:   ENTER opens the orbital diagram for the outermost
                 subshell, LEFT/RIGHT step between elements,
                 CLEAR goes back.

**ORBITAL** (in `extras/`) — pick "Type notation" and enter something like `2p4`, or
"Build with arrows" to assemble the subshell without the keyboard.
ENTER replays the animation, CLEAR returns to the menu.

**RYDBERG** — arrow keys throughout. In a worked answer, ENTER shows
the visible-spectrum bar and UP/DOWN scrolls back through the steps.

**HYBRID** (in `extras/`) — the chart maps 2–6 total regions (sigma bonds plus lone
pairs) to hybridization and electron-domain geometry. UP/DOWN highlights
a row, ENTER explains how to count regions, and CLEAR exits.

**VSEPR** (in `extras/`) — the worksheet chart maps total electron regions (sigma bonds
plus lone pairs) against central-atom lone pairs. The selected cell shows
AXmEn, molecular shape, approximate bond angle, hybridization, and a
schematic. Arrow keys move among the valid cells; ENTER shows a short
guide; CLEAR exits.

**LEWIS** — choose a common molecule/ion from the startup list or select
Custom formula. In the formula editor, UP/DOWN selects a row, LEFT/RIGHT
changes its element, and 2ND switches to count editing so UP/DOWN changes
the count (0–6). Select Charge to set an ion charge with LEFT/RIGHT.
ENTER draws the structure directly; LEFT/RIGHT cycles equivalent
resonance forms. Custom structures support one central atom and terminal
atoms; multi-center skeletons such as C2H6 are not supported.

## Chemistry notes

**Electron configurations are the measured ground states, not a naive
Aufbau computation.** Configurations are generated from Z by the
Madelung (n+l) rule, then 19 elements are corrected to their real
configurations:

    Cr Cu Nb Mo Ru Rh Pd Ag La Ce Gd Pt Au Ac Th Pa U Np Cm

Chromium really is `4s1 3d5`, copper `4s1 3d10`, and palladium is
`4d10` with a completely empty 5s. A program that "computed" these
would hand you the wrong answer for exactly the elements most likely to
be on an exam, so the detail screen also flags them with
`! breaks Aufbau`.

Lawrencium is *not* in that list. PubChem gives Lr as
`[Rn] 5f14 6d1 7s2`, which is what plain Aufbau already produces, so it
needs no correction. Some texts print the 2015 measured
`[Rn] 5f14 7s2 7p1` instead — if your course uses that, add it to
`EXCEPTIONS` in `ZZCHEM.py`.

Configurations are written in **filling order** (`4s` before `3d`),
which is the order the course asks you to write them in.

Valence counts key on the period rather than on the largest occupied
shell. That is what keeps palladium at 10 instead of 18.

Atomic masses are the IUPAC conventional values from a standard
gen-chem table.

**Rydberg** uses `Rb = 1.097e-2 nm^-1`, so wavelengths come out in
nanometres directly, matching the course formula sheet. Answers are
rounded to **four significant figures** — the constant only carries
four, so reporting `656.3355 nm` would claim precision the input never
had.

## How this was verified

`ZZCHEM.py` is plain Python with no calculator imports, so it can be
exercised directly:

```python
from ZZCHEM import *
config_string(electron_configuration(24))   # 1s2 2s2 2p6 3s2 3p6 4s1 3d5
from_levels(3, 2)[0]                        # 656.3 nm, H-alpha
```

Before release it was checked against a desktop harness (that harness is not part of this repository) that confirmed:

- every configuration sums to Z, and no subshell exceeds its capacity
- the 19 exceptions match PubChem field by field
- valence equals the group number across the whole main group and
  d block — the case that catches palladium
- Hund's rule for every s/p/d/f occupancy, with the animation's fill
  order replaying to the same result
- the Rydberg solvers against the known hydrogen lines: H-α 656.3 nm,
  H-β 486.1 nm, Lyman-α 121.5 nm, Paschen 1876 nm, plus round trips
  through energy and kJ/mol

The three programs were also driven under stand-in `ti_draw` /
`ti_system` modules — importing a program *is* running it, exactly as
on the calculator — validating that colours stay in range, nothing is
drawn off the 320×210 screen, no text is wider than the display, and
no text is painted over before it is ever shown.

## What is verified, and what is not

Grounded in TI's documentation, the community Evo reference, and a
working Evo program:

- Screen is 320×210, origin top-left, `get_screen_dim()` → `[319, 209]`
- `draw_text` is a fixed 10 px per character; `y` is the baseline
- `set_color(r, g, b)` takes three ints, `set_pen` takes two strings
- Evo key codes: left 24, up 25, right 26, down 34, `2nd` 21,
  `clear` 45, `enter` 105
- `from PROGRAM import *` is TI's cross-program import, and importing
  **runs** the program — which is why `ZZCHEM.py` defines names and
  nothing else

Two things are deliberately defensive:

- `use_buffer()` / `paint_buffer()` are not in TI's published function
  list but are used by a working Evo program, so they are probed with
  `hasattr` and fall back to unbuffered drawing.
- `input()` is the one call that could not be confirmed against the
  hardware docs. TI documents the CE as returning to the shell on
  `CLEAR`, while the Evo keeps a graphics screen up throughout, so
  mixing a shell prompt into a drawn screen is untested. `ORBITAL`
  offers typed entry because that is the natural way to enter `2p4`,
  but if the prompt is unavailable it falls through to the arrow
  picker. `RYDBERG` never calls `input()` at all.

The TI-84 Plus CE keypad map on education.ti.com does **not** apply to
the Evo — it gives `enter` as 13 and `clear` as 9, against the Evo's
105 and 45.
