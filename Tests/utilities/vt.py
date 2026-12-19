"""Minimal VT100/xterm screen model used to test the curses console through a pty."""
import re
class Screen:
    """Minimal VT100/xterm screen model, enough for ncurses output."""
    def __init__(self, rows, cols):
        self.rows, self.cols = rows, cols
        self.grid = [[" "] * cols for _ in range(rows)]
        self.y = self.x = 0
        self.last = " "
    def text(self):
        return "\n".join("".join(r).rstrip() for r in self.grid)
    def _put(self, ch):
        if self.x >= self.cols:
            self.x = 0; self.y = min(self.rows - 1, self.y + 1)
        if 0 <= self.y < self.rows:
            self.grid[self.y][self.x] = ch
        self.x += 1; self.last = ch
    def feed(self, data):
        i = 0
        while i < len(data):
            ch = data[i]
            if ch == "\x1b":
                m = re.match(r"\x1b\[([?>=]?)([0-9;]*)([A-Za-z@`])", data[i:])
                if m:
                    self._csi(m.group(1), m.group(2), m.group(3)); i += m.end(); continue
                m = re.match(r"\x1b[()][0-9A-B]|\x1b[=>78DEMc]|\x1b\][^\x07]*\x07", data[i:])
                i += m.end() if m else 1
                continue
            if ch == "\r": self.x = 0
            elif ch == "\n": self.y = min(self.rows - 1, self.y + 1)
            elif ch == "\b": self.x = max(0, self.x - 1)
            elif ch == "\t": self.x = min(self.cols - 1, (self.x // 8 + 1) * 8)
            elif ch in "\x07\x0e\x0f": pass
            elif ch >= " ": self._put(ch)
            i += 1
    def _csi(self, priv, args, cmd):
        if priv: return
        nums = [int(a) if a else 0 for a in args.split(";")] if args else []
        n = (nums[0] if nums and nums[0] else 1)
        if cmd == "H" or cmd == "f":
            self.y = (nums[0] if nums and nums[0] else 1) - 1
            self.x = (nums[1] if len(nums) > 1 and nums[1] else 1) - 1
        elif cmd == "A": self.y = max(0, self.y - n)
        elif cmd == "B": self.y = min(self.rows - 1, self.y + n)
        elif cmd == "C": self.x = min(self.cols - 1, self.x + n)
        elif cmd == "D": self.x = max(0, self.x - n)
        elif cmd == "G" or cmd == "`": self.x = n - 1
        elif cmd == "d": self.y = n - 1
        elif cmd == "b":
            for _ in range(n): self._put(self.last)
        elif cmd == "X":
            for k in range(n):
                if self.x + k < self.cols: self.grid[self.y][self.x + k] = " "
        elif cmd == "K":
            mode = nums[0] if nums else 0
            rng = range(self.x, self.cols) if mode == 0 else range(0, self.x + 1) if mode == 1 else range(self.cols)
            for k in rng: self.grid[self.y][k] = " "
        elif cmd == "J":
            mode = nums[0] if nums else 0
            if mode == 2 or mode == 3:
                self.grid = [[" "] * self.cols for _ in range(self.rows)]
            elif mode == 0:
                for k in range(self.x, self.cols): self.grid[self.y][k] = " "
                for r in range(self.y + 1, self.rows): self.grid[r] = [" "] * self.cols
        elif cmd == "P":
            row = self.grid[self.y]; del row[self.x:self.x + n]; row += [" "] * n
        elif cmd == "@":
            row = self.grid[self.y]
            for _ in range(n): row.insert(self.x, " ")
            del row[self.cols:]
        elif cmd == "L":
            for _ in range(n):
                self.grid.insert(self.y, [" "] * self.cols); del self.grid[self.rows:]
        elif cmd == "M":
            for _ in range(n):
                del self.grid[self.y]; self.grid.append([" "] * self.cols)
