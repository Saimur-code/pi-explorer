"""PI Explorer: keep this file in the same folder as pi.txt"""
import curses, mmap, os, re, time

NAMES = "black red orange yellow green cyan blue purple pink white".split()
CODES = [16, 196, 208, 226, 46, 51, 21, 129, 201, 231]

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pi.txt")
with open(path, "rb") as f:
    pi = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)

end = len(pi)
while not pi[end - 1:end].isdigit():
    end -= 1
N = end - 2  # number of decimals


def get(p, n):
    """n digits starting at decimal p"""
    return pi[p + 1:min(p + 1 + n, end)].decode()


def ask_start():
    s = input(f"Start at decimal (1 to {N:,}): ").strip() or "1"
    if s.isdigit() and 1 <= int(s) <= N:
        return int(s)
    print("Out of range")
    return None


def box(d):
    return f"\033[48;5;{CODES[int(d)]}m  \033[0m"


def paint(d, width=20):
    for i in range(0, len(d), width):
        print("".join(box(x) for x in d[i:i + width]))


def find(pattern):
    """Return the first match after '3.', and print the time"""
    print("Searching...")
    t = time.time()
    m = re.compile(pattern.encode()).search(pi, 2)
    print(f"Took {time.time() - t:.2f} s")
    if not m:
        print("Not found")
        return None
    print(f"Found at decimal {m.start() - 1:,}")
    return m


def number_search():
    q = input("Digits: ").strip()
    if q.isdigit():
        find(q)
    else:
        print("Digits only")


def text_search():
    word = "".join(c for c in input("Text: ").upper() if "A" <= c <= "Z")
    if not word:
        print("Use English letters")
        return
    pattern = ""
    for c in word:
        pairs = [f"{n:02d}" for n in range(ord(c) - 65, 100, 26)]
        pattern += "(?:" + "|".join(pairs) + ")"
    m = find(pattern)
    if m:
        print(word, "=", m.group().decode())


def letter_view():
    p = ask_start()
    if p:
        d = get(p, 400)
        print("".join(chr(65 + int(d[i:i + 2]) % 26)
                      for i in range(0, len(d) - 1, 2)))


def color_view():
    p = ask_start()
    if p:
        paint(get(p, 800))


def color_search():
    for d, name in enumerate(NAMES):
        print(box(d), name)
    words = input("Colors: ").lower().split()
    if not words or any(w not in NAMES for w in words):
        print("Use names from the list")
        return
    m = find("".join(str(NAMES.index(w)) for w in words))
    if m:
        paint(get(m.start() - 1, 100))


def show_bw(values):
    for y in range(0, len(values), 7):
        print("".join("⬜" if v else "⬛" for v in values[y:y + 7]))


def bw_search():
    q = input("Pattern of b and w: ").lower().replace(" ", "")
    if not q or set(q) - set("bw"):
        print("Use only b and w")
        return
    m = find("".join("[0-4]" if c == "b" else "[5-9]" for c in q))
    if m:
        d = get(m.start() - 1, max(len(q), 49))
        show_bw([x >= "5" for x in d])


def edit(scr, g):
    curses.curs_set(0)
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLACK)
    r = c = 0
    while True:
        scr.erase()
        for i in range(49):
            y, x = divmod(i, 7)
            t = f"[{g[i]}]" if (y, x) == (r, c) else f" {g[i]} "
            scr.addstr(y, x * 3, t, curses.color_pair(1 if g[i] else 2))
        scr.addstr(8, 0, "Arrows: move  Enter: change")
        scr.addstr(9, 0, "0/1: set  S: search  Q: back")
        k = scr.getch()
        n = r * 7 + c
        if k == curses.KEY_UP:
            r = (r - 1) % 7
        elif k == curses.KEY_DOWN:
            r = (r + 1) % 7
        elif k == curses.KEY_LEFT:
            c = (c - 1) % 7
        elif k == curses.KEY_RIGHT:
            c = (c + 1) % 7
        elif k in (10, 13, curses.KEY_ENTER):
            g[n] = 1 - g[n]
        elif k in (ord("0"), ord("1")):
            g[n] = k - ord("0")
        elif k in (ord("s"), ord("S")):
            return True
        elif k in (ord("q"), ord("Q")):
            return False


def closest(grid):
    """Top 3 rows exact, then the best match for the rest"""
    p = re.compile("".join("[5-9]" if v else "[0-4]"
                           for v in grid[:21]).encode())
    best, pos, at = -1, 0, 2
    while best < 49 and (m := p.search(pi, at)):
        at = m.start() + 1
        d = pi[m.start():m.start() + 49]
        if len(d) == 49 and d.isdigit():
            score = sum((x >= 53) == v for x, v in zip(d, grid))
            if score > best:
                best, pos = score, m.start()
    return best, pos


def logo_search():
    grid = [0] * 49
    while curses.wrapper(edit, grid):
        print("Searching, please wait...")
        t = time.time()
        best, pos = closest(grid)
        if best < 0:
            print("Not found")
        else:
            print("Yours:")
            show_bw(grid)
            print("In π:")
            show_bw([x >= 53 for x in pi[pos:pos + 49]])
            print(f"{best}/49 match at decimal {pos - 1:,}")
        print(f"Took {time.time() - t:.0f} s")
        input("Press Enter to edit again")


def viewer():
    p = ask_start()
    while p and p <= N:
        d = get(p, 500)
        for i in range(0, len(d), 50):
            line = d[i:i + 50]
            print(f"{p + i:>11,}")
            print(" ".join(line[j:j + 10] for j in range(0, len(line), 10)))
        p += len(d)
        k = input("Enter: next, number: jump, q: back ").strip()
        if k == "q":
            break
        if k.isdigit() and int(k) >= 1:
            p = int(k)


def rounded(n):
    """pi rounded to n decimals"""
    head = pi[:n + 2].decode()
    if pi[n + 2:n + 3] >= b"5":
        t = head.rstrip("9")
        head = t[:-1] + str(int(t[-1]) + 1) + "0" * (len(head) - len(t))
    return head


def round_pi():
    q = input("Decimals (up to your file size): ").strip()
    if q.isdigit() and 1 <= int(q) <= N - 1:
        print(rounded(int(q)))
    else:
        print("Out of range")


MENU = [
    ("Search a number", number_search),
    ("Search a word", text_search),
    ("Letter view", letter_view),
    ("Color view", color_view),
    ("Search colors", color_search),
    ("Search black/white", bw_search),
    ("Draw a 7x7 logo", logo_search),
    ("Digit viewer", viewer),
    ("Round π", round_pi),
]


def main():
    while True:
        print(f"\n=== π Explorer ({N:,} decimals) ===")
        for i, (name, _) in enumerate(MENU, 1):
            print(f"{i}. {name}")
        print("0. Quit")
        try:
            choice = input("Choose: ").strip()
            if choice == "0":
                break
            if choice.isdigit() and 1 <= int(choice) <= len(MENU):
                MENU[int(choice) - 1][1]()
        except KeyboardInterrupt:
            print("\nBack to menu")


if __name__ == "__main__":
    main()
