# Проверка команды sgn() на отрицательном, нулевом и положительном числах.
# Исходные значения — в ячейках 300..305, результаты sgn() — в 310..315.

acc = -7;          mem[300] = acc
acc = 0;           mem[301] = acc
acc = 15;          mem[302] = acc
acc = -2147483648; mem[303] = acc   # наименьшее 32-битное число
acc = 2147483647;  mem[304] = acc   # наибольшее 32-битное число
acc = 1;           mem[305] = acc

# Адрес операнда = acc + смещение: база 300 в аккумуляторе.
acc = 300; acc = sgn(mem[acc + 0]); mem[310] = acc
acc = 300; acc = sgn(mem[acc + 1]); mem[311] = acc
acc = 300; acc = sgn(mem[acc + 2]); mem[312] = acc
acc = 300; acc = sgn(mem[acc + 3]); mem[313] = acc
acc = 300; acc = sgn(mem[acc + 4]); mem[314] = acc
acc = 300; acc = sgn(mem[acc + 5]); mem[315] = acc
