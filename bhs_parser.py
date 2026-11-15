# =============================================================
# ANALISIS SINTAKSIS / PARSING + AST
# =============================================================

from bhs_ast import (
    NumberNode, StringNode, VarNode, BinOpNode,
    AssignNode, PrintNode, IfNode, WhileNode, ForNode, UnaryOpNode
)


class Parser:
    def __init__(self, lexer):
        self.lexer = lexer

    def raise_error(self, msg):
        raise ValueError(f"Baris {self.lexer.line_nr}: {msg}")
        
    def next_token(self):
        return self.lexer.next_token()

    def return_token(self, tok):
        self.lexer.return_token(tok)

    def parse_program(self):
        statements = []

        while True:
            tok = self.next_token()

            if tok is None:
                break

            if tok[0] == 'NEWLINE':
                continue

            self.return_token(tok)
            stmt = self.parse_statement()

            if stmt is not None:
                statements.append(stmt)

        return statements

    def parse_statement(self):
        tok = self.next_token()

        if tok is None:
            return None

        line = self.lexer.line_nr
        self.return_token(tok)

        stmt = self._parse_statement()
        if stmt is not None:
            stmt.line = line
        return stmt

    def _parse_statement(self):
        tok = self.next_token()

        if tok is None:
            return None

        if tok == ('KEYWORD', 'cetak'):
            return self.parse_print()

        if tok == ('KEYWORD', 'jika'):
            return self.parse_if()

        if tok == ('KEYWORD', 'selama'):
            return self.parse_while()

        if tok == ('KEYWORD', 'untuk'):
            return self.parse_for()

        if tok[0] == 'IDENTIFIER':
            self.return_token(tok)
            return self.parse_assignment()

        if tok == ('KEYWORD', 'akhir'):
            self.raise_error("'akhir' tidak memiliki pasangan 'jika'")

        if tok == ('KEYWORD', 'ataujika'):
            self.raise_error("'ataujika' harus berada di dalam blok 'jika'")

        if tok == ('KEYWORD', 'selain'):
            self.raise_error("'selain' harus berada di dalam blok 'jika'")

        self.raise_error(f"Pernyataan tidak dikenal: {tok}")

    def parse_print(self):
        # TODO 1: PERNYATAAN CETAK
        expr = self.parse_expression()
        if expr is None:
            self.raise_error("Diharapkan ekspresi setelah 'cetak'")
        self.expect_newline()
        return PrintNode(expr)

    def parse_assignment(self):
        # TODO 2: ASSIGNMENT  ->  nama = ekspresi
        tok = self.next_token()
        if tok is None or tok[0] != 'IDENTIFIER':
            self.raise_error("Diharapkan identifier")
        name = tok[1]

        tok = self.next_token()
        if tok != ('OPERATOR', '='):
            self.raise_error("Diharapkan '=' setelah identifier")

        expr = self.parse_expression()
        if expr is None:
            self.raise_error("Diharapkan ekspresi setelah '='")

        self.expect_newline()
        return AssignNode(name, expr)

    def parse_if(self):
        condition = self.parse_expression()

        if condition is None:
            self.raise_error("Diharapkan kondisi setelah 'jika'")

        tok = self.next_token()
        if tok != ('SYMBOL', ':'):
            self.raise_error("Diharapkan ':' setelah kondisi jika")

        self.expect_newline()
        if_block = self.parse_block()  # baca blok if

        tok = self.next_token()
        elif_blocks = []

        while tok == ('KEYWORD', 'ataujika'):
            elif_condition = self.parse_expression()

            if elif_condition is None:
                self.raise_error("Diharapkan kondisi setelah 'ataujika'")
            elif_condition.line = self.lexer.line_nr

            tok = self.next_token()
            if tok != ('SYMBOL', ':'):
                self.raise_error("Diharapkan ':' setelah kondisi ataujika")

            self.expect_newline()
            elif_block = self.parse_block()
            elif_blocks.append((elif_condition, elif_block))

            tok = self.next_token()

        else_block = None

        if tok == ('KEYWORD', 'selain'):
            tok = self.next_token()

            if tok != ('SYMBOL', ':'):
                self.raise_error("Diharapkan ':' setelah 'selain'")

            self.expect_newline()
            else_block = self.parse_block()
            tok = self.next_token()

        if tok != ('KEYWORD', 'akhir'):
            self.raise_error("Diharapkan 'akhir' untuk menutup blok 'jika'")

        self.expect_newline()

        return IfNode(condition, if_block, elif_blocks, else_block)

    def parse_block(self):
        block = []

        while True:
            tok = self.next_token()

            if tok is None:
                self.raise_error("Blok belum ditutup dengan 'akhir'")

            if tok in [('KEYWORD', 'ataujika'), ('KEYWORD', 'selain'), ('KEYWORD', 'akhir')]:
                self.return_token(tok)
                return block

            if tok[0] == 'NEWLINE':
                continue

            self.return_token(tok)
            stmt = self.parse_statement()

            if stmt is not None:
                block.append(stmt)

    # Bentuknya = selama <kondisi> : <blok statement> akhir
    def parse_while(self):
        # TODO 3: KONDISI
        condition = self.parse_expression()
        if condition is None:
            self.raise_error("Diharapkan kondisi setelah 'selama'")

        # TODO 4: TITIK DUA
        tok = self.next_token()
        if tok != ('SYMBOL', ':'):
            self.raise_error("Diharapkan ':' setelah kondisi selama")

        # TODO 5: ISI BLOK
        self.expect_newline()
        block = self.parse_block()

        # TODO 6: PENUTUP 'akhir'
        tok = self.next_token()
        if tok != ('KEYWORD', 'akhir'):
            self.raise_error("Diharapkan 'akhir' untuk menutup blok 'selama'")
        self.expect_newline()

        # TODO 7: BENTUK AST
        return WhileNode(condition, block)

    def parse_for(self):
        # Ambil variabel perulangan
        tok = self.next_token()

        if tok is None or tok[0] != 'IDENTIFIER':
            self.raise_error("Diharapkan nama variabel setelah 'untuk'")

        variable = tok[1]

        # Kata 'dari'
        tok = self.next_token()

        if tok != ('KEYWORD', 'dari'):
            self.raise_error("Diharapkan 'dari' setelah nama variabel")

        # Nilai awal
        start = self.parse_expression()

        if start is None:
            self.raise_error("Diharapkan nilai awal setelah 'dari'")

        # Kata 'sampai'
        tok = self.next_token()

        if tok != ('KEYWORD', 'sampai'):
            self.raise_error("Diharapkan 'sampai' setelah nilai awal")

        # Nilai akhir
        end = self.parse_expression()

        if end is None:
            self.raise_error("Diharapkan nilai akhir setelah 'sampai'")

        # Titik dua
        tok = self.next_token()

        if tok != ('SYMBOL', ':'):
            self.raise_error("Diharapkan ':' setelah nilai akhir")

        self.expect_newline()

        # Isi blok
        block = self.parse_block()

        # Penutup 'akhir'
        tok = self.next_token()

        if tok != ('KEYWORD', 'akhir'):
            self.raise_error("Diharapkan 'akhir' untuk menutup blok 'untuk'")

        self.expect_newline()

        return ForNode(variable, start, end, block)

    def parse_expression(self):
        left = self.parse_term()

        if left is None:
            return None

        # + dan -
        while True:
            tok = self.next_token()

            if tok and tok[0] == 'OPERATOR' and tok[1] in ('+', '-'):
                op = tok[1]
                right = self.parse_term()

                if right is None:
                    self.raise_error("Diharapkan ekspresi setelah operator")

                left = BinOpNode(left, op, right)
            else:
                self.return_token(tok)
                break

        # Operator perbandingan
        tok = self.next_token()

        if tok and tok[0] == 'OPERATOR' and tok[1] in ('==', '!=', '<', '>', '<=', '>='):
            op = tok[1]
            right = self.parse_expression()

            if right is None:
                self.raise_error("Diharapkan ekspresi setelah operator perbandingan")

            left = BinOpNode(left, op, right)
        else:
            self.return_token(tok)

        return left

    def parse_term(self):
        left = self.parse_factor()

        if left is None:
            return None

        # TODO 8: OPERATOR PERKALIAN DAN PEMBAGIAN
        while True:
            tok = self.next_token()

            if tok and tok[0] == 'OPERATOR' and tok[1] in ('*', '/'):
                op = tok[1]
                right = self.parse_factor()

                if right is None:
                    self.raise_error("Diharapkan ekspresi setelah operator")

                left = BinOpNode(left, op, right)
            else:
                self.return_token(tok)
                break

        return left

    def parse_factor(self):
        tok = self.next_token()

        if tok is None:
            return None

        # Contoh yang sudah diberikan: angka
        if tok[0] == 'NUMBER':
            return NumberNode(tok[1])

        # TODO 9: LENGKAPI FAKTOR
        if tok == ('OPERATOR', '-'):
            operand = self.parse_factor()
            if operand is None:
                self.raise_error("Diharapkan ekspresi setelah '-'")
            return UnaryOpNode('-', operand)

        if tok[0] == 'STRING':
            return StringNode(tok[1])

        if tok[0] == 'IDENTIFIER':
            return VarNode(tok[1])

        if tok == ('SYMBOL', '('):
            expr = self.parse_expression()
            if expr is None:
                self.raise_error("Diharapkan ekspresi setelah '('")
            tok = self.next_token()
            if tok != ('SYMBOL', ')'):
                self.raise_error("Diharapkan ')'")
            return expr

        self.return_token(tok)
        return None

    def expect_newline(self):
        tok = self.next_token()

        if tok is None:
            return

        if tok[0] != 'NEWLINE':
            self.raise_error(
                f"Diharapkan akhir baris, tetapi ditemukan {tok}"
            )


def print_ast(node, indent=0):
    pad = "  " * indent

    if isinstance(node, list):
        print(f"{pad}[Program/Block]")
        for item in node:
            print_ast(item, indent + 1)
        return

    if isinstance(node, tuple):
        print(f"{pad}(ataujika)")
        print(f"{pad}  condition:")
        print_ast(node[0], indent + 2)
        print(f"{pad}  block:")
        print_ast(node[1], indent + 2)
        return

    if isinstance(node, (
        NumberNode, StringNode, VarNode, BinOpNode, UnaryOpNode,
        AssignNode, PrintNode, IfNode, WhileNode, ForNode
    )):
        print(f"{pad}{node.__class__.__name__}")

        for key, value in vars(node).items():
            if key == 'line':
                continue
            print(f"{pad}  {key}:")
            print_ast(value, indent + 2)
        return

    print(f"{pad}{repr(node)}")