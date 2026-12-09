# a ** y % b == c
import time
import math
import matplotlib.pyplot as plt

def count_naive(a: int, b: int, c: int) -> int:
    count = 0
    for y in range(0, b):
        res = 1
        for i in range(y):
            res = (res * a) % b
        if res == c:
            count += 1
    return count

def count_fastpow(a: int, b: int, c: int) -> int:
    count = 0
    for y in range(0, b):
        if pow(a, y, b) == c:
            count += 1
    return count

def count_iter(a: int, b: int, c: int) -> int:
    count = 0
    res = 1
    for y in range(0, b):
        if res == c:
            count +=1
        res = (res * a) % b
    return count

def measure_time(func, a, b, c):
    start = time.perf_counter()
    func(a, b, c)
    end = time.perf_counter()
    elapsed = end - start
    return elapsed

b_values = [100, 300, 1000, 3000, 10000]
a = 2
c = 1
naive_times = []
fastpow_times = []
iter_times = []

for b in b_values:
    naive_times.append(measure_time(count_naive, a, b, c))
    fastpow_times.append(measure_time(count_fastpow, a, b, c))
    iter_times.append(measure_time(count_iter, a, b, c))



def schedule():
    plt.plot(b_values, naive_times, marker = 'o', label = "naive")
    plt.plot(b_values, fastpow_times, marker = 'o', label = "fastpow")
    plt.plot(b_values, iter_times, marker = 'o', label = "iter")


    plt.xlabel("b")
    plt.ylabel("Время выполнения, t")
    plt.title("График зависимости времени выполнения от b")
    plt.legend()
    plt.grid(True)
    plt.xscale("log")
    plt.yscale("log")
    plt.savefig("comparison.png", dpi=300, bbox_inches="tight")
    plt.show()


def calculate_slope(b_values, times):
    return (math.log(times[-1]) - math.log(times[0]))/(math.log(b_values[-1]) - math.log(b_values[0]))





def sensitivity(p, p_new):
    a, b, c = p
    a_new, b_new, c_new = p_new
    n = count_iter(a, b, c)
    n_new = count_iter(a_new, b_new, c_new)
    n_rel_change = abs(n_new - n) / max(n, 1)
    a_rel_change = abs(a_new - a) / max(abs(a), 1)
    b_rel_change = abs(b_new - b) / max(abs(b), 1)
    c_rel_change = abs(c_new - c) / max(abs(c), 1)
    p_rel_change = max(a_rel_change, b_rel_change, c_rel_change)
    if p_rel_change == 0:
        return None
    else:
        return n_rel_change / p_rel_change

# assert sensitivity((2, 7, 4), (2, 7, 5)) == 4
# assert sensitivity((2, 7, 3), (2, 7, 4)) == 6

def get_perturbations(p):
    a, b, c = p
    points = []
    points.append(((a + 1) % b, b, c))
    points.append(((a - 1) % b, b, c))
    points.append((a % (b + 1), b + 1, c % (b + 1)))
    if b > 2:
        points.append((a % (b - 1), b - 1, c % (b - 1)))
    points.append((a, b, (c + 1) % b))
    points.append((a, b, (c - 1) % b))
    return points

# print(get_perturbations((2, 7, 4)))


def condition_number(p):
    max_s = 0
    points = get_perturbations(p)
    for p_new in points:
        s = (sensitivity(p, p_new))
        if (s is not None and s > max_s):
            max_s = s
    return max_s


def experiment_c():
    b_values = [7, 11, 13, 17]
    a_values = [2, 3, 5]
    print("a\tb\tc\tN\tN_new")
    for b in b_values:
        for a in a_values:
            for c in range(b):
                n = count_iter(a, b, c)
                n_new = count_iter(a, b, (c + 1) % b)
                if n != n_new:
                    print(f"{a}\t{b}\t{c}\t{n}\t{n_new}\tСкачок")
                else:
                    print(f"{a}\t{b}\t{c}\t{n}\t{n_new}")

def experiment_a():
    b_values = [7, 11, 13, 17]
    a_values = [2, 3, 5]
    print("a\tb\tc\tN\tN(a+1)\tN(a-1)")
    for b in b_values:
        for a in a_values:
            for c in range(b):
                n = count_iter(a, b, c)
                n_plus = count_iter((a + 1) % b, b, c)
                n_minus = count_iter((a - 1) % b, b, c)
                print(f"{a}\t{b}\t{c}\t{n}\t{n_plus}\t{n_minus}")


def experiment_b():
    b_values = [7, 11, 13, 17]
    a_values = [2, 3, 5]
    print("a\tb\tc\tN\tN(b+1)\tN(b-1)")
    for b in b_values:
        for a in a_values:
            for c in range(b):
                n = count_iter(a, b, c)
                b_plus = b + 1
                b_minus = b - 1
                n_plus = count_iter(a % b_plus, b_plus, c % b_plus)
                n_minus = count_iter(a % b_minus, b_minus, c % b_minus)
                print(f"{a}\t{b}\t{c}\t{n}\t{n_plus}\t{n_minus}")


def experiment_condition():
    points = [
        (2, 7, 4),
        (2, 7, 3),
        (3, 11, 1),
        (3, 11, 2),
        (5, 13, 4),
        (2, 13, 1),
        (5, 17, 3),
        (3, 17, 0),
        (0, 7, 0),
        (1, 11, 1)
    ]
    max_k = -1
    max_point = None
    print("a\tb\tc\tN\tK")
    for p in points:
        a, b, c = p
        n = count_iter(a, b, c)
        k = condition_number(p)
        print(f"{a}\t{b}\t{c}\t{n}\t{k:.4f}")
        if k > max_k:
            max_k = k
            max_point = p
    print("Максимальное число обусловленности:", max_k)
    print("Точка:", max_point)

def experiment_zero():
    found = 0
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            for c in range(b):
                p = (a, b, c)
                n = count_iter(a, b, c)
                if n != 0:
                    continue
                for p_new in get_perturbations(p):
                    a_new, b_new, c_new = p_new
                    n_new = count_iter(a_new, b_new, c_new)
                    if n_new > 0:
                        s = sensitivity(p, p_new)
                        print("p:", p)
                        print("p_new:", p_new)
                        print("N:", n)
                        print("N_new:", n_new)
                        print("Строгая чувствительность: +inf")
                        print("Регуляризованная чувствительность:", s)
                        print()
                        found += 1
                        break
                if found == 3:
                    return


def mini_research():
    zero_count = 0
    multiple_count = 0
    max_k = -1
    max_point = None
    stable_point = None
    n_values = []
    b_values = []
    unstable_fractions = []
    for b in range(2, 51):
        unstable_count = 0
        total_count = 0
        for a in range(b):
            for c in range(b):
                p = (a, b, c)
                n = count_iter(a, b, c)
                k = condition_number(p)
                n_values.append(n)
                total_count += 1
                if n == 0:
                    zero_count += 1
                if n >= 2:
                    multiple_count += 1
                if k > max_k:
                    max_k = k
                    max_point = p
                if k == 0 and b > 2 and stable_point is None:
                    stable_point = p
                if k > 0:
                    unstable_count += 1
        b_values.append(b)
        unstable_fractions.append(unstable_count / total_count)

    print("Количество точек  N = 0:", zero_count)
    print("Количество точек  N >= 2:", multiple_count)
    print("Максимальное число обусловленности:", max_k)
    print("Точка с максимальной обусловленностью:", max_point)
    print("Пример устойчивой точки:", stable_point)

    return n_values, b_values, unstable_fractions





def get_y_values(b, k=500):
    values = set()
    for i in range(0, k):
        y = i * (b - 1) // (k - 1)
        values.add(y)
    return values

# print(sorted(get_y_values(21, 5)))
# print(len(get_y_values(1000)))


def count_sp_naive(a: int, b: int, c: int) -> int:
    count = 0
    values = get_y_values(b)
    for y in values:
        res = 1
        for i in range(y):
            res = (res * a) % b
        if res == c:
            count += 1
    return count

def count_sp_fastpow(a: int, b: int, c: int) -> int:
    count = 0
    values = get_y_values(b)
    for y in values:
        if pow(a, y, b) == c:
            count += 1
    return count

def count_sp_iter(a: int, b: int, c: int) -> int:
    count = 0
    res = 1
    values = get_y_values(b)
    for y in range(b):
        if y in values and res == c:
            count += 1
        res = (res * a) % b
    return count

def test_sparse():
    for b in [1000, 10000, 100000]:
        for a, c in [(2, 1), (3, 5), (5, 0)]:
            n1 = count_sp_naive(a, b, c)
            n2 = count_sp_fastpow(a, b, c)
            n3 = count_sp_iter(a, b, c)
            assert n1 == n2 == n3
            print(a, b, c, n1, n2, n3)
    print("тесты пройдены")

# test_sparse()

def experiment_sparse_time():
    b_values = [10**3, 10**5, 10**7, 10**9, 10**12, 10**15]
    a = 2
    c = 1
    functions = [
        ("Naive", count_sp_naive),
        ("Fastpow", count_sp_fastpow),
        ("Iter", count_sp_iter)
    ]
    for name, func in functions:
        print("\nАлгоритм:", name)
        last_b = None
        last_time = None
        for b in b_values:
            if last_time is not None:
                if name == "Fastpow":
                    estimated_time = last_time * math.log(b) / math.log(last_b)
                else:
                    estimated_time = last_time * b / last_b

                if estimated_time > 60:
                    print(f"b = {b}: не выполнять, оценка {estimated_time:.6f} с")
                    continue
            elapsed = measure_time(func, a, b, c)
            print(f"b = {b}: {elapsed:.8f} с")
            last_b = b
            last_time = elapsed

# experiment_sparse_time()

def sensitivity_sparse(p, p_new):
    a, b, c = p
    a_new, b_new, c_new = p_new
    n = count_sp_fastpow(a, b, c)
    n_new = count_sp_fastpow(a_new, b_new, c_new)
    n_rel_change = abs(n_new - n) / max(n, 1)
    a_rel_change = abs(a_new - a) / max(abs(a), 1)
    b_rel_change = abs(b_new - b) / max(abs(b), 1)
    c_rel_change = abs(c_new - c) / max(abs(c), 1)
    p_rel_change = max(a_rel_change, b_rel_change, c_rel_change)
    if p_rel_change == 0:
        return None
    return n_rel_change / p_rel_change

def condition_number_sparse(p):
    max_s = 0
    for p_new in get_perturbations(p):
        s = sensitivity_sparse(p, p_new)
        if s is not None and s > max_s:
            max_s = s
    return max_s

def experiment_sparse_condition():
    b_values = [10**6, 10**9, 10**12]
    print("a\tb\tc\tN\tK")
    for b in b_values:
        for a, c in [(2, 1), (3, 5), (5, 0), (1, 1)]:
            p = (a, b, c)
            n = count_sp_fastpow(a, b, c)
            k = condition_number_sparse(p)
            print(f"{a}\t{b}\t{c}\t{n}\t{k:.4f}")


def check_full():
    print("a\tb\tc\tNaive\tFastpow\tIter\tОжидаемый результат")
    for a, b, c, expected in [(2, 7, 4, 2), (2, 7, 3, 0), (3, 11, 1, 3),
                               (0, 7, 0, 6), (0, 7, 1, 1)]:
        n1 = count_naive(a, b, c)
        n2 = count_fastpow(a, b, c)
        n3 = count_iter(a, b, c)
        assert n1 == n2 == n3 == expected
        print(f"{a}\t{b}\t{c}\t{n1}\t{n2}\t{n3}\t{expected}")
    print("Все тесты пройдены")


def print_full_times():
    print("b\tNaive, с\tFastpow, с\tIter, с")
    for i in range(len(b_values)):
        print(f"{b_values[i]}\t{naive_times[i]:.8f}\t{fastpow_times[i]:.8f}\t{iter_times[i]:.8f}")


def experiment_c_jumps():
    found = 0
    print("a\tb\tc\tN\tN_new")
    for b in [7, 11, 13, 17]:
        for a in [2, 3, 5]:
            for c in range(b):
                n = count_iter(a, b, c)
                n_new = count_iter(a, b, (c + 1) % b)
                if n != n_new:
                    print(f"{a}\t{b}\t{c}\t{n}\t{n_new}")
                    found += 1
                    if found == 3:
                        return


def compare_condition():
    for p in [(2, 7, 4), (2, 7, 3)]:
        print("p:", p, "N:", count_iter(*p), "K:", condition_number(p))


def research_graphs():
    n_values, research_b, unstable_fractions = mini_research()

    plt.figure()
    plt.hist(
        n_values,
        bins=range(0, max(n_values) + 2),
        align="left",
        edgecolor="black"
    )
    plt.xlabel("Количество решений N")
    plt.ylabel("Количество точек")
    plt.title("Гистограмма распределения N")
    plt.grid(True)
    plt.savefig("histogram.png", dpi=300, bbox_inches="tight")

    plt.figure()
    plt.plot(research_b, unstable_fractions, marker="o")
    plt.xlabel("b")
    plt.ylabel("Доля неустойчивых точек")
    plt.title("Зависимость доли неустойчивых точек от b")
    plt.grid(True)
    plt.savefig("unstable_fractions.png", dpi=300, bbox_inches="tight")
    plt.show()


def check_sparse_last():
    b = 10**12
    c = 1
    print("a\tb\tc\tN_sp")
    for a in [0, 1, 2]:
        print(f"{a}\t{b}\t{c}\t{count_sp_fastpow(a, b, c)}")
    print("0 входит в Y(b):", 0 in get_y_values(b))
    print("Количество элементов Y(b):", len(get_y_values(b)))
    print("При a = 1 все 500 степеней дают остаток 1.")
    print("Следовательно, N_sp >= 1, но не всегда равно 1.")


'''Првоерка первых функций реализации'''
# assert count_naive(2, 7, 4) == 2
# assert count_naive(2, 7, 3) == 0
# assert count_naive(3, 11, 1) == 3
# assert count_naive(0, 7, 0) == 6
# assert count_naive(0, 7, 1) == 1
#
# assert count_fastpow(2, 7, 4) == 2
# assert count_fastpow(2, 7, 3) == 0
# assert count_fastpow(3, 11, 1) == 3
# assert count_fastpow(0, 7, 0) == 6
# assert count_fastpow(0, 7, 1) == 1
#
# assert count_iter(2, 7, 4) == 2
# assert count_iter(2, 7, 3) == 0
# assert count_iter(3, 11, 1) == 3
# assert count_iter(0, 7, 0) == 6
# assert count_iter(0, 7, 1) == 1
# check_full()


'''Время выполнения каждой отдельной функции для анализа сложности'''
# print(naive_times)
# print(fastpow_times)
# print(iter_times)
# print_full_times()
# schedule()


'''Ответы на вопросы по замерам времени выполнения'''
# print("Наклон Naive:", calculate_slope(b_values, naive_times))
# print("Наклон Fastpow:", calculate_slope(b_values, fastpow_times))
# print("Наклон Iter:", calculate_slope(b_values, iter_times))
#
# print("Во сколько раз Naive медленнее Iter:", naive_times[-1]/iter_times[-1])
# print("Сколько будет выполняться Naive при b = 100000:", naive_times[-1] * 100)

'''Задание 7.2 таблицы для возмущений '''
# experiment_a()
# print('-'*30)
# experiment_b()
# print('-'*30)
# experiment_c()
# print('-'*30)
# experiment_c_jumps()

'''Задание 7.2.3 число обусловленности для 10 точек'''
# experiment_condition()

'''Задание 7.2.4 точки с N = 0'''
# experiment_zero()

# '''Задание 7.2.5 результаты мини-исследования'''
# mini_research()

'''Задание 7.2.3 сравнение числа обусловленности'''
# compare_condition()

'''Задание 7.2.5 мини-исследование и графики'''
# research_graphs()

'''Задание 8.3.1 проверка разреженной модели'''
# print("a b c Naive Fastpow Iter")
# test_sparse()

'''Задание 8.3.2 замеры времени разреженной модели'''
# experiment_sparse_time()

'''Задание 8.3.3 число обусловленности разреженной модели'''
# experiment_sparse_condition()

'''Задание 8.3.4 последнее утверждение'''
# check_sparse_last()
