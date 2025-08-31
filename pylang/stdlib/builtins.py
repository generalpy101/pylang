from stdlib.clock import ClockCallable
from stdlib.file import register_file_builtins
from typing import List

from interpreter.callable import Callable

class LenCallable(Callable):
    def call(self, interpreter, arguments: List[object]):
        if len(arguments) != 1:
            from utils.errors import InterpreterRuntimeError
            raise InterpreterRuntimeError(None, f"Expected 1 argument but got {len(arguments)}.")
            
        obj = arguments[0]
        if isinstance(obj, str):
            return len(obj)
        elif isinstance(obj, list):
            return len(obj)
        else:
            from utils.errors import InterpreterRuntimeError
            raise InterpreterRuntimeError(None, f"Cannot get length of {type(obj).__name__}.")
    
    def arity(self):
        return 1
    
    def __str__(self):
        return "<native fn>len"

def register_builtins(interpreter):
    """Register basic built-in functions"""
    interpreter.globals.define("clock", ClockCallable())
    interpreter.globals.define("len", LenCallable())
    
    # Register file builtins
    register_file_builtins(interpreter)
