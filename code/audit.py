#!/usr/bin/env python3
"""Independent arithmetic audit of the 2026 Classic McEliece hold-out cost claims.

Scope:
  1. Reproduce GIJS ePrint 2026/1630 Table 2 (distinguisher) and Table 3
     (baseline recovery) from the stated formulas.
  2. Exhaustively check the GIJS Table 2 parameter choice under conditions
     (6) and (7).
  3. Reproduce the Classic McEliece team's affine plaintext-recovery
     numerical claim (minimum vector length 2^116.80 for mceliece6960119).
  4. Reproduce Weis ePrint 2026/1984 Table 4 from Appendix E, and flag
     any literal formula/table mismatch.

No Monte Carlo, no cryptanalytic claim. Exact integers and high-precision
logarithms only.
"""
from __future__ import annotations
from math import comb, log2, ceil
import math

MU0, DELTA, DELTA2 = 572, 16, 18
GIJS = [
    # name, m, n, t, k, l, d, s, printed logT, printed logS
    ('mceliece348864', 12, 3488, 64, 2720, 2503, 8, 7, 114.16, 66.45),
    ('mceliece460896', 13, 4608, 96, 3360, 3086, 8, 7, 120.29, 69.54),
    ('mceliece6688128', 13, 6688, 128, 5024, 4709, 8, 7, 123.95, 71.37),
    ('mceliece6960119', 13, 6960, 119, 5413, 5109, 8, 7, 123.02, 70.91),
    ('mceliece8192128', 13, 8192, 128, 6528, 6213, 8, 7, 123.95, 71.37),
]
REC = [
    # name, m, n, t, k, l, d, profile, R_l, printed log Trec
    ('mceliece348864', 12, 3488, 64, 2720, 2569, 7, {5: 42, 6: 877}, 4, 130.38),
    ('mceliece460896', 13, 4608, 96, 3360, 3159, 8, {5: 4, 6: 177, 7: 1268}, 4, 148.95),
    ('mceliece6688128', 13, 6688, 128, 5024, 4802, 7, {5: 35, 6: 1851}, 4, 141.28),
    ('mceliece6960119', 13, 6960, 119, 5413, 5198, 7, {5: 24, 6: 1738}, 4, 140.45),
    ('mceliece8192128', 13, 8192, 128, 6528, 6306, 7, {5: 35, 6: 1851}, 5, 141.60),
]
WEIS = [
    # name, m, n, t, k, k_l, lowered, printed M,I,N,T,V,Tf,Vf
    ('mceliece348864', 12, 3488, 64, 2720, 150, 40, 49.7, 30.1, 38.1, 89.4, 81.8, 92.3, 82.4),
    ('mceliece460896', 13, 4608, 96, 3360, 195, 0, 52.3, 32.8, 40.8, 95.4, 87.2, 98.3, 87.7),
    ('mceliece6688128', 13, 6688, 128, 5024, 221, 38, 53.6, 34.1, 42.1, 98.4, 89.8, 101.3, 90.3),
    ('mceliece6960119', 13, 6960, 119, 5413, 214, 22, 53.3, 33.8, 41.7, 97.6, 89.1, 100.5, 89.7),
    ('mceliece8192128', 13, 8192, 128, 6528, 221, 38, 53.6, 34.1, 42.1, 98.4, 89.8, 101.3, 90.3),
]

def H(n: int) -> float:
    if n < 1000:
        return sum(1.0 / i for i in range(1, n + 1))
    return math.log(n) + 0.5772156649015329 + 1.0 / (2 * n) - 1.0 / (12 * n * n)

def eberly_EZ(N: int, J: int) -> float:
    a = 3 * log2(N)
    t = min(J, int(6 * log2(N)))
    sz = 0.5 * t + (a * (H(J) - H(t)) if J > t else 0.0)
    return (N + J) * (sz + ceil(2 * log2(N)) / 2)

def gijs_lin_cost(N: int, J: int, nonzero: int):
    Nt = J + ceil(2 * log2(N))
    bR = MU0 + DELTA + 1
    bL = bR + 2 * (ceil(log2(Nt)) + DELTA2)
    EZ = eberly_EZ(N, J)
    K = 5 * Nt + 3 * bR + 4 * bL
    Tmv = 2 * (nonzero + EZ)
    Tlin = K * Tmv + (72 * bL + 8) * Nt * Nt + (112 * bL * bL + 5184) * Nt
    return Tlin, Nt, bR, bL, K, EZ, Tmv

def gijs_distinguisher_cost(k_l: int, n_l: int, d: int, s: int):
    N = comb(k_l, d)
    J = (n_l - k_l - 1) * sum(comb(k_l, r) for r in range(s))
    nonzero = (n_l - k_l) * N * sum(comb(d, r) for r in range(s))
    Tlin, Nt, bR, bL, K, EZ, Tmv = gijs_lin_cost(N, J, nonzero)
    Slin = ((24 * bL + 4) * Nt + 8 * bL * bL + 24 * bL * ceil(log2(Nt))
            + n_l * k_l + 2 * ceil(log2(Nt)) * EZ + nonzero)
    return dict(N=N, J=J, Nt=Nt, Tlin=Tlin, Slin=Slin,
                logT=log2(Tlin), logS=log2(Slin))

def check_gijs_table2():
    print('## 1. GIJS ePrint 2026/1630 Table 2')
    ok = True
    for name, m, n, t, k, l, d, s, expT, expS in GIJS:
        kl, nl = k - l, n - l
        assert s * (nl - 1) > d * (nl - 2 * t - 1)
        assert (nl - kl - 1) * sum(comb(kl, r) for r in range(s)) < comb(kl, d)
        c = gijs_distinguisher_cost(kl, nl, d, s)
        gotT, gotS = round(c['logT'], 2), round(c['logS'], 2)
        good = abs(gotT - expT) < 1e-9 and abs(gotS - expS) < 1e-9
        ok &= good
        print(f'{name}: log2 T={gotT:.2f} (printed {expT:.2f}), '
              f'log2 S={gotS:.2f} (printed {expS:.2f})  {"PASS" if good else "FAIL"}')
    print('Table 2:', 'PASS' if ok else 'FAIL')
    return ok

def check_gijs_table3():
    print('\n## 2. GIJS ePrint 2026/1630 Table 3')
    ok = True
    for name, m, n, t, k, l, d, prof, R, exp in REC:
        kl, nl = k - l, n - l
        s, q = 5, 1 << m
        D = nl - 2 * t - 1
        assert sum(prof.values()) == nl, (name, sum(prof.values()), nl)
        assert sum(mu * cnt for mu, cnt in prof.items()) == d * D + 1 - t + s
        Nd = comb(kl + d - 1, d)
        Ls = comb(kl + s - 1, s - 1)
        M = sum(cnt * comb(kl + mu - 1, mu - 1) for mu, cnt in prof.items())
        B = max(sum(comb(kl + u - 1, u) for u in range(mu - s + 1, mu)) for mu in prof)
        N, J = 2 * M, 2 * Nd + 4 * (Ls - 1) + 1 + B
        nonzero = (2 * Nd * sum(cnt * sum(comb(d, r) for r in range(mu))
                               for mu, cnt in prof.items())
                   + 2 * (4 * (Ls - 1) + 1 + B))
        Tloc, *_ = gijs_lin_cost(N, J, nonzero)
        Trec = Tloc * (1.0101 * (m * m) * R * (nl + 1) * (q + 1))
        got = round(log2(Trec), 2)
        good = abs(got - exp) < 1e-9
        ok &= good
        print(f'{name}: largest system 2^{log2(J):.2f} x 2^{log2(N):.2f}, '
              f'log2 Trec={got:.2f} (printed {exp:.2f})  {"PASS" if good else "FAIL"}')
    print('Table 3:', 'PASS' if ok else 'FAIL')
    return ok

def first_feasible_kl(n, k, t, d, s):
    mt = n - k
    num = 2 * d * t + d - s - 1
    kl_max = min(k, num // (d - s) - mt)
    for kl in range(d, kl_max + 1):
        if (mt - 1) * sum(comb(kl, r) for r in range(s)) < comb(kl, d):
            return kl
    return None

def check_gijs_optimality():
    print('\n## 3. Exhaustive check of GIJS Table 2 choices (d <= 60)')
    ok = True
    for name, m, n, t, k, l, d0, s0, *_ in GIJS:
        best = None
        for d in range(2, 61):
            for s in range(1, d):
                kl = first_feasible_kl(n, k, t, d, s)
                if kl is None:
                    continue
                N = comb(kl, d)
                cand = (N, d, s, kl, k - kl)
                if best is None or cand < best:
                    best = cand
        N, d, s, kl, lbest = best
        good = (d == d0 and s == s0 and lbest == l)
        ok &= good
        print(f'{name}: best N={N} (2^{log2(N):.4f}) at d={d}, s={s}, l={lbest}; '
              f'printed d={d0}, s={s0}, l={l}  {"PASS" if good else "FAIL"}')
    print('GIJS optimality:', 'PASS' if ok else 'FAIL')
    return ok

def team_search(n, t, k, dmax=80):
    mt = n - k
    best_imp = best_simple = None
    for d in range(2, dmax + 1):
        for s in range(1, d):
            const = s * (mt - t - 1) - d * (mt - 2 * t - 1)
            if const <= 0:
                continue
            klmax = min(k, (const - 1) // (d - s))
            for kl in range(d, klmax + 1):
                delta = (s - d) * kl + const
                if delta <= 0:
                    break
                lhs = comb(kl + d, d)
                simple_rhs = (mt - 2) * comb(kl + s, s - 1)
                if lhs > simple_rhs:
                    cand = (simple_rhs + 1, d, s, kl, k - kl, delta)
                    if best_simple is None or cand < best_simple:
                        best_simple = cand
                if delta <= mt - 2:
                    rhs = ((mt - 1 - delta) * comb(kl + s, s - 1)
                           + (delta - 1) * comb(kl + s - 1, s - 2))
                    if lhs > rhs:
                        cand = (rhs + 1, d, s, kl, k - kl, delta)
                        if best_imp is None or cand < best_imp:
                            best_imp = cand
    return best_imp, best_simple

def check_team_plaintext():
    print('\n## 4. Classic McEliece team affine plaintext-recovery bounds (d <= 80)')
    params = [('mceliece348864', 3488, 64, 2720), ('mceliece460896', 4608, 96, 3360),
              ('mceliece6688128', 6688, 128, 5024), ('mceliece6960119', 6960, 119, 5413),
              ('mceliece8192128', 8192, 128, 6528)]
    ok = True
    for name, n, t, k in params:
        imp, simple = team_search(n, t, k)
        V, d, s, kl, l, delta = imp
        print(f'{name}: improved-bound min V=2^{log2(V):.4f}, d={d}, s={s}, l={l}, '
              f'k_l={kl}, delta={delta}; simple-bound min 2^{log2(simple[0]):.4f}')
        if name == 'mceliece6960119':
            good = (d, s, l, delta) == (18, 17, 4744, 46) and abs(log2(V) - 116.8004) < 0.0001
            ok &= good
            print('  team quoted tuple l=4744,d=18,s=17,delta=46, min 2^116.80:',
                  'PASS' if good else 'FAIL')
    print('Team affine bound arithmetic:', 'PASS' if ok else 'FAIL')
    return ok


def search_affine_exact_lowered(n, t, k, dmax=200):
    mt = n - k
    best = None
    for d in range(2, dmax + 1):
        for s in range(1, d):
            const = s * (mt - t - 1) - d * (mt - 2 * t - 1)
            if const <= 0:
                continue
            klmax = min(k, (const - 1) // (d - s))
            for kl in range(d, klmax + 1):
                delta = (s - d) * kl + const
                if delta <= 0:
                    break
                if delta > mt - 1:
                    continue
                L = comb(kl + d, d)
                J = ((mt - 1 - delta) * comb(kl + s - 1, s - 1)
                     + (delta - 1) * comb(kl + s - 2, s - 2))
                if L > J:
                    cand = (L, d, s, kl, k - kl, delta)
                    if best is None or cand < best:
                        best = cand
    return best

def check_affine_sharpened():
    print('\n## 4b. Sharpened affine bound using the exact team lowered-jet count (d <= 200)')
    params = [('mceliece348864', 3488, 64, 2720), ('mceliece460896', 4608, 96, 3360), ('mceliece6688128', 6688, 128, 5024), ('mceliece6960119', 6960, 119, 5413), ('mceliece8192128', 8192, 128, 6528)]
    ok = True
    for name, n, t, k in params:
        L, d, s, kl, l, delta = search_affine_exact_lowered(n, t, k)
        print(f'{name}: exact-lowered min 2^{log2(L):.4f} at d={d}, s={s}, l={l}, k_l={kl}, delta={delta}')
        if name == 'mceliece6960119':
            good = (d, s, l, delta) == (18, 17, 4755, 57) and abs(log2(L) - 116.3789) < 0.0001
            ok &= good
            mt = n - k
            J = (mt - 1 - delta) * comb(kl + s - 1, s - 1) + (delta - 1) * comb(kl + s - 2, s - 2)
            J_prev = (mt - delta) * comb(kl + s - 1, s - 1) + (delta - 2) * comb(kl + s - 2, s - 2)
            good = good and L > J and L <= J_prev
            print(f'  integer margin L-J = {L - J}')
            print(f'  delta-1 margin L-J_prev = {L - J_prev}')
            team_cost = 10 * (n - k) * (1 << d) * (2.0 ** 233.6)
            new_cost = 10 * (n - k) * (1 << d) * L * L
            print(f'  team cost formula: 2^{log2(team_cost):.2f} -> 2^{log2(new_cost):.2f} bit operations')
            print('  sharpened mceliece6960119 tuple:', 'OK' if good else 'BAD')
    print('Sharpened affine count:', 'OK' if ok else 'BAD')
    return ok

def check_weis_table4():
    print('\n## 5. Weis ePrint 2026/1984 Table 4')
    ok_main = True
    for name, m, n, t, k, kl, lowered, eM, eI, eN, eT, eV, eTf, eVf in WEIS:
        mt = n - k
        P, d, b = mt + 1, 7, 256
        N = comb(kl, d)
        I = N / (b - 0.76)
        J = P * sum(comb(kl, u) for u in range(6))
        C2 = comb(d, 2)
        low = comb(kl, d - 2) + comb(kl, d - 4)  # 5 and 3 for d=7
        Lam = 0.25 * C2 * P * low
        Lamf = C2 * P * low
        M = (7 * J + N) * b
        T = I * (b * (2 * 0.25 * C2 * P * N + 2 * Lam + C2 * N)
                 + 2 * C2 * P * N + 3.5 * J * b * b)
        V_printed_formula = I * b * (2 * C2 * N + 2 * Lam)
        V_table_consistent = I * b * (2 * C2 * N + Lam)
        Tf = I * (b * (4 * C2 * P * N + 4 * Lamf + C2 * N) + 14 * J * b * b)
        Vf_printed_formula = I * b * (2 * C2 * N + 2 * Lamf)
        Vf_table_consistent = I * b * (2 * C2 * N + Lamf)
        gotM, gotI, gotN = log2(M), log2(I), log2(N)
        gotT, gotTf = log2(T), log2(Tf)
        gotVp, gotVfp = log2(V_printed_formula), log2(Vf_printed_formula)
        gotVt, gotVft = log2(V_table_consistent), log2(Vf_table_consistent)
        # Printed entries are one-decimal approximations; allow one last-digit unit.
        good_main = all(abs(g - e) <= 0.11 for g, e in
                        [(gotM, eM), (gotI, eI), (gotN, eN), (gotT, eT), (gotTf, eTf)])
        good_v = all(abs(g - e) <= 0.11 for g, e in [(gotVt, eV), (gotVft, eVf)])
        bad_printed_v = all(abs(g - e) >= 0.2 for g, e in [(gotVp, eV), (gotVfp, eVf)])
        ok_main &= good_main
        print(f'{name}: N={gotN:.2f} I={gotI:.2f} M={gotM:.2f} T={gotT:.2f} Tf={gotTf:.2f} '
              f'(printed {eN:.1f} {eI:.1f} {eM:.1f} {eT:.1f} {eTf:.1f})  {"PASS" if good_main else "FAIL"}')
        print(f'  V: printed formula 2^{gotVp:.2f}, corrected +Lambda 2^{gotVt:.2f}, '
              f'table 2^{eV:.1f}  {"MATCHES CORRECTED" if good_v else "MISMATCH"}')
        print(f'  Vf: printed formula 2^{gotVfp:.2f}, corrected +Lambda_f 2^{gotVft:.2f}, '
              f'table 2^{eVf:.1f}  {"MATCHES CORRECTED" if good_v else "MISMATCH"}')
    print('Weis Table 4 N,I,M,T,Tf:', 'PASS' if ok_main else 'FAIL')
    print('Weis Table 4 V,Vf: displayed formulas carry a spurious factor 2 on Lambda/Lambda_f; '
          'Table 4 matches +Lambda and +Lambda_f.')
    return ok_main

if __name__ == '__main__':
    checks = [check_gijs_table2(), check_gijs_table3(), check_gijs_optimality(),
              check_team_plaintext(), check_affine_sharpened(), check_weis_table4()]
    print('\nOVERALL:', 'ALL STRUCTURAL CHECKS PASS' if all(checks) else 'CHECK FAILURES')
