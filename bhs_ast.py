# =============================================================
# AST NODE CLASSES
# =============================================================

class ASTNode:
    line = None


class NumberNode(ASTNode):
    def __init__(self, value):
        self.value = value
# Unary
class UnaryOpNode(ASTNode):
    def __init__(self, op, operand):
        self.op = op
        self.operand = operand

class StringNode(ASTNode):
    def __init__(self, value):
        self.value = value

class VarNode(ASTNode):
    def __init__(self, name):
        self.name = name

class BinOpNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class AssignNode(ASTNode):
    def __init__(self, name, expr):
        self.name = name
        self.expr = expr

class PrintNode(ASTNode):
    def __init__(self, expr):
        self.expr = expr

class IfNode(ASTNode):
    def __init__(self, condition, if_block, elif_blocks=None, else_block=None):
        self.condition = condition
        self.if_block = if_block
        self.elif_blocks = elif_blocks or [] 
        self.else_block = else_block
        
class WhileNode(ASTNode):
    def __init__(self, condition, block):
        self.condition = condition
        self.block = block
        
class ForNode(ASTNode):
    def __init__(self, variable, start, end, block):
        self.variable = variable
        self.start = start
        self.end = end
        self.block = block      
