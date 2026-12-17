# Тестовая задача: поэлементный sgn() над вектором длины 9,
# результат записывается в исходный вектор.
# Данные: Суточные температуры воздуха, °C: знак показывает мороз (-1),
# ноль (0) или тепло (1).
# Вектор: mem[1000..1008].

# Заполнение вектора.
acc = -12; mem[1000] = acc
acc = -3;  mem[1001] = acc
acc = 0;   mem[1002] = acc
acc = 4;   mem[1003] = acc
acc = 18;  mem[1004] = acc
acc = -1;  mem[1005] = acc
acc = 25;  mem[1006] = acc
acc = 0;   mem[1007] = acc
acc = -30; mem[1008] = acc

# v[i] = sgn(v[i]): база 1000 в аккумуляторе, смещение i.
acc = 1000; acc = sgn(mem[acc + 0]); mem[1000] = acc
acc = 1000; acc = sgn(mem[acc + 1]); mem[1001] = acc
acc = 1000; acc = sgn(mem[acc + 2]); mem[1002] = acc
acc = 1000; acc = sgn(mem[acc + 3]); mem[1003] = acc
acc = 1000; acc = sgn(mem[acc + 4]); mem[1004] = acc
acc = 1000; acc = sgn(mem[acc + 5]); mem[1005] = acc
acc = 1000; acc = sgn(mem[acc + 6]); mem[1006] = acc
acc = 1000; acc = sgn(mem[acc + 7]); mem[1007] = acc
acc = 1000; acc = sgn(mem[acc + 8]); mem[1008] = acc
