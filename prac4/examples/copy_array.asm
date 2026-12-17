# Копирование массива из 8 элементов с адреса 100 на адрес 200.

# Заполнение исходного массива mem[100..107].
acc = 5; mem[100] = acc
acc = -3; mem[101] = acc
acc = 12; mem[102] = acc
acc = 0; mem[103] = acc
acc = 7; mem[104] = acc
acc = 42; mem[105] = acc
acc = -100; mem[106] = acc
acc = 1; mem[107] = acc

# Копирование: acc = 0 даёт базовый адрес, смещение — адрес элемента.
acc = 0; acc = mem[acc + 100]; mem[200] = acc
acc = 0; acc = mem[acc + 101]; mem[201] = acc
acc = 0; acc = mem[acc + 102]; mem[202] = acc
acc = 0; acc = mem[acc + 103]; mem[203] = acc
acc = 0; acc = mem[acc + 104]; mem[204] = acc
acc = 0; acc = mem[acc + 105]; mem[205] = acc
acc = 0; acc = mem[acc + 106]; mem[206] = acc
acc = 0; acc = mem[acc + 107]; mem[207] = acc
