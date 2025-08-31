import os
from typing import List, Dict, Optional, Any

from interpreter.callable import Callable
# Avoid circular import with interpreter
from interpreter.pylang_class import PylangClass
from interpreter.pylang_instance import PylangInstance
from lexer.tokens import Token
from utils.errors import InterpreterRuntimeError


class FileOpenCallable(Callable):
    """Built-in function to open a file and return a File instance"""
    
    def call(self, interpreter: Any, arguments: List[object]):
        filename = arguments[0]
        mode = arguments[1] if len(arguments) > 1 else "r"
        
        if not isinstance(filename, str):
            raise InterpreterRuntimeError(None, "Filename must be a string.")
        
        if not isinstance(mode, str) or mode not in ["r", "w", "a", "rb", "wb", "ab"]:
            raise InterpreterRuntimeError(None, "Mode must be one of: 'r', 'w', 'a', 'rb', 'wb', 'ab'")
        
        try:
            file_handle = open(filename, mode)
            return FileInstance(file_handle)
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error opening file: {str(e)}")
    
    def arity(self):
        return 1  # Requires at least a filename
    
    def __str__(self):
        return "<native fn>open"


class FileReadCallable(Callable):
    """Built-in function to read from a file"""
    
    def call(self, interpreter: Any, arguments: List[object]):
        filename = arguments[0]
        
        if not isinstance(filename, str):
            raise InterpreterRuntimeError(None, "Filename must be a string.")
        
        try:
            with open(filename, "r") as f:
                return f.read()
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error reading file: {str(e)}")
    
    def arity(self):
        return 1
    
    def __str__(self):
        return "<native fn>read_file"


class FileWriteCallable(Callable):
    """Built-in function to write to a file"""
    
    def call(self, interpreter: Any, arguments: List[object]):
        filename = arguments[0]
        content = arguments[1]
        mode = arguments[2] if len(arguments) > 2 else "w"
        
        if not isinstance(filename, str):
            raise InterpreterRuntimeError(None, "Filename must be a string.")
        
        if not isinstance(mode, str) or mode not in ["w", "a"]:
            raise InterpreterRuntimeError(None, "Mode must be either 'w' or 'a'")
        
        try:
            with open(filename, mode) as f:
                f.write(str(content))
                return None
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error writing to file: {str(e)}")
    
    def arity(self):
        return 2  # Requires filename and content
    
    def __str__(self):
        return "<native fn>write_file"


class FileExistsCallable(Callable):
    """Built-in function to check if a file exists"""
    
    def call(self, interpreter: Any, arguments: List[object]):
        path = arguments[0]
        
        if not isinstance(path, str):
            raise InterpreterRuntimeError(None, "Path must be a string.")
        
        return os.path.exists(path)
    
    def arity(self):
        return 1
    
    def __str__(self):
        return "<native fn>file_exists"


class FileIsDirectoryCallable(Callable):
    """Built-in function to check if a path is a directory"""
    
    def call(self, interpreter: Any, arguments: List[object]):
        path = arguments[0]
        
        if not isinstance(path, str):
            raise InterpreterRuntimeError(None, "Path must be a string.")
        
        return os.path.isdir(path)
    
    def arity(self):
        return 1
    
    def __str__(self):
        return "<native fn>is_directory"


class FileListDirCallable(Callable):
    """Built-in function to list contents of a directory"""
    
    def call(self, interpreter: Any, arguments: List[object]):
        path = arguments[0] if arguments else "."
        
        if not isinstance(path, str):
            raise InterpreterRuntimeError(None, "Path must be a string.")
        
        try:
            return os.listdir(path)
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error listing directory: {str(e)}")
    
    def arity(self):
        return 0  # Optional argument for path
    
    def __str__(self):
        return "<native fn>list_dir"


class FileInstance:
    """Wrapper for a Python file object"""
    
    def __init__(self, file_handle):
        self.file = file_handle
        self.closed = False
    
    def read(self, size=None):
        if self.closed:
            raise InterpreterRuntimeError(None, "File is closed")
        try:
            if size is not None:
                return self.file.read(size)
            return self.file.read()
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error reading from file: {str(e)}")
    
    def write(self, data):
        if self.closed:
            raise InterpreterRuntimeError(None, "File is closed")
        try:
            return self.file.write(str(data))
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error writing to file: {str(e)}")
    
    def close(self):
        if not self.closed:
            try:
                self.file.close()
                self.closed = True
            except Exception as e:
                raise InterpreterRuntimeError(None, f"Error closing file: {str(e)}")
    
    def readline(self):
        if self.closed:
            raise InterpreterRuntimeError(None, "File is closed")
        try:
            return self.file.readline()
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error reading line from file: {str(e)}")
    
    def readlines(self):
        if self.closed:
            raise InterpreterRuntimeError(None, "File is closed")
        try:
            return self.file.readlines()
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error reading lines from file: {str(e)}")


class FileReadMethod(Callable):
    def __init__(self):
        self.instance = None
    
    def call(self, interpreter: Any, arguments: List[object]):
        if self.instance:
            # Method called via instance.method()
            size = arguments[0] if arguments else None
            file_instance = self.instance.fields.get("_file_instance")
            if not file_instance:
                raise InterpreterRuntimeError(None, "File instance not initialized properly")
            return file_instance.read(size)
        else:
            # Static method call
            instance = arguments[0]
            size = arguments[1] if len(arguments) > 1 else None
            
            if not isinstance(instance, FileInstance):
                raise InterpreterRuntimeError(None, "Expected File instance as 'this' argument")
            
            return instance.read(size)
    
    def arity(self):
        return 0 if self.instance else 1  # 0 args when bound to instance, otherwise 'this' + optional size
    
    def __str__(self):
        return "<method read>"
        
    def bind(self, instance):
        """Bind this method to an instance"""
        bound = FileReadMethod()
        bound.instance = instance
        return bound


class FileWriteMethod(Callable):
    def __init__(self):
        self.instance = None
        
    def call(self, interpreter: Any, arguments: List[object]):
        if self.instance:
            # Method called via instance.method()
            if not arguments or len(arguments) < 1:
                raise InterpreterRuntimeError(None, "Expected data to write")
                
            data = arguments[0]
            file_instance = self.instance.fields.get("_file_instance")
            if not file_instance:
                raise InterpreterRuntimeError(None, "File instance not initialized properly")
            return file_instance.write(data)
        else:
            # Static method call
            instance = arguments[0]
            if len(arguments) < 2:
                raise InterpreterRuntimeError(None, "Expected data to write")
            data = arguments[1]
            
            if not isinstance(instance, FileInstance):
                raise InterpreterRuntimeError(None, "Expected File instance as 'this' argument")
            
            return instance.write(data)
    
    def arity(self):
        return 1 if self.instance else 2  # 1 arg (data) when bound to instance, otherwise 'this' + data
    
    def __str__(self):
        return "<method write>"
        
    def bind(self, instance):
        """Bind this method to an instance"""
        bound = FileWriteMethod()
        bound.instance = instance
        return bound


class FileCloseMethod(Callable):
    def __init__(self):
        self.instance = None
        
    def call(self, interpreter: Any, arguments: List[object]):
        if self.instance:
            # Method called via instance.method()
            file_instance = self.instance.fields.get("_file_instance")
            if not file_instance:
                raise InterpreterRuntimeError(None, "File instance not initialized properly")
            file_instance.close()
            return None
        else:
            # Static method call
            instance = arguments[0]
            
            if not isinstance(instance, FileInstance):
                raise InterpreterRuntimeError(None, "Expected File instance as 'this' argument")
            
            instance.close()
            return None
    
    def arity(self):
        return 0 if self.instance else 1  # 0 args when bound to instance, otherwise just 'this'
    
    def __str__(self):
        return "<method close>"
        
    def bind(self, instance):
        """Bind this method to an instance"""
        bound = FileCloseMethod()
        bound.instance = instance
        return bound


class FileReadLineMethod(Callable):
    def __init__(self):
        self.instance = None
        
    def call(self, interpreter: Any, arguments: List[object]):
        if self.instance:
            # Method called via instance.method()
            file_instance = self.instance.fields.get("_file_instance")
            if not file_instance:
                raise InterpreterRuntimeError(None, "File instance not initialized properly")
            return file_instance.readline()
        else:
            # Static method call
            instance = arguments[0]
            
            if not isinstance(instance, FileInstance):
                raise InterpreterRuntimeError(None, "Expected File instance as 'this' argument")
            
            return instance.readline()
    
    def arity(self):
        return 0 if self.instance else 1  # 0 args when bound to instance, otherwise just 'this'
    
    def __str__(self):
        return "<method readline>"
        
    def bind(self, instance):
        """Bind this method to an instance"""
        bound = FileReadLineMethod()
        bound.instance = instance
        return bound


class FileReadLinesMethod(Callable):
    def __init__(self):
        self.instance = None
        
    def call(self, interpreter: Any, arguments: List[object]):
        if self.instance:
            # Method called via instance.method()
            file_instance = self.instance.fields.get("_file_instance")
            if not file_instance:
                raise InterpreterRuntimeError(None, "File instance not initialized properly")
            return file_instance.readlines()
        else:
            # Static method call
            instance = arguments[0]
            
            if not isinstance(instance, FileInstance):
                raise InterpreterRuntimeError(None, "Expected File instance as 'this' argument")
            
            return instance.readlines()
    
    def arity(self):
        return 0 if self.instance else 1  # 0 args when bound to instance, otherwise just 'this'
    
    def __str__(self):
        return "<method readlines>"
        
    def bind(self, instance):
        """Bind this method to an instance"""
        bound = FileReadLinesMethod()
        bound.instance = instance
        return bound


class FileClass(PylangClass):
    """Class representing a File in pylang"""
    
    def __init__(self, interpreter: Any):
        methods = {
            "read": FileReadMethod(),
            "write": FileWriteMethod(),
            "close": FileCloseMethod(),
            "readline": FileReadLineMethod(),
            "readlines": FileReadLinesMethod(),
        }
        super().__init__("File", None, methods)
        self.interpreter = interpreter
    
    def call(self, interpreter: Any, arguments: List[object]):
        # The constructor will open a file
        if len(arguments) < 1 or len(arguments) > 2:
            raise InterpreterRuntimeError(None, "File constructor expects a filename and optional mode")
        
        filename = arguments[0]
        mode = arguments[1] if len(arguments) > 1 else "r"
        
        if not isinstance(filename, str):
            raise InterpreterRuntimeError(None, "Filename must be a string.")
        
        if not isinstance(mode, str) or mode not in ["r", "w", "a", "rb", "wb", "ab"]:
            raise InterpreterRuntimeError(None, "Mode must be one of: 'r', 'w', 'a', 'rb', 'wb', 'ab'")
        
        try:
            file_handle = open(filename, mode)
            instance = PylangInstance(self)
            instance.fields["_file_instance"] = FileInstance(file_handle)
            return instance
        except Exception as e:
            raise InterpreterRuntimeError(None, f"Error opening file: {str(e)}")
    
    def arity(self):
        # Variable arity, allows 1-2 arguments (filename and optional mode)
        return 2


# Helper function to register all file-related builtins
def register_file_builtins(interpreter):
    """
    Register all file-related builtins with the interpreter
    """
    interpreter.globals.define("open", FileOpenCallable())
    interpreter.globals.define("read_file", FileReadCallable())
    interpreter.globals.define("write_file", FileWriteCallable())
    interpreter.globals.define("file_exists", FileExistsCallable())
    interpreter.globals.define("is_directory", FileIsDirectoryCallable())
    interpreter.globals.define("list_dir", FileListDirCallable())
    interpreter.globals.define("File", FileClass(interpreter))
