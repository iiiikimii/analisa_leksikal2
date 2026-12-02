# =============================================================
# ANALISIS SEMANTIK
# =============================================================

from bhs_ast import (
    NumberNode, UnaryOpNode, StringNode, VarNode, BinOpNode,
    AssignNode, PrintNode, IfNode, WhileNode, ForNode
)


class SemanticAnalyzer:
    def __init__(self):
        self.vars = {}

    def raise_error(self, line_nr, msg):
        raise ValueError(f"Baris {line_nr}: {msg}")

    def check_bool(self, cond, line_nr, keyword):
        line_nr = getattr(cond, 'line', None) or line_nr
        tipe = self.get_node_type(cond)
        if tipe not in ('bool', 'unknown'):
            self.raise_error(
                line_nr,
                f"Kondisi '{keyword}' harus bernilai boolean, bukan {tipe}"
            )

    def check_reassign(self, name, tipe, line_nr):
        lama = self.vars.get(name)
        if lama is not None and lama != tipe and 'unknown' not in (lama, tipe):
            self.raise_error(
                line_nr,
                f"Variabel '{name}' bertipe {lama}, "
                f"tidak boleh diassign nilai bertipe {tipe}"
            )

    def check(self, node, line_nr=0):
        line_nr = getattr(node, 'line', None) or line_nr      
        if isinstance(node, list):
            for item in node:
                self.check(item, line_nr)
            return

        if isinstance(node, AssignNode):
            self.check(node.expr, line_nr)
            self.check_reassign(
                node.name, self.get_node_type(node.expr), line_nr
            )
            self.vars[node.name] = self.get_node_type(node.expr)
            return

        if isinstance(node, VarNode):
            if node.name not in self.vars:
                self.raise_error(
                    line_nr,
                    f"Variabel '{node.name}' digunakan sebelum diassign"
                )
            return

        if isinstance(node, PrintNode):
            self.check(node.expr, line_nr)
            return

        if isinstance(node, BinOpNode):
            self.check(node.left, line_nr)
            self.check(node.right, line_nr)

            l_type = self.get_node_type(node.left)
            r_type = self.get_node_type(node.right)

            if node.op in ['+', '-', '*', '/']:
                if (
                    (l_type == 'string' or r_type == 'string')
                    and node.op != '+'
                ):
                    self.raise_error(
                        line_nr,
                        f"Operator '{node.op}' tidak boleh untuk string"
                    )

                if node.op == '+':
                    if (
                        (l_type == 'string' and r_type in ('number', 'bool'))
                        or
                        (r_type == 'string' and l_type in ('number', 'bool'))
                    ):
                        self.raise_error(
                            line_nr,
                            "Operator '+' tidak boleh menggabungkan "
                            "string dengan number atau bool"
                        )
            if node.op in ['==', '!=', '<', '>', '<=', '>=']:
                if l_type != r_type and 'unknown' not in (l_type, r_type):
                    self.raise_error(
                        line_nr,
                        f"Operator '{node.op}' tidak boleh membandingkan "
                        "tipe yang berbeda"
                    )
            return

        if isinstance(node, UnaryOpNode):
            self.check(node.operand, line_nr)

            if self.get_node_type(node.operand) == 'string':
                self.raise_error(
                    line_nr,
                    f"Operator '{node.op}' tidak boleh untuk string"
                )
            return

        if isinstance(node, IfNode):
            self.check(node.condition, line_nr)
            self.check_bool(node.condition, line_nr, 'jika')

            for stmt in node.if_block:
                self.check(stmt, line_nr)

            for condition, block in node.elif_blocks:
                self.check(condition, line_nr)
                self.check_bool(condition, line_nr, 'ataujika')
                for stmt in block:
                    self.check(stmt, line_nr)

            if node.else_block:
                for stmt in node.else_block:
                    self.check(stmt, line_nr)
            return

        if isinstance(node, WhileNode):
            self.check(node.condition, line_nr)
            self.check_bool(node.condition, line_nr, 'selama')

            for stmt in node.block:
                self.check(stmt, line_nr)

            return

        if isinstance(node, ForNode):
            # TODO 1: PERIKSA NILAI AWAL DAN NILAI AKHIR
            # Periksa node.start dan node.end secara semantik dengan
            # self.check(..., line_nr), supaya variabel yang belum diassign
            # di dalam ekspresi ikut terdeteksi.
            self.check(node.start, line_nr)
            self.check(node.end, line_nr)

            # TODO 2: PERIKSA TIPE
            # Ambil tipe node.start dan node.end dengan self.get_node_type().
            # Jika salah satunya bukan 'number':
            #     self.raise_error(line_nr, "Nilai awal dan akhir 'untuk' harus berupa number")
            start_type = self.get_node_type(node.start)
            end_type = self.get_node_type(node.end)
            if start_type != 'number' or end_type != 'number':
                self.raise_error(
                    line_nr,
                    "Nilai awal dan akhir 'untuk' harus berupa number"
                )

            # TODO 3: VARIABEL PERULANGAN
            # Variabel perulangan otomatis bertipe 'number'.
            #   a. Periksa dengan self.check_reassign(node.variable, 'number', line_nr)
            #   b. Simpan ke tabel simbol: self.vars[node.variable] = 'number'
            # Pertanyaan: kenapa langkah b harus dilakukan sebelum memeriksa isi blok?
            self.check_reassign(node.variable, 'number', line_nr)
            self.vars[node.variable] = 'number'

            # TODO 4: ISI BLOK
            # Periksa setiap statement di node.block dengan self.check(stmt, line_nr).
            # Setelah itu: return
            for stmt in node.block:
                self.check(stmt, line_nr)
            return

    def get_node_type(self, node):
        if isinstance(node, NumberNode):
            return 'number'

        if isinstance(node, StringNode):
            return 'string'

        if isinstance(node, VarNode):
            return self.vars.get(node.name, 'unknown')

        if isinstance(node, UnaryOpNode):
            if self.get_node_type(node.operand) == 'number':
                return 'number'
            return 'unknown'

        if isinstance(node, BinOpNode):
            l_type = self.get_node_type(node.left)
            r_type = self.get_node_type(node.right)

            if node.op in ['+', '-', '*', '/']:
                if l_type == 'number' and r_type == 'number':
                    return 'number'

                if node.op == '+' and l_type == 'string' and r_type == 'string':
                    return 'string'

                return 'unknown'

            if node.op in ['==', '!=', '<', '>', '<=', '>=']:
                return 'bool'          

            return 'unknown'
        return 'unknown'
    
    #Setiap instruksi maksimal punya 3 alamat (hasil, operand kiri, operand kanan)
    def generate_ir(self, node, ir, temp_count, label_count):
        if isinstance(node, NumberNode):
            return str(node.value)

        if isinstance(node, StringNode):
            return f'"{node.value}"'

        if isinstance(node, VarNode):
            return node.name

        if isinstance(node, BinOpNode):
            left = self.generate_ir(node.left, ir, temp_count, label_count)
            right = self.generate_ir(node.right, ir, temp_count, label_count)

            temp = f"t{temp_count[0]}"
            temp_count[0] += 1

            ir.append(f"{temp} = {left} {node.op} {right}")
            return temp

        if isinstance(node, UnaryOpNode):
            operand = self.generate_ir(node.operand, ir, temp_count, label_count)

            temp = f"t{temp_count[0]}"
            temp_count[0] += 1

            ir.append(f"{temp} = {node.op}{operand}")
            return temp

        if isinstance(node, AssignNode):
            value = self.generate_ir(node.expr, ir, temp_count, label_count)
            ir.append(f"{node.name} = {value}")
            return

        if isinstance(node, PrintNode):
            value = self.generate_ir(node.expr, ir, temp_count, label_count)
            ir.append(f"PRINT {value}")
            return

        if isinstance(node, IfNode):
            cond = self.generate_ir(node.condition, ir, temp_count, label_count)

            label_else = f"L{label_count[0]}"
            label_end = f"L{label_count[0] + 1}"
            label_count[0] += 2

            ir.append(f"IF_FALSE {cond} GOTO {label_else}")

            for stmt in node.if_block:
                self.generate_ir(stmt, ir, temp_count, label_count)

            ir.append(f"GOTO {label_end}")
            ir.append(f"{label_else}:")

            for cond_node, block in node.elif_blocks:
                cond_val = self.generate_ir(
                    cond_node, ir, temp_count, label_count
                )

                next_label = f"L{label_count[0]}"
                label_count[0] += 1

                ir.append(f"IF_FALSE {cond_val} GOTO {next_label}")

                for stmt in block:
                    self.generate_ir(stmt, ir, temp_count, label_count)

                ir.append(f"GOTO {label_end}")
                ir.append(f"{next_label}:")

            if node.else_block:
                for stmt in node.else_block:
                    self.generate_ir(stmt, ir, temp_count, label_count)

            ir.append(f"{label_end}:")
            return

        if isinstance(node, WhileNode):
            label_start = f"L{label_count[0]}"
            label_end = f"L{label_count[0] + 1}"
            label_count[0] += 2

            ir.append(f"{label_start}:")

            cond = self.generate_ir(node.condition, ir, temp_count, label_count)

            ir.append(f"IF_FALSE {cond} GOTO {label_end}")

            for stmt in node.block:
                self.generate_ir(stmt, ir, temp_count, label_count)

            ir.append(f"GOTO {label_start}")
            ir.append(f"{label_end}:")
            return

        if isinstance(node, ForNode):
            # Pola yang sama dapat dilihat pada BinOpNode dan WhileNode di atas.
            # Urutan instruksi TAC harus persis seperti di bawah ini.

            # TODO 5: NILAI AWAL
            # Hasilkan IR untuk node.start dengan self.generate_ir(...), simpan
            # hasilnya ke variabel start_value. Lalu tambahkan instruksi:
            #     <variabel> = <start_value>        contoh: i = 1
            start_value = self.generate_ir(node.start, ir, temp_count, label_count)
            ir.append(f"{node.variable} = {start_value}")

            # TODO 6: NILAI AKHIR (DISIMPAN SATU KALI)
            # Hasilkan IR untuk node.end, simpan hasilnya ke variabel end_value.
            # Buat temp baru (t<temp_count[0]>), tambah temp_count[0], lalu tambahkan:
            #     <end_temp> = <end_value>          contoh: t0 = 3
            end_value = self.generate_ir(node.end, ir, temp_count, label_count)
            end_temp = f"t{temp_count[0]}"
            temp_count[0] += 1
            ir.append(f"{end_temp} = {end_value}")

            # TODO 7: LABEL AWAL DAN AKHIR
            # Buat label_start = L<label_count[0]> dan label_end = L<label_count[0] + 1>,
            # lalu tambah label_count[0] sebanyak 2. Tambahkan instruksi label awal:
            #     <label_start>:                    contoh: L0:
            label_start = f"L{label_count[0]}"
            label_end = f"L{label_count[0] + 1}"
            label_count[0] += 2
            ir.append(f"{label_start}:")

            # TODO 8: KONDISI PERULANGAN
            # Buat temp baru untuk cond_temp (tambah temp_count[0]), lalu tambahkan:
            #     <cond_temp> = <variabel> <= <end_temp>     contoh: t1 = i <= t0
            #     IF_FALSE <cond_temp> GOTO <label_end>      contoh: IF_FALSE t1 GOTO L1
            cond_temp = f"t{temp_count[0]}"
            temp_count[0] += 1
            ir.append(f"{cond_temp} = {node.variable} <= {end_temp}")
            ir.append(f"IF_FALSE {cond_temp} GOTO {label_end}")

            # TODO 9: ISI BLOK
            # Hasilkan IR untuk setiap statement di node.block.
            for stmt in node.block:
                self.generate_ir(stmt, ir, temp_count, label_count)

            # TODO 10: INCREMENT DAN KEMBALI KE AWAL
            # Buat temp baru untuk increment_temp (tambah temp_count[0]), lalu tambahkan:
            #     <increment_temp> = <variabel> + 1          contoh: t2 = i + 1
            #     <variabel> = <increment_temp>              contoh: i = t2
            #     GOTO <label_start>                         contoh: GOTO L0
            #     <label_end>:                               contoh: L1:
            increment_temp = f"t{temp_count[0]}"
            temp_count[0] += 1
            ir.append(f"{increment_temp} = {node.variable} + 1")
            ir.append(f"{node.variable} = {increment_temp}")
            ir.append(f"GOTO {label_start}")
            ir.append(f"{label_end}:")

            return
