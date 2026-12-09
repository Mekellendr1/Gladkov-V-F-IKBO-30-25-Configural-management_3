# nb2toml — транспилятор учебного конфигурационного языка (вариант 7)

## Общее описание

Инструмент командной строки, который читает файл на учебном
конфигурационном языке (вариант 7), разбирает его, вычисляет
константные выражения и сериализует результат в TOML. Стек:
Python 3.11+, `lark` для разбора, `tomli-w` для сериализации,
`pytest` и `ruff` для тестов и линтера. Запуск — через `run.sh`
или `python -m src -i input.conf -o output.toml`.

## Описание функций и настроек

| Модуль | Сигнатура | Назначение |
| --- | --- | --- |
| `src.ast_nodes` | `class NumberValue(value: float)` | Литерал числа с плавающей точкой |
| `src.ast_nodes` | `class ArrayValue(items: tuple)` | Литерал массива с сохранением вложенности |
| `src.ast_nodes` | `class NameRef(name: str)` | Ссылка на ранее объявленную константу |
| `src.ast_nodes` | `class ExpressionNode(operator, left, right)` | Невычисленный узел бинарного выражения |
| `src.ast_nodes` | `class Declaration(name, value, line, column)` | Оператор `ИМЯ: значение` с позицией |
| `src.constants` | `ZERO, ONE, MAX_SAFE_RESULT` | Именованные числовые границы |
| `src.constants` | `OPERATOR_ADD, OPERATOR_MOD, OPERATOR_POW` | Строковые ключи операций |
| `src.constants` | `EXIT_OK, EXIT_LANGUAGE_ERROR, EXIT_IO_ERROR` | Коды завершения процесса 0/1/2 |
| `src.constants` | `UNKNOWN_POSITION, SNIPPET_MAX_LENGTH` | Позиция по умолчанию и лимит фрагмента |
| `src.emitter` | `_plain_value(value) -> float \| list` | Превращает узел значения в данные Python |
| `src.emitter` | `to_document(declarations) -> dict` | Строит словарь в порядке исходника |
| `src.emitter` | `emit_toml(declarations) -> str` | Сериализует программу в текст TOML |
| `src.errors` | `class LanguageLevelError(message, line, column, snippet)` | Ошибка языка с позицией |
| `src.errors` | `LanguageLevelError.format() -> str` | Форматирует сообщение с позицией |
| `src.evaluator` | `_error(message, decl) -> LanguageLevelError` | Создаёт семантическую ошибку |
| `src.evaluator` | `_number_of(value, decl) -> float` | Извлекает float из узла числа |
| `src.evaluator` | `_resolve_operand(operand, env, decl) -> float` | Сводит операнд к float |
| `src.evaluator` | `_eval_expression(node, env, decl) -> float` | Рекурсивно вычисляет выражение |
| `src.evaluator` | `_eval_value(value, env, decl)` | Вычисляет значение объявления |
| `src.evaluator` | `_check_declaration(decl, env) -> None` | Проверяет повторные имена |
| `src.evaluator` | `evaluate_program(declarations) -> list` | Точка входа вычислителя |
| `src.operations` | `add(left, right) -> float` | Сложение с проверкой переполнения |
| `src.operations` | `mod(left, right) -> float` | Остаток через `math.fmod` |
| `src.operations` | `power(base, exponent) -> float` | Степень через `math.pow` |
| `src.operations` | `apply_operation(operator, left, right) -> float` | Диспетчеризация по таблице |
| `src.parser` | `_load_parser() -> Lark` | Кэшированно строит парсер Lark |
| `src.parser` | `_source_line(source, line) -> str` | Возвращает текст строки исходника |
| `src.parser` | `_snippet_for(error, source) -> str` | Извлекает фрагмент у ошибки |
| `src.parser` | `_to_language_error(error, source)` | Превращает lark-ошибку в нашу |
| `src.parser` | `parse_source(source) -> Tree` | Разбирает исходный текст |
| `src.transformer` | `_unwrap_expr(value)` | Разворачивает обёртки expr-правил |
| `src.transformer` | `class ProgramTransformer(Transformer)` | Строит узлы из дерева разбора |
| `src.transformer` | `ProgramTransformer.number(items)` | Преобразует NUMBER в NumberValue |
| `src.transformer` | `ProgramTransformer.ref(items)` | Преобразует NAME в NameRef |
| `src.transformer` | `ProgramTransformer.array(items)` | Собирает ArrayValue |
| `src.transformer` | `ProgramTransformer.expr(items)` | Строит ExpressionNode |
| `src.transformer` | `ProgramTransformer.item(items)` | Строит Declaration с позицией |
| `src.transformer` | `ProgramTransformer.start(items)` | Возвращает список объявлений |
| `src.transformer` | `transform_program(tree) -> list` | Точка входа трансформера |
| `src.cli` | `_parse_args(argv) -> Namespace` | Разбирает ключи `-i` и `-o` |
| `src.cli` | `_read_input(path) -> str` | Читает входной файл UTF-8 |
| `src.cli` | `_transpile(text) -> str` | Прогоняет конвейер до TOML |
| `src.cli` | `_write_output(path, text) -> None` | Записывает выходной TOML |
| `src.cli` | `main(argv) -> int` | Точка входа CLI |

Ключи CLI:

- `-i/--input` (обязательный) — путь к входному `.conf`-файлу.
- `-o/--output` (обязательный) — путь к выходному `.toml`-файлу.
- `--help` — справка argparse, код возврата 0.

Коды возврата:

- `0` — успех, выходной файл создан.
- `1` — ошибка языка (синтаксис или семантика), stderr с позицией,
  выходной файл не создаётся и не портится.
- `2` — ошибка ввода-вывода (нет входного файла, нельзя записать).

## Сборка и тесты

```bash
make install
make test
make lint
make coverage
```

Команды определены в `Makefile`, `run.sh` пересылает аргументы
в `python3 -m src "$@"`.

## Примеры использования

Запуск через `./run.sh -i examples/<имя>.conf -o out.toml`.

### examples/render.conf — настройки рендера

Вход:

```text
NB. Настройки рендера сцены
<!-- Трассировка лучей, версия 1 -->
WIDTH: 1920.0
HEIGHT: 1080.0
PIXELS: ^[+ WIDTH HEIGHT]
GAMMA: 4.0
EXPOSURE: ^[pow() GAMMA 0.5]
CHANNELS: '( 1.0 0.0 '( 0.5 0.25 ) )
RESOLUTIONS: '( '( 1920.0 1080.0 ) '( 1280.0 720.0 ) )
LAYERS: '( )
OFFSET: ^[mod() WIDTH 100.0]
BRIGHTNESS: ^[+ EXPOSURE OFFSET]
```

Выход TOML:

```toml
WIDTH = 1920.0
HEIGHT = 1080.0
PIXELS = 3000.0
GAMMA = 4.0
EXPOSURE = 2.0
CHANNELS = [
    1.0,
    0.0,
    [
        0.5,
        0.25,
    ],
]
RESOLUTIONS = [
    [
        1920.0,
        1080.0,
    ],
    [
        1280.0,
        720.0,
    ],
]
LAYERS = []
OFFSET = 20.0
BRIGHTNESS = 22.0
```

### examples/physics.conf — физическая симуляция

Вход:

```text
NB. Физическая симуляция твёрдого тела
<!-- Гравитация и трение, шаг 0.01 -->
GRAVITY: 9.0
MASS: 2.0
FRICTION: 0.5
FORCE: ^[+ GRAVITY MASS]
VELOCITY: ^[mod() FORCE 3.0]
ACCEL: ^[pow() MASS 3.0]
VECTORS: '( '( 1.0 2.0 ) '( 3.0 4.0 ) )
DEEP: '( '( '( 5.0 ) ) )
HISTORY: '( )
IMPACT: ^[+ ACCEL VELOCITY]
```

Выход TOML:

```toml
GRAVITY = 9.0
MASS = 2.0
FRICTION = 0.5
FORCE = 11.0
VELOCITY = 2.0
ACCEL = 8.0
VECTORS = [
    [
        1.0,
        2.0,
    ],
    [
        3.0,
        4.0,
    ],
]
DEEP = [
    [
        [
            5.0,
        ],
    ],
]
HISTORY = []
IMPACT = 10.0
```

### examples/balance.conf — баланс RPG-персонажа

Вход:

```text
NB. Баланс RPG-персонажа
<!-- Класс: воин, уровень 10 -->
HP: 100.0
LEVEL: 10.0
STRENGTH: 5.0
BONUS: ^[+ HP LEVEL]
HPMOD: ^[mod() BONUS 7.0]
CRIT: ^[pow() STRENGTH 2.0]
SKILLS: '( '( 1.0 2.0 ) '( 3.0 ) )
STATS: '( '( 1.0 ) '( 2.0 '( 3.0 ) ) )
ITEMS: '( )
FINAL: ^[+ HPMOD CRIT]
```

Выход TOML:

```toml
HP = 100.0
LEVEL = 10.0
STRENGTH = 5.0
BONUS = 110.0
HPMOD = 5.0
CRIT = 25.0
SKILLS = [
    [
        1.0,
        2.0,
    ],
    [
        3.0,
    ],
]
STATS = [
    [
        1.0,
    ],
    [
        2.0,
        [
            3.0,
        ],
    ],
]
ITEMS = []
FINAL = 30.0
```

## Принятые решения

- Пустой массив `'( )` разрешён и сериализуется в `[]`.
- Константа объявляется строго до использования; ссылка вперёд —
  ошибка языка с именем проблемной константы.
- Повторное объявление того же имени — ошибка языка.
- Массив в арифметическом выражении — ошибка типа.
- `mod()` реализован через `math.fmod`: знак результата следует
  за делимым, деление на ноль — ошибка языка.
- `pow()` реализован через `math.pow`; ошибки области и
  переполнение становятся ошибками языка.
- Все числа — `float`; целые литералы вроде `1` запрещены
  грамматикой, нужно `1.0`.
- Маркер массива `'( ` цельный: пробел между `'` и `(`
  недопустим.
- Имена констант — только заглавные латинские буквы `[A-Z]+`,
  подчёркивания запрещены.
- Выходной файл пишется только после успешной генерации TOML
  в памяти; при ошибке существующий файл не портится.

## Формат сообщений об ошибках

```
сообщение (line N, column M): -> фрагмент
```

Примеры реальных сообщений:

```
Unexpected character '_' (line 3, column 5): -> _HP: 100.0
Unexpected token Token('NUMBER', '1'); expected one of: APOSTROPHE, NUMBER, ^[ (line 1, column 4): -> 1
unknown constant 'C' (line 2, column 1): -> A
```
