# =============================================================
# ANALISIS LEKSIKAL
# =============================================================

class Lexer:
    KEYWORDS = ['cetak', 'jika', 'ataujika', 'selain', 'akhir', 'selama', 'untuk', 'dari', 'sampai']
    OPERATORS = ['=', '+', '-', '*', '/', '==', '!=', '<', '>', '<=', '>=']
    SYMBOLS = ['(', ')', ':']

    def __init__(self, code):
        self.code = code 
        self.line_nr = 0 
        self.returned_token = None 
        self.token_feed = self.tokens() 

    def raise_error(self, msg):
        raise ValueError(f"Baris {self.line_nr}: {msg}")

    def tokens(self):
        for line in self.code.splitlines():
            self.line_nr += 1
            line = line.strip()

            if line == '':
                yield ('NEWLINE',)
                continue

            i = 0
            tokens = []

            while i < len(line):
                ch = line[i]

                if ch.isspace():
                    i += 1
                    continue

                # String
                if ch in '"\'':
                    quote = ch
                    i += 1
                    start = i

                    while i < len(line) and line[i] != quote:
                        i += 1

                    if i >= len(line):
                        self.raise_error("String tidak ditutup")

                    tokens.append(('STRING', line[start:i]))
                    i += 1
                    continue

                # Operator dua karakter
                if i + 1 < len(line) and line[i:i + 2] in ['==', '!=', '<=', '>=']:
                    tokens.append(line[i:i + 2])
                    i += 2
                    continue

                # Operator / simbol satu karakter
                if ch in "=+-*/()<>:":
                    tokens.append(ch)
                    i += 1
                    continue

                # Angka
                if ch.isdigit() or (ch == '.' and i + 1 < len(line) and line[i + 1].isdigit()):
                    start = i
                    has_dot = False

                    if ch == '.':
                        has_dot = True
                        i += 1

                    while i < len(line) and line[i].isdigit():
                        i += 1

                    if i < len(line) and line[i] == '.':
                        if has_dot:
                            self.raise_error("Angka tidak valid: terlalu banyak titik desimal")

                        has_dot = True
                        i += 1

                        if i < len(line) and line[i].isdigit():
                            while i < len(line) and line[i].isdigit():
                                i += 1

                    tokens.append(line[start:i])
                    continue

                # Identifier / Keyword
                if ch.isalpha() or ch == '_':
                    start = i

                    while i < len(line) and (line[i].isalnum() or line[i] == '_'):
                        i += 1
                    tokens.append(line[start:i])
                    continue

                self.raise_error(f"Token tidak sah: {ch}")

            # Klasifikasi token
            for t in tokens:
                if isinstance(t, tuple):
                    yield t
                    continue
                if t in self.KEYWORDS:
                    yield ('KEYWORD', t)
                elif t in self.OPERATORS:
                    yield ('OPERATOR', t)
                elif t in self.SYMBOLS:
                    yield ('SYMBOL', t)
                elif t.replace('.', '', 1).isdigit():
                    if '.' in t:
                        yield ('NUMBER', float(t))
                    else:
                        yield ('NUMBER', int(t))
                else:
                    yield ('IDENTIFIER', t)

            yield ('NEWLINE',)

    def next_token(self):
        if self.returned_token is not None:
            tok = self.returned_token
            self.returned_token = None
            return tok

        try:
            return next(self.token_feed)
        except StopIteration:
            return None

    def return_token(self, tok):
        if tok is not None:
            self.returned_token = tok

    def reset_tokenizer(self):
        self.line_nr = 0
        self.returned_token = None
        self.token_feed = self.tokens()
