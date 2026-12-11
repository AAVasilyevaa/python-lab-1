def read_int(label, minimum=None, maximum=None):
    while True:
        try:
            value = int(input(label + ": "))
        except ValueError:
            print("Введите целое число.")
            continue
        if minimum is not None and value < minimum:
            print("Минимальное значение:", minimum)
        elif maximum is not None and value > maximum:
            print("Максимальное значение:", maximum)
        else:
            return value


def brightness(label):
    return read_int(label, 0, 255)


def choice(label, options):
    while True:
        value = input(label + ": ").strip().lower()
        if value in options:
            return value
        print("Допустимые значения:", ", ".join(options))


def canvas(w, h):
    bg = brightness("Яркость фона")
    return [bytearray([bg]) * w for _ in range(h)]


def square(image, cx, cy, side, value):
    left, top = cx - side // 2, cy - side // 2
    right, bottom = left + side - 1, top + side - 1
    w, h = len(image[0]), len(image)
    for y in (top, bottom):
        if 0 <= y < h:
            for x in range(max(0, left), min(w, right + 1)):
                image[y][x] = value
    for x in (left, right):
        if 0 <= x < w:
            for y in range(max(0, top), min(h, bottom + 1)):
                image[y][x] = value


def squares(w, h, nested):
    cx, cy = read_int("Центр cx"), read_int("Центр cy")
    side = read_int("Сторона", 1)
    count, step = 1, 1
    if nested:
        count = read_int("Количество квадратов", 1)
        step = read_int("Шаг вложенности", 1)
    start = brightness("Начальная яркость" if nested else "Яркость квадрата")
    end = brightness("Конечная яркость") if nested else start
    image = canvas(w, h)
    for i in range(min(count, (side - 1) // (2 * step) + 1)):
        t = i / (count - 1) if count > 1 else 0
        square(image, cx, cy, side - 2 * i * step, round(start + (end - start) * t))
    return image


def draw_line(image, x0, y0, x1, y1, value):
    steep = abs(y1 - y0) > abs(x1 - x0)
    if steep:
        x0, y0, x1, y1 = y0, x0, y1, x1
    if x0 > x1:
        x0, y0, x1, y1 = x1, y1, x0, y0
    extent = len(image) if steep else len(image[0])
    first, last = max(x0, 0), min(x1, extent - 1)
    if first > last:
        return
    dx, dy = x1 - x0, abs(y1 - y0)
    direction = 1 if y1 >= y0 else -1
    offset, error = divmod((first - x0) * dy + dx // 2, max(dx, 1))
    y = y0 + direction * offset
    for x in range(first, last + 1):
        col, row = (y, x) if steep else (x, y)
        if 0 <= row < len(image) and 0 <= col < len(image[0]):
            image[row][col] = value
        error += dy
        if dx and error >= dx:
            y += direction
            error -= dx


def line(w, h):
    coords = [read_int(name) for name in ("x0", "y0", "x1", "y1")]
    value = brightness("Яркость линии")
    image = canvas(w, h)
    draw_line(image, *coords, value)
    return image


def gradient(w, h):
    direction = choice("Направление (horizontal / vertical / diagonal)",
                       ("horizontal", "vertical", "diagonal"))
    start, end = brightness("Начальная яркость"), brightness("Конечная яркость")
    if choice("Инверсия (да/нет)", ("да", "нет")) == "да":
        start, end = end, start
    use_x = direction != "vertical"
    use_y = direction != "horizontal"
    span = max(1, (w - 1) * use_x + (h - 1) * use_y)
    return [bytearray(round(start + (end - start) * ((x * use_x + y * use_y) / span))
                      for x in range(w)) for y in range(h)]


def save(image, filename):
    with open(filename, "w", encoding="ascii") as out:
        out.write(f"P2\n{len(image[0])} {len(image)}\n255\n")
        for row in image:
            for i in range(0, len(row), 17):
                print(*row[i:i + 17], file=out)


def main():
    while True:
        print("\n=== Генератор PGM P2 ===\n1. Квадрат\n2. Вложенные квадраты"
              "\n3. Отрезок\n4. Вариант 1 — градиент\n0. Выход")
        mode = read_int("Выберите пункт", 0, 4)
        if mode == 0:
            return
        w, h = read_int("Ширина", 1), read_int("Высота", 1)
        try:
            if mode in (1, 2):
                image = squares(w, h, mode == 2)
            elif mode == 3:
                image = line(w, h)
            else:
                image = gradient(w, h)
        except (MemoryError, OverflowError):
            print("Изображение слишком велико.")
            continue
        while True:
            filename = input("Имя выходного файла: ").strip()
            if not filename:
                print("Введите имя файла.")
                continue
            try:
                save(image, filename)
            except (OSError, ValueError) as error:
                print("Ошибка записи:", error)
                continue
            print(f"Сохранено: {filename} ({w}x{h})")
            break


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nВыход.")
