# Домашняя работа — транслятор учебного конфигурационного языка

**Дисциплина:** Конфигурационное управление · **Вариант 15**

## 1. Общее описание

Инструмент командной строки, который переводит текст на учебном
конфигурационном языке в **YAML**. Входной текст читается из
**стандартного ввода**, результат пишется в **стандартный вывод**.
Для удобства путь к входному файлу можно передать аргументом.
Синтаксические и смысловые ошибки выводятся в `stderr` с номером
строки и столбца, код возврата при ошибке — `1`.

Синтаксический разбор выполняет генератор парсеров
[**Lark**](https://github.com/lark-parser/lark): грамматика языка
описана в [`src/grammar.lark`](src/grammar.lark), по ней строится
LALR(1)-парсер. YAML выводится библиотекой **PyYAML**.

### Синтаксис языка (вариант 15)

| Конструкция | Запись |
|-------------|--------|
| Многострочный комментарий | `<# ... #>` |
| Число | `[+-]?\d+\.\d+`, например `3.14`, `-0.5`, `+2.0` |
| Строка | `@"Это строка"` |
| Словарь | `([ имя : значение, имя : значение, ... ])` |
| Имя | `[_a-zA-Z][_a-zA-Z0-9]*` |
| Значение | число, строка, словарь или вычисление константы |
| Объявление константы | `var имя := значение` |
| Вычисление константы | `$(имя)` |

Программа — это ноль или больше объявлений констант, за которыми
следует **одно корневое значение**. Оно и выводится в YAML:

```
start       : declaration* value
declaration : "var" NAME ":=" value
value       : NUMBER | STRING | dict | const_ref
dict        : "([" [pair ("," pair)* ","?] "])"
pair        : NAME ":" value
const_ref   : "$(" NAME ")"
```

Правила, которые в задании не оговорены и выбраны в этой реализации:

* словари вкладываются друг в друга на любую глубину; после последней
  пары можно поставить запятую (как в описании синтаксиса), можно
  оставить словарь пустым: `([ ])`;
* константа доступна только после своего объявления, повторно
  объявить её нельзя;
* `$(имя)` подставляет копию значения константы (число, строку или
  словарь целиком); сами константы в результат не попадают;
* повторяющийся ключ в одном словаре — ошибка;
* комментарий можно поставить между любыми лексемами, вложенные
  комментарии не поддерживаются;
* числа выводятся как вещественные (`8080.0`): целых чисел в языке нет.

## Структура проекта

```
prac3/
├── README.md
├── .gitignore
├── .gitattributes
├── requirements.txt        # lark, PyYAML
├── run.sh / run.bat        # запуск транслятора
├── src/
│   ├── grammar.lark        # грамматика языка для Lark
│   ├── parser.py           # построение парсера, сообщения об ошибках
│   ├── translator.py       # вычисление констант и значений
│   ├── emitter.py          # вывод в YAML
│   ├── errors.py           # классы исключений
│   └── main.py             # командная строка
├── examples/               # примеры конфигураций (*.conf)
│   └── errors/             # примеры с ошибками (*.bad)
├── scripts/                # демонстрация demo.sh / demo.bat
└── tests/                  # модульные тесты (unittest)
```

## 2. Функции и настройки

### Командная строка

```
run.sh [-h] [файл]  > выход.yaml
run.sh < вход.conf  > выход.yaml
```

| Аргумент | Назначение |
|----------|------------|
| `файл` | необязательный путь к входному файлу; без него или `-` — `stdin` |
| `-h`, `--help` | вывести справку и завершить работу |

По заданию вход — `stdin`, выход — `stdout`, и это поведение по
умолчанию. Аргумент `файл` — дополнительное удобство: так проще
запускать транслятор в PowerShell, где нет перенаправления `<`. Потоки работают в кодировке UTF-8; метка BOM в начале
входа (её добавляют Блокнот и PowerShell) допускается.

| Код возврата | Значение |
|:---:|----------|
| `0` | трансляция выполнена, YAML выведен в `stdout` |
| `1` | синтаксическая или смысловая ошибка либо файл не прочитан, сообщение в `stderr` |

### Модули и функции

| Модуль | Функция / класс | Назначение |
|--------|-----------------|------------|
| `parser` | `get_parser()` | строит LALR-парсер Lark по `grammar.lark` (один раз, с кэшем) |
| | `parse(text)` | возвращает дерево разбора или бросает `ConfigSyntaxError` |
| | `describe_error(error, text)` | текст ошибки: позиция, причина, ожидаемое, фрагмент с `^` |
| | `describe_token(token)` | описание неожиданной лексемы |
| | `describe_expected(error)` | понятные названия ожидаемых лексем (`«:=»`, `число`, ...) |
| `translator` | `Translator` | обходит дерево, хранит таблицу констант `constants` |
| | `Translator.run(tree)` | выполняет объявления и возвращает корневое значение |
| | `Translator.evaluate(node)` | вычисляет число, строку, словарь или `$(имя)` |
| | `at(token, text)` | добавляет к сообщению позицию лексемы |
| | `translate(text)` | разбор и вычисление за один вызов |
| `emitter` | `to_yaml(value)` | YAML с сохранением порядка ключей, Unicode и без якорей `&id` |
| `errors` | `TranslationError` | базовое исключение |
| | `ConfigSyntaxError` | синтаксическая ошибка |
| | `ConfigSemanticError` | неизвестная константа, повторное объявление, повтор ключа |
| `main` | `main(argv)` | читает вход, пишет YAML или ошибку, возвращает код |
| | `read_input(path)` | текст из файла `path` или из `stdin`, если `path` равен `-` |
| | `describe_read_error(error)` | понятное описание ошибки чтения файла |
| | `build_arg_parser()` | разбор аргументов (`argparse`) |
| | `use_utf8()` | UTF-8 для потоков (нужно в консоли Windows), BOM во входе отбрасывается |

### Сообщения об ошибках

Синтаксические ошибки начинаются со слов «Синтаксическая ошибка:»,
смысловые — со слова «Ошибка:».

| Ошибка | Пример сообщения |
|--------|------------------|
| недопустимый символ | `строка 2, столбец 11: недопустимый символ '8'; ожидается: «$(», «([», строка, число` |
| пропущена лексема | `строка 4, столбец 5: неожиданная лексема 'y'; ожидается: «,», «])»` |
| обрыв текста | `строка 1, столбец 8: неожиданный конец ввода; ожидается: «,», «])»` |
| неизвестная константа | `строка 2, столбец 10: неизвестная константа 'HOST'` |
| повторное объявление | `строка 1, столбец 18: константа 'A' уже объявлена` |
| повтор ключа | `строка 1, столбец 13: повторяющийся ключ 'a'` |
| нет файла | `Ошибка чтения файла nope.conf: файл не найден` |

После синтаксической ошибки выводится строка входа и `^` под местом
ошибки:

```
Синтаксическая ошибка: строка 4, столбец 5: неожиданная лексема 'y'; ожидается: «,», «])»
    y : 2.0
    ^
```

## 3. Сборка и тесты

Нужен Python 3.9+. Компилировать ничего не нужно, достаточно поставить
зависимости тем же интерпретатором, которым запускается транслятор:

```bash
python -m pip install -r requirements.txt
```

`run.sh` запускает `python3`, если в нём установлены `lark` и
`PyYAML`, иначе `python`.

Запуск тестов из каталога `prac3`:

```bash
python -m unittest discover -v
```

72 теста покрывают каждую конструкцию языка и их вложенность:

| Файл | Что проверяется |
|------|-----------------|
| `tests/test_values.py` | числа, строки, словари: допустимые формы, вложенность на 3 уровня, ошибки |
| `tests/test_constants.py` | константы всех типов, `$(имя)` во вложенных словарях, ошибки объявлений |
| `tests/test_comments.py` | многострочные комментарии между любыми лексемами, незакрытые и вложенные комментарии |
| `tests/test_cli.py` | вывод YAML, сообщения об ошибках, запуск программы, аргумент-файл, все примеры |

### Качество кода

| Требование | Чем проверено | Результат |
|------------|---------------|-----------|
| PEP 8, строки ≤ 79 символов, имена | `flake8`, `pep8-naming` | нарушений нет |
| docstring (PEP 257) у модулей, классов, функций | `pydocstyle --convention=pep257` | нарушений нет |
| цикломатическая сложность ≤ 10 | `flake8 --max-complexity=10` | максимум 6 |
| функции ≤ 40 строк и ≤ 7 аргументов, файлы ≤ 1000 строк | анализ AST | нарушений нет |
| нет магических чисел в сравнениях | поиск по коду | нарушений нет |

```bash
pip install flake8 pep8-naming pydocstyle
flake8 --max-line-length=79 --max-complexity=10 src tests
pydocstyle --convention=pep257 src tests
```

## 4. Примеры использования

```bash
./run.sh examples/web_server.conf
./run.sh < examples/web_server.conf          # то же через stdin
./run.sh examples/game_settings.conf > game.yaml
echo 'var N := 2.0 ([ n : $(N) ])' | ./run.sh
./scripts/demo.sh            # все примеры и все ошибки
```

В PowerShell (Windows):

```powershell
.\run.bat examples\greenhouse.conf
python src\main.py examples\greenhouse.conf
.\run.bat examples\game_settings.conf | Out-File -Encoding utf8 game.yaml
cmd /c ".\run.bat < examples\greenhouse.conf"   # через stdin
cmd /c "scripts\demo.bat"
```

В [`examples/`](examples) лежат три конфигурации из разных предметных
областей.

### Пример 1. Веб-сервер — `examples/web_server.conf`

```
<#
  Пример 1. Веб-сервер.
  Общие параметры вынесены в константы и переиспользуются.
#>
var VERSION := 1.25
var TIMEOUT := 30.0
var TLS := ([
    enabled : @"on",
    cert : @"/etc/ssl/site.crt",
    key : @"/etc/ssl/site.key",
])
var UPSTREAM := ([
    timeout : $(TIMEOUT),
    retries : 3.0,
])

([
    server : ([
        name : @"example.org",
        version : $(VERSION),
        listen : 443.0,
        tls : $(TLS),
    ]),
    <# два бэкенда с одинаковыми настройками таймаутов #>
    backends : ([
        api : ([ host : @"10.0.0.5", port : 8080.0, opts : $(UPSTREAM) ]),
        static : ([ host : @"10.0.0.6", port : 8081.0, opts : $(UPSTREAM) ]),
    ]),
    logging : ([
        level : @"info",
        path : @"/var/log/web/access.log",
        rotate_days : 14.0,
    ]),
])
```

Результат `./run.sh < examples/web_server.conf`:

```yaml
server:
  name: example.org
  version: 1.25
  listen: 443.0
  tls:
    enabled: 'on'
    cert: /etc/ssl/site.crt
    key: /etc/ssl/site.key
backends:
  api:
    host: 10.0.0.5
    port: 8080.0
    opts:
      timeout: 30.0
      retries: 3.0
  static:
    host: 10.0.0.6
    port: 8081.0
    opts:
      timeout: 30.0
      retries: 3.0
logging:
  level: info
  path: /var/log/web/access.log
  rotate_days: 14.0
```

Строка `on` взята в кавычки, чтобы YAML не прочитал её как логическое
значение.

### Пример 2. Настройки игры — `examples/game_settings.conf`

```
var BASE_SPEED := 4.5
var DEFAULT_KEYS := ([
    up : @"W",
    down : @"S",
    left : @"A",
    right : @"D",
    jump : @"Space",
])
var EASY := ([ enemy_damage : 0.5, player_health : 150.0 ])
var HARD := ([ enemy_damage : 1.75, player_health : 80.0 ])

([
    title : @"Подземелья и драконы",
    graphics : ([
        resolution : @"1920x1080",
        fov : 90.0,
        gamma : -0.15,
        vsync : @"enabled",
    ]),
    audio : ([ master : 0.8, music : 0.6, effects : 1.0 ]),
    controls : ([
        player_one : $(DEFAULT_KEYS),
        walk_speed : $(BASE_SPEED),
    ]),
    difficulty : ([
        easy : $(EASY),
        hard : $(HARD),
    ]),
])
```

```yaml
title: Подземелья и драконы
graphics:
  resolution: 1920x1080
  fov: 90.0
  gamma: -0.15
  vsync: enabled
audio:
  master: 0.8
  music: 0.6
  effects: 1.0
controls:
  player_one:
    up: W
    down: S
    left: A
    right: D
    jump: Space
  walk_speed: 4.5
difficulty:
  easy:
    enemy_damage: 0.5
    player_health: 150.0
  hard:
    enemy_damage: 1.75
    player_health: 80.0
```

### Пример 3. Умная теплица — `examples/greenhouse.conf`

```
var MIN_TEMP := 18.0
var MAX_TEMP := 27.5
var CLIMATE := ([ min_temp : $(MIN_TEMP), max_temp : $(MAX_TEMP) ])
var POLL := 60.0

([
    greenhouse : @"Теплица №2",
    location : ([ lat : 55.7558, lon : 37.6173 ]),
    zones : ([
        tomatoes : ([ climate : $(CLIMATE), humidity : 65.0 ]),
        cucumbers : ([ climate : $(CLIMATE), humidity : 80.0 ]),
    ]),
    sensors : ([
        air : ([ model : @"DHT22", poll_seconds : $(POLL) ]),
        soil : ([ model : @"Capacitive v1.2", poll_seconds : $(POLL) ]),
    ]),
    <# полив включается при влажности почвы ниже порога #>
    irrigation : ([
        threshold : 35.0,
        duration_minutes : 7.5,
        schedule : ([ morning : @"06:00", evening : @"20:30" ]),
    ]),
])
```

```yaml
greenhouse: Теплица №2
location:
  lat: 55.7558
  lon: 37.6173
zones:
  tomatoes:
    climate:
      min_temp: 18.0
      max_temp: 27.5
    humidity: 65.0
  cucumbers:
    climate:
      min_temp: 18.0
      max_temp: 27.5
    humidity: 80.0
sensors:
  air:
    model: DHT22
    poll_seconds: 60.0
  soil:
    model: Capacitive v1.2
    poll_seconds: 60.0
irrigation:
  threshold: 35.0
  duration_minutes: 7.5
  schedule:
    morning: 06:00
    evening: '20:30'
```

Константа-словарь `CLIMATE` сама построена из констант `MIN_TEMP` и
`MAX_TEMP` и подставлена в две зоны.

### Примеры ошибок — `examples/errors/`

| Файл | Ошибка |
|------|--------|
| `syntax_number.bad` | целое `8080` вместо числа с дробной частью |
| `missing_comma.bad` | нет запятой между парами словаря |
| `unknown_const.bad` | константа `HOST` не объявлена |
| `duplicate_key.bad` | ключ `a` повторяется в словаре |

```
$ ./run.sh < examples/errors/syntax_number.bad
Синтаксическая ошибка: строка 2, столбец 11: недопустимый символ '8'; ожидается: «$(», «([», строка, число
([ port : 8080 ])
          ^
```
