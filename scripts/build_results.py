# Builds results.json from the six GaDOE 2025-26 Georgia Milestones workbooks.
# One row per McIntosh County test, with Georgia's figures beside it and
# McIntosh's rank among all Georgia school systems reporting that test.
import openpyxl, json, sys, os
# Usage: python3 build_results.py <folder with the six GaDOE workbooks>
UP = (sys.argv[1].rstrip('/') + '/') if len(sys.argv) > 1 else './input/'
F = {
 'eog_sys': UP+'Spring_2026_EOG_-_System_Level_-_All_Grades.xlsx',
 'eog_state': UP+'Spring_2026_EOG_-_State_Level_-_All_Grades.xlsx',
 'eoc_sys': UP+'2025-2026_EOC_-_System_Level.xlsx',
 'eoc_state': UP+'2025-2026_EOC_-_State_Level.xlsx',
}
def table(path, sheet):
    ws = openpyxl.load_workbook(path, read_only=True)[sheet]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    g, s = rows[1], rows[2]; n = max(len(g), len(s))
    g += [None]*(n-len(g)); s += [None]*(n-len(s))
    cols, last = [], None
    for j in range(n):
        if g[j] is not None: last = ' '.join(str(g[j]).split())
        if s[j] is not None: cols.append(last+' | '+' '.join(str(s[j]).split()))
        elif g[j] is not None: cols.append(last)
        else: cols.append(None)
    return [dict(zip(cols, r)) for r in rows[3:] if any(v is not None for v in r)]
def num(v):
    return round(float(v), 1) if isinstance(v, (int, float)) else None
def pick(row, prefix, name):
    for k, v in row.items():
        if k and k.replace(' ', '').lower() == (prefix+name).replace(' ', '').lower(): return v
    return None
def reading(row):
    for k, v in row.items():
        if k and k.startswith('Reading Status') and 'or Above' in k: return num(v)
    return None
TESTS = []
for g in range(3, 9):
    subs = ['English Language Arts', 'Mathematics'] + (['Science'] if g in (5, 8) else []) + (['Social Studies'] if g == 8 else [])
    for s in subs: TESTS.append(('eog', g, s))
for s in ['Lit & Comp II', 'Algebra CC', 'Biology', 'US History']: TESTS.append(('eoc', None, s))
SUBJ = {'English Language Arts': 'ELA', 'Mathematics': 'Math', 'Science': 'Science', 'Social Studies': 'Social Studies',
        'Lit & Comp II': 'ELA', 'Algebra CC': 'Math', 'Biology': 'Science', 'US History': 'Social Studies'}
EOC_LABEL = {'Lit & Comp II': 'Lit & Comp II', 'Algebra CC': 'Algebra C&C', 'Biology': 'Biology', 'US History': 'US History'}
out = []
for kind, g, s in TESTS:
    if kind == 'eog':
        sysrows = table(F['eog_sys'], f'System - Grade {g}')
        st = table(F['eog_state'], f'State - Grade {g}')[0]
        pre, sgppre = s + ' | ', 'SGP ' + s + ' | '
        school = 'Todd Grant Elementary' if g <= 5 else 'McIntosh County Middle'
        label, band, order = f'Grade {g}', 'EOG', g
    else:
        sysrows = table(F['eoc_sys'], f'System - {s}')
        st = table(F['eoc_state'], f'State - {s}')[0]
        pre, sgppre = '', 'SGP | '
        school, label, band, order = 'McIntosh County Academy', EOC_LABEL[s], 'EOC', 9
    mc = [r for r in sysrows if r.get('System Name') == 'MCINTOSH COUNTY'][0]
    get = lambda r, f: num(pick(r, pre, f))
    ranked = sorted([num(pick(r, pre, '% Proficient Learner & Above')) for r in sysrows
                     if num(pick(r, pre, '% Proficient Learner & Above')) is not None], reverse=True)
    mcp = get(mc, '% Proficient Learner & Above')
    ntest = pick(mc, pre, 'Number Tested')
    row = {
        'key': f'{SUBJ[s]} {label}', 'subject': SUBJ[s], 'test': label, 'band': band, 'order': order,
        'school': school, 'tested': int(ntest),
        'beginning': get(mc, '% Beginning Learner'), 'developing': get(mc, '% Developing Learner'),
        'proficient': get(mc, '% Proficient Learner'), 'distinguished': get(mc, '% Distinguished Learner'),
        'prof_plus': mcp, 'ga_prof_plus': get(st, '% Proficient Learner & Above'),
        'ga_beginning': get(st, '% Beginning Learner'),
        'mean_scale': get(mc, 'Mean Scale Score'), 'ga_mean_scale': get(st, 'Mean Scale Score'),
        'reading_gl': reading(mc) if SUBJ[s] == 'ELA' else None,
        'ga_reading_gl': reading(st) if SUBJ[s] == 'ELA' else None,
        'sgp_median': num(pick(mc, sgppre, 'SGP Median')),
        'sgp_low': num(pick(mc, sgppre, '% SGP Low Growth')),
        'sgp_typical': num(pick(mc, sgppre, '% SGP Typical Growth')),
        'sgp_high': num(pick(mc, sgppre, '% SGP High Growth')),
        'state_rank': ranked.index(mcp) + 1, 'systems_reporting': len(ranked),
    }
    row['gap'] = round(row['prof_plus'] - row['ga_prof_plus'], 1)
    out.append(row)
code = open(sys.argv[0]).read()
meta = [{'label': 'build_results.py', 'value': code, 'type': 'code', 'lang': 'python'},
        {'label': 'Input', 'value': 'GaDOE 2025-26 Georgia Milestones workbooks: Spring 2026 EOG System Level and State Level (all grades); 2025-2026 EOC System Level and State Level'},
        {'label': 'Note', 'value': 'Algebra C&C district row (68 tested) includes 1 MCMS tester; the MCA school row shows 67. Algebra SGP is suppressed (3 students received one).'}]
json.dump({'rows': out, 'meta': meta[1:]}, open('results.json', 'w'), indent=1)
for r in out: print(r['key'], r['tested'], r['prof_plus'], r['ga_prof_plus'], r['gap'], r['sgp_median'], r['reading_gl'], r['state_rank'], '/', r['systems_reporting'])
