"""Incremental, small VT screen for inline-terminal verification."""
import codecs
import unicodedata


class Screen:
    def __init__(self, rows=24, cols=120):
        self.rows, self.cols = rows, cols
        self.row = self.col = 0
        self.history = []
        self.lines = [[' '] * cols for _ in range(rows)]
        self.saw_alt_screen = False
        self.decoder = codecs.getincrementaldecoder('utf-8')('replace')
        self.pending = ''

    def newline(self):
        self.row += 1
        if self.row >= self.rows:
            self.history.append(''.join(self.lines.pop(0)).rstrip())
            self.lines.append([' '] * self.cols)
            self.row = self.rows - 1

    def feed(self, data):
        self.pending += self.decoder.decode(data)
        s = self.pending
        i = 0
        while i < len(s):
            c = s[i]
            if c == '\x1b':
                if i + 1 >= len(s): break
                if s[i+1] == ']':
                    j = i + 2
                    while j < len(s) and s[j] != '\a' and s[j:j+2] != '\x1b\\': j += 1
                    if j == len(s): break
                    i = j + (1 if s[j] == '\a' else 2)
                    continue
                if s[i+1] == '[':
                    j = i + 2
                    while j < len(s) and not ('@' <= s[j] <= '~'): j += 1
                    if j == len(s): break
                    self.csi(s[i+2:j], s[j]); i = j + 1
                    continue
                i += 2
                continue
            if c == '\r': self.col = 0
            elif c == '\n': self.newline()
            elif c == '\b': self.col = max(0, self.col - 1)
            elif c >= ' ':
                width = 0 if unicodedata.combining(c) else (2 if unicodedata.east_asian_width(c) in 'WF' else 1)
                if width == 0:
                    if self.col: self.lines[self.row][min(self.col, self.cols)-1] += c
                else:
                    if self.col + width > self.cols: self.col = 0; self.newline()
                    self.lines[self.row][self.col] = c
                    if width == 2: self.lines[self.row][self.col+1] = ''
                    self.col += width
            i += 1
        self.pending = s[i:]

    def csi(self, args, cmd):
        if args.startswith('?'):
            if cmd == 'h' and any(x in ('1049', '47') for x in args[1:].split(';')): self.saw_alt_screen = True
            return
        try: p = [int(x or 0) for x in args.split(';')]
        except ValueError: return
        n = p[0] or 1
        if cmd in 'Hf': self.row = min(self.rows-1, n-1); self.col = min(self.cols-1, (p[1] or 1)-1 if len(p)>1 else 0)
        elif cmd == 'A': self.row = max(0, self.row-n)
        elif cmd == 'B': self.row = min(self.rows-1, self.row+n)
        elif cmd == 'C': self.col = min(self.cols-1, self.col+n)
        elif cmd == 'D': self.col = max(0, self.col-n)
        elif cmd == 'G': self.col = min(self.cols-1, n-1)
        elif cmd in 'KJ':
            mode = p[0]
            for r in range(self.rows):
                for col in range(self.cols):
                    pos, cur = r*self.cols+col, self.row*self.cols+self.col
                    if (cmd == 'J' or r == self.row) and (mode == 2 or (mode == 0 and pos >= cur) or (mode == 1 and pos <= cur)):
                        self.lines[r][col] = ' '

    def text(self):
        return '\n'.join(''.join(line).rstrip() for line in self.lines)

    def full_transcript(self):
        return '\n'.join(self.history + [self.text()])
