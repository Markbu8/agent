import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_directory_abs,file_path))
        valid_target_dir = os.path.commonpath([working_directory_abs, target_path]) == working_directory_abs

        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not target_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_path]
        
        if args:
            command.extend(args)
        outputstr = ""
        process = subprocess.run(command, cwd=working_directory_abs, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        
        if process.returncode != 0:
            outputstr += f"Process exited with code {process.returncode}\n"
        if not process.stdout and not process.stderr:
            outputstr +="No output produced\n"
        else:
            if process.stdout:
                outputstr += f"STDOUT:\n{process.stdout}"
            if process.stderr:
                outputstr += f"STDERR:\n{process.stderr}"
        return outputstr
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a specified Python file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="file path to run a Python file from, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="command-line arguments to pass to the file",
            ),
        },
        required=["file_path"]
    ),
)