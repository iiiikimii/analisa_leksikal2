# =============================================================
# BAHASAKU - PROGRAM UTAMA
# =============================================================

import sys

from bhs_lexer import Lexer
from bhs_parser import Parser, print_ast


class bahasaKu:
    def __init__(self, code):
        self.code = code
 
    def run(self):
            
        # =========================================================
        # 1. ANALISIS LEKSIKAL
        # =========================================================
        print("=" * 60)
        print("TAHAP 1: ANALISIS LEKSIKAL")
        print("=" * 60)

        lexer = Lexer(self.code)

        try:
            for token in lexer.token_feed:
                print(token)
        except ValueError as e:
            print(f"Lexical Error: {e}")
            return

        # =========================================================
        # 2. ANALISIS SINTAKSIS + AST
        # =========================================================
        
        print()
        print("=" * 60)
        print("TAHAP 2: ANALISIS SINTAKSIS / PARSING")
        print("=" * 60)

        lexer.reset_tokenizer()
        parser = Parser(lexer)

        try:
            ast_tree = parser.parse_program()
            print("Parsing berhasil.")
        except ValueError as e:
            print(f"Parsing gagal: {e}")
            return

        print()
        print("=" * 60)
        print("ABSTRACT SYNTAX TREE (AST)")
        print("=" * 60)
        print_ast(ast_tree)
        


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python bahasaku.py <file.bhs>")
        sys.exit(1)

    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        program_code = f.read()

    program = bahasaKu()
    


