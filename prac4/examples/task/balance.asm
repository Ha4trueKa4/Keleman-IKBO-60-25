# Тестовая задача: поэлементный sgn() над вектором длины 9,
# результат записывается в исходный вектор.
# Данные: Изменения баланса счёта за 9 дней, руб.: знак показывает списание
# (-1), отсутствие движения (0) или поступление (1).
# Вектор: mem[2000..2008].

# Заполнение вектора.
acc = 1500;  mem[2000] = acc
acc = -250;  mem[2001] = acc
acc = 0;     mem[2002] = acc
acc = 320;   mem[2003] = acc
acc = -4000; mem[2004] = acc
acc = 75;    mem[2005] = acc
acc = 0;     mem[2006] = acc
acc = -1;    mem[2007] = acc
acc = 99999; mem[2008] = acc

# v[i] = sgn(v[i]): база 2000 в аккумуляторе, смещение i.
acc = 2000; acc = sgn(mem[acc + 0]); mem[2000] = acc
acc = 2000; acc = sgn(mem[acc + 1]); mem[2001] = acc
acc = 2000; acc = sgn(mem[acc + 2]); mem[2002] = acc
acc = 2000; acc = sgn(mem[acc + 3]); mem[2003] = acc
acc = 2000; acc = sgn(mem[acc + 4]); mem[2004] = acc
acc = 2000; acc = sgn(mem[acc + 5]); mem[2005] = acc
acc = 2000; acc = sgn(mem[acc + 6]); mem[2006] = acc
acc = 2000; acc = sgn(mem[acc + 7]); mem[2007] = acc
acc = 2000; acc = sgn(mem[acc + 8]); mem[2008] = acc
