#!/usr/bin/env python3
"""Confere o curso executando cada resposta: node -p "JSON.stringify(require('./curso.js'))" | python3 testes/curso.py"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

PRE = 'import builtins, sys\n_i = iter({!r})\ndef _in(p=""):\n    try: return next(_i)\n    except StopIteration: raise EOFError\nbuiltins.input = _in\nexec(compile({!r}, "aluno", "exec"), {{"__name__": "__main__"}})\n'

def roda(cod, entradas=()):
    try: r = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-c', PRE.format(list(entradas), cod)], capture_output=True, text=True, timeout=3, encoding='utf-8')
    except subprocess.TimeoutExpired: return 'LOOP'
    return 'ERRO' if r.returncode else r.stdout.rstrip()

def passa(ex, cod):
    m = ex.get('must')
    if m and not re.search(m[0], cod): return False
    return all(roda(cod + '\n' + (t[2] if len(t) > 2 else ''), t[0]) == t[1] for t in ex['t'])

def confere(item):
    onde, ex, tk = item; k = ex['k']; ruins = []
    if k in 'qb' and len(set(ex['a'])) != len(ex['a']): ruins.append('alternativa repetida')
    if tk:
        cod = ex.get('c') if k == 't' else '\n'.join(ex['l']) if k == 'o' else (ex['c'].replace('___', ex['a'][0]) if k == 'b' else '')
        try: compile(cod or '', 'x', 'exec')
        except SyntaxError as e: ruins.append(f'sintaxe: {e}')
        return onde, ruins
    if k == 't' and 'input(' not in ex['c'] and roda(ex['c']) != ex['o']: ruins.append('saída do exemplo: ' + roda(ex['c']))
    if k == 'q' and ex.get('c'):
        r = roda(ex['c'])
        if ex['p'].startswith(('O que aparece', 'E agora', 'E sem')):
            esperado = {'ERRO': 'Dá erro', '': 'Nada'}.get(r, r)
            if ex['a'][0] != esperado: ruins.append(f'resposta {ex["a"][0]!r}, real {esperado!r}')
        else: ruins += [] if r in ('ERRO', 'LOOP') or 'Quantas' in ex['p'] and str(len(r.split('\n'))) == ex['a'][0] else ['revisar: ' + r]
    if k == 'b':
        rs = [roda(ex['c'].replace('___', a), ['7']) for a in ex['a']]
        if rs[0] in ('ERRO', 'LOOP', ''): ruins.append('a resposta certa não roda: ' + rs[0])
        ruins += [f'também serve: {a}' for a, r in zip(ex['a'][1:], rs[1:]) if r == rs[0]]
    if k == 'o' and roda('\n'.join(ex['l']), ['5', 'sair']) in ('ERRO', 'LOOP', ''): ruins.append('não roda')
    if k == 'w':
        if not passa(ex, ex['sol']): ruins.append('a solução não passa')
        if passa(ex, ex['s']): ruins.append('o início já passa')
    return onde, ruins

itens = []
for u in json.load(sys.stdin):
    for i, l in enumerate(u['licoes']): itens += [(f'{u["id"]}.{i}.{j}', c, u.get('tk')) for j, c in enumerate(l['c'])]
    p = {'k': 'w', **u['projeto']}
    if u.get('tk'):
        assert all(re.search(r, p['sol']) for r, _ in p['regras']) and not all(re.search(r, p['s']) for r, _ in p['regras'])
    else: itens.append((u['id'] + '.projeto', p, False))
with ThreadPoolExecutor(8) as ex: falhas = [(o, r) for o, r in ex.map(confere, itens) if r]
for o, r in falhas: print(o, r)
print(len(itens), 'cartões conferidos,', len(falhas), 'com problema')
sys.exit(bool(falhas))
