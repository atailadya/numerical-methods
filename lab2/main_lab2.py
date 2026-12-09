
import math
import matplotlib.pyplot as plt


def calc_f(f, x, xs, fs):
    if x in xs:
        i = xs.index(x)
        return fs[i]
    y = f(x)
    xs.append(x)
    fs.append(y)
    return y

# xs = []
# fs = []
# print(calc_f(abs, -2, xs, fs))
# print(calc_f(abs, -2, xs, fs))
# assert len(xs) == 1

def can_calc(xs, budget, c, d=None):
    if budget is None:
        return True
    n = len(xs)
    if c not in xs:
        n += 1
    if d is not None:
        if d != c:
            if d not in xs:
                n += 1
    if n > budget - 1:
        return False
    return True

def stop(a, b, eps):
    if eps is None:
        return False
    if b - a <= 2 * eps:
        return True
    return False

def result(f, a, b, xs, fs, hist, reason):
    x = (a + b) / 2
    fx = calc_f(f, x, xs, fs)
    n = len(xs)
    it = len(hist)
    return x, fx, a, b, it, n, reason, hist


def grid(f, a, b, eps=None, budget=None):
    if budget is None:
        n = math.floor((b - a) / eps) + 2
    else:
        n = budget - 1
    if n + 1 > 100000:
        reason = f'превышен лимит (узлов {n})'
        return None, None, a, b, 0, 0, reason, []
    fa = f(a)
    fb = f(b)
    xs = [a]
    fs = [fa]
    h = (b - a) / (n - 1)
    for i in range(1, n - 1):
        x = a + i * h
        if x <= xs[-1] or x >= b:
            xs.append(b)
            fs.append(fb)
            return result(f, a, b, xs, fs, [], 'округление')
        xs.append(x)
        fs.append(f(x))
    xs.append(b)
    fs.append(fb)
    min_i = 0
    for i in range(1, n):
        if fs[i] < fs[min_i]:
            min_i = i
    left = min_i - 1
    right = min_i + 1
    if left < 0:
        left = 0
    if right >= n:
        right = n - 1
    a_new = xs[left]
    b_new = xs[right]
    hist = [(a, b, xs.copy(), fs.copy(), a_new, b_new)]
    reason = 'округление'
    if stop(a_new, b_new, eps):
        reason = 'точность'
    elif budget is not None:
        reason = 'бюджет'
    return result(f, a_new, b_new, xs, fs, hist, reason)

def dichotomy(f, a, b, eps=None, budget=None, delta=None):
    if delta is None:
        if eps is None:
            delta = 1e-8
        else:
            delta = eps / 4
    xs = []
    fs = []
    calc_f(f, a, xs, fs)
    calc_f(f, b, xs, fs)
    hist = []
    reason = 'точность'
    while not stop(a, b, eps):
        mid = (a + b) / 2
        c = mid - delta
        d = mid + delta
        if c <= a or d >= b or c >= d:
            reason = 'округление / предел delta'
            break
        if not can_calc(xs, budget, c, d):
            reason = 'бюджет'
            break
        fc = calc_f(f, c, xs, fs)
        fd = calc_f(f, d, xs, fs)
        a_new = a
        b_new = b
        if fc <= fd:
            b_new = d
        else:
            a_new = c
        hist.append((a, b, c, d, fc, fd, a_new, b_new, 'дихотомия'))
        a = a_new
        b = b_new
    return result(f, a, b, xs, fs, hist, reason)

# x, fx, a, b, it, nf, reason, hist = dichotomy(abs, -2, 2, 0.0001)
# print(x, a, b, nf)
# assert abs(x) <= 0.0001

def golden(f, a, b, eps=None, budget=None):
    q = (math.sqrt(5) - 1) / 2
    xs = []
    fs = []
    calc_f(f, a, xs, fs)
    calc_f(f, b, xs, fs)
    hist = []
    c = b - q * (b - a)
    d = a + q * (b - a)
    reason = 'точность'
    while not stop(a, b, eps):
        if c <= a or d >= b or c >= d:
            reason = 'округление'
            break
        if not can_calc(xs, budget, c, d):
            reason = 'бюджет'
            break
        fc = calc_f(f, c, xs, fs)
        fd = calc_f(f, d, xs, fs)
        a_old = a
        b_old = b
        if fc <= fd:
            b = d
        else:
            a = c
        hist.append((a_old, b_old, c, d, fc, fd, a, b, 'золотое сечение'))
        if fc <= fd:
            d = c
            c = b - q * (b - a)
        else:
            c = d
            d = a + q * (b - a)
    return result(f, a, b, xs, fs, hist, reason)

def fibonacci(f, a, b, eps=None, budget=None):
    xs = []
    fs = []
    calc_f(f, a, xs, fs)
    calc_f(f, b, xs, fs)
    hist = []
    F = [0, 1, 1]
    if budget is None:
        while F[-1] <= (b - a) / (2 * eps) or len(F) < 5:
            F.append(F[-1] + F[-2])
    else:
        while len(F) - 1 < budget - 2:
            F.append(F[-1] + F[-2])
    m = len(F) - 1
    c = a + (b - a) * F[m - 2] / F[m]
    d = a + (b - a) * F[m - 1] / F[m]
    reason = 'точность'
    while not stop(a, b, eps):
        if m < 3:
            if budget is None:
                reason = 'план Фибоначчи исчерпан'
            else:
                reason = 'бюджет'
            break
        kind = 'Фибоначчи'
        if m == 3:
            kind = 'Фибоначчи, последний'
            if c in xs:
                d = math.nextafter(c, b)
            elif d in xs:
                c = math.nextafter(d, a)
            else:
                c = (a + b) / 2
                d = math.nextafter(c, b)
        if c <= a or d >= b or c >= d:
            reason = 'округление'
            break
        if not can_calc(xs, budget, c, d):
            reason = 'бюджет'
            break
        fc = calc_f(f, c, xs, fs)
        fd = calc_f(f, d, xs, fs)
        a_old = a
        b_old = b
        if fc <= fd:
            b = d
        else:
            a = c
        hist.append((a_old, b_old, c, d, fc, fd, a, b, kind))
        m -= 1
        if m < 3:
            continue
        if fc <= fd:
            d = c
            c = a + (b - a) * F[m - 2] / F[m]
        else:
            c = d
            d = a + (b - a) * F[m - 1] / F[m]
    return result(f, a, b, xs, fs, hist, reason)

# x, fx, a, b, it, nf, reason, hist = fibonacci(abs, -2, 2, budget=10)
# print(a, b, nf, reason)
# assert nf <= 10


def f0(x):
    return 1

def f1(x):
    return x

def f2(x):
    return -x

def f3(x):
    c = 0.37
    return (x - c) ** 2

def f4(x):
    c = 0.37
    return abs(x - c)

def f5(x):
    c = 0.37
    return (x - c) ** 4

def f6(x):
    c = 0.37
    r = 0.4
    return max(abs(x - c) - r, 0) ** 2

def edge(x):
    return (x - 2) ** 2

def g(x):
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)

# assert f3(0.37) == 0
# assert f6(0) == 0
# assert g(1.2) == 0


def get_funcs():
    c = 0.37
    r = 0.4
    funcs = [
        ('f1', f1, -2, -2, -2),
        ('f2', f2, -2, 2, 2),
        ('f3', f3, 0, c, c),
        ('f4', f4, 0, c, c),
        ('f5', f5, 0, c, c),
        ('f6', f6, 0, c - r, c + r)
    ]
    return funcs

def get_methods():
    return [('grid', grid), ('dichotomy', dichotomy), ('golden', golden), ('fibonacci', fibonacci)]


def errors(res, lo, hi, fmin, f=None):
    x, fx, a, b, it, nf, reason, hist = res
    if x is None:
        return None, None
    ex = 0
    if x < lo:
        ex = lo - x
    elif x > hi:
        ex = x - hi
    if f is not None:
        fx = f(x)
    ef = fx - fmin
    return ex, ef

def fmt(x):
    if x is None:
        return '-'
    return f'{x:.8g}'

def header():
    print('f | метод | eps / N | Nf | L | x | Ex | Ef | итерации | причина')

def row(name, method, target, res, lo, hi, fmin, f=None):
    x, fx, a, b, it, nf, reason, hist = res
    ex, ef = errors(res, lo, hi, fmin, f)
    L = b - a
    if x is None:
        L = None
    print(name, method, target, nf, fmt(L), fmt(x), fmt(ex), fmt(ef), it, reason, sep=' | ')
    return ex, ef

def save(name):
    plt.tight_layout()
    plt.savefig(name + '.png', dpi=300, bbox_inches='tight')
    plt.close()


def experiment_lengths():
    methods = get_methods()
    eps = 1e-4
    print('метод | k | Lk | Lk+1/Lk')
    for name, method in methods[1:]:
        x, fx, a, b, it, nf, reason, hist = method(f3, -2, 2, eps)
        ls = [4]
        ratios = []
        for h in hist:
            a_old, b_old, c, d, fc, fd, a_new, b_new, kind = h
            ls.append(b_new - a_new)
        for k in range(len(ls) - 1):
            ratio = ls[k + 1] / ls[k]
            ratios.append(ratio)
            print(name, k, fmt(ls[k]), fmt(ratio), sep=' | ')
        print(name, 'итог', fmt(ls[-1]), reason)
        plt.figure(1)
        plt.plot(range(len(ls)), ls, marker='o', label=name)
        plt.figure(2)
        plt.plot(range(len(ratios)), ratios, marker='o', label=name)
    plt.figure(1)
    plt.yscale('log')
    plt.xlabel('k')
    plt.ylabel('Lk')
    plt.legend()
    plt.grid(True)
    save('lengths')
    plt.figure(2)
    plt.xlabel('k')
    plt.ylabel('L(k+1) / Lk')
    plt.legend()
    plt.grid(True)
    save('ratios')


def experiment_accuracy():
    eps_values = [1e-2, 1e-4, 1e-6]
    funcs = get_funcs()
    methods = get_methods()
    header()
    for name, f, fmin, lo, hi in funcs:
        plt.figure()
        for m, method in methods:
            ns = []
            for eps in eps_values:
                res = method(f, -2, 2, eps)
                row(name, m, eps, res, lo, hi, fmin)
                x, fx, a, b, it, nf, reason, hist = res
                if x is None:
                    ns.append(float('nan'))
                else:
                    ns.append(nf)
            plt.plot(eps_values, ns, marker='o', label=m)
        plt.xscale('log')
        plt.yscale('log')
        plt.gca().invert_xaxis()
        plt.xlabel('Точность eps')
        plt.ylabel('Nf')
        plt.title(name)
        plt.legend()
        plt.grid(True)
        save('accuracy_' + name)

def experiment_special():
    eps = 1e-4
    funcs = [('f0', f0, 1, -2, 2), ('edge', edge, 0, 2, 2)]
    methods = get_methods()
    header()
    for name, f, fmin, lo, hi in funcs:
        for m, method in methods:
            res = method(f, -2, 2, eps)
            row(name, m, eps, res, lo, hi, fmin)

def experiment_budget():
    budgets = [10, 20, 40]
    funcs = get_funcs()
    methods = get_methods()
    header()
    for name, f, fmin, lo, hi in [funcs[2], funcs[5]]:
        plt.figure(1)
        plt.figure(2)
        plt.figure(3)
        for m, method in methods:
            ns = []
            ls = []
            exs = []
            efs = []
            for N in budgets:
                res = method(f, -2, 2, budget=N)
                ex, ef = row(name, m, N, res, lo, hi, fmin)
                x, fx, a, b, it, nf, reason, hist = res
                ns.append(nf)
                ls.append(b - a)
                exs.append(ex)
                efs.append(ef)
            plt.figure(1)
            plt.plot(ns, ls, marker='o', label=m)
            plt.figure(2)
            plt.plot(ns, exs, marker='o', label=m)
            plt.figure(3)
            plt.plot(ns, efs, marker='o', label=m)
        labels = ['L', 'Ex', 'Ef']
        for i in range(3):
            plt.figure(i + 1)
            plt.xlabel('Nf')
            plt.ylabel(labels[i])
            plt.yscale('symlog', linthresh=1e-12)
            plt.title(name)
            plt.legend()
            plt.grid(True)
            save('budget_' + name + '_' + labels[i])


def experiment_g():
    eps = 1e-4
    methods = get_methods()
    header()
    for a0, b0 in [(-2, 2), (0.5, 2)]:
        xs = []
        ys = []
        for i in range(1001):
            x = a0 + (b0 - a0) * i / 1000
            xs.append(x)
            ys.append(g(x))
        plt.figure()
        plt.plot(xs, ys)
        plt.xlabel('x')
        plt.ylabel('g(x)')
        plt.title(f'g на [{a0}, {b0}]')
        plt.grid(True)
        save('g_' + str(a0))
        for m, method in methods:
            res = method(g, a0, b0, eps)
            row(f'g [{a0},{b0}]', m, eps, res, 1.2, 1.2, 0)
            if m == 'grid':
                continue
            x, fx, a, b, it, nf, reason, hist = res
            first = None
            print('k | a | b | c | d | f(c) | f(d) | новые a,b')
            for i in range(len(hist)):
                a_old, b_old, c, d, fc, fd, a_new, b_new, kind = hist[i]
                print(i + 1, fmt(a_old), fmt(b_old), fmt(c), fmt(d), fmt(fc), fmt(fd), fmt(a_new), fmt(b_new), sep=' | ')
                if first is None:
                    if 1.2 < a_new or 1.2 > b_new:
                        first = i + 1
                        print('на этом шаге исключен глобальный минимум')
            print('Первое исключение глобального минимума:', first)


def experiment_scale():
    eps = 1e-6
    c0 = 0.37
    A_values = [1e-12, 1, 1e12]
    B_values = [0, 1e16]
    print('f | A | B | x | a | b | Nf | Ex | Ef исходной | Ef масштабированной | причина')
    for name, f in [('f3', f3), ('f5', f5)]:
        x0, fx0, a0, b0, it0, nf0, reason0, hist0 = golden(f, -2, 2, eps)
        for A in A_values:
            for B in B_values:
                def f_new(x):
                    return A * f(x) + B
                res = golden(f_new, -2, 2, eps)
                x, fx, a, b, it, nf, reason, hist = res
                ex, ef = errors(res, c0, c0, 0, f)
                print(name, A, B, fmt(x), fmt(a), fmt(b), nf, fmt(ex), fmt(ef), fmt(fx - B), reason, sep=' | ')
                found = False
                for i in range(min(len(hist0), len(hist))):
                    a_old, b_old, c, d, fc, fd, an, bn, kind = hist0[i]
                    a_new, b_new, c_new, d_new, fc_new, fd_new, an_new, bn_new, kind = hist[i]
                    left = fc <= fd
                    left_new = fc_new <= fd_new
                    if left != left_new:
                        print('первое различие решения:', i + 1)
                        print('c, d:', c_new, d_new)
                        print('Исходные значения:', fc, fd)
                        print('масштабированные значения:', fc_new, fd_new)
                        found = True
                        break
                if not found:
                    print('Различий в решениях нет')


def parabola(x, w, v, fx, fw, fv):
    if x == w or x == v or w == v:
        return None
    s1 = (fw - fx) / (w - x)
    s2 = (fv - fx) / (v - x)
    A = (s2 - s1) / (v - w)
    if A <= 0:
        return None
    if not math.isfinite(A):
        return None
    B = s1 - A * (w - x)
    z = x - B / (2 * A)
    if not math.isfinite(z):
        return None
    return z

# print(parabola(0, 1, 2, 1, 0, 1))
# assert parabola(0, 1, 2, 1, 0, 1) == 1


def brent(f, a, b, eps=None, budget=None):
    q = (math.sqrt(5) - 1) / 2
    xs = []
    fs = []
    hist = []
    calc_f(f, a, xs, fs)
    calc_f(f, b, xs, fs)
    x = a + (1 - q) * (b - a)
    w = x
    v = x
    fx = calc_f(f, x, xs, fs)
    fw = fx
    fv = fx
    prev = b - a
    reason = 'точность'
    while not stop(a, b, eps):
        mid = (a + b) / 2
        tol = 1e-10 / 16
        if eps is not None:
            tol = eps / 16
        tol = max(tol, 4 * math.ulp(x))
        u = None
        kind = 'золотое сечение'
        z = parabola(x, w, v, fx, fw, fv)
        if z is not None:
            if a + tol < z < b - tol:
                dist = abs(z - x)
                if tol <= dist < prev / 2:
                    u = z
                    kind = 'парабола'
        if u is None:
            if x < mid:
                u = x + (1 - q) * (b - x)
            else:
                u = x + (1 - q) * (a - x)
        if abs(u - x) < tol:
            if u > x:
                u = x + tol
            elif u < x:
                u = x - tol
            elif x < mid:
                u = x + tol
            else:
                u = x - tol
        if u <= a or u >= b or u == x:
            reason = 'округление'
            break
        if not can_calc(xs, budget, u):
            reason = 'бюджет'
            break
        fu = calc_f(f, u, xs, fs)
        if x < u:
            c = x
            d = u
            fc = fx
            fd = fu
        else:
            c = u
            d = x
            fc = fu
            fd = fx
        a_old = a
        b_old = b
        if fc <= fd:
            b = d
        else:
            a = c
        hist.append((a_old, b_old, c, d, fc, fd, a, b, kind))
        prev = abs(u - x)
        better = False
        if fu < fx:
            better = True
        elif fu == fx and u < x:
            better = True
        if better:
            v = w
            fv = fw
            w = x
            fw = fx
            x = u
            fx = fu
        elif fu <= fw or w == x:
            v = w
            fv = fw
            w = u
            fw = fu
        elif fu <= fv or v == x or v == w:
            v = u
            fv = fu
    return result(f, a, b, xs, fs, hist, reason)

# x, fx, a, b, it, nf, reason, hist = brent(f3, -2, 2, 1e-6)
# print(x, fx, nf, reason)
# assert abs(x - 0.37) <= 1e-6


def experiment_brent():
    c = 0.37
    funcs = [('f3', f3), ('f4', f4), ('f5', f5)]
    methods = [('golden', golden), ('brent', brent)]
    eps_values = [1e-4, 1e-6]
    header()
    for name, f in funcs:
        for eps in eps_values:
            for m, method in methods:
                res = method(f, -2, 2, eps)
                row(name, m, eps, res, c, c, 0)
                if m == 'brent':
                    x, fx, a, b, it, nf, reason, hist = res
                    print('шаги:')
                    for i in range(len(hist)):
                        a_old, b_old, c1, d1, fc, fd, a_new, b_new, kind = hist[i]
                        print(i + 1, kind, fmt(b_new - a_new))

'''Задание 3. Изменение длины интервала'''
# experiment_lengths()

'''Задание 4. Сравнение функций, точности и бюджета'''
# experiment_accuracy()
# experiment_special()
# experiment_budget()

'''Задание 5. Поиск без унимодальности'''
# experiment_g()

'''Задание 6. Масштабирование значений функции'''
# experiment_scale()

'''Задание 7. Метод Брента'''
# experiment_brent()
