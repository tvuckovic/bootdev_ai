import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a python file of a specified file path, constrained to the working directory. Additional arguments can be given.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the wanted python file, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Additional arguments to pass in a function. It is an optional argument."
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    
    if abs_file_path.split(".")[-1] != "py":
        return f'Error: "{file_path}" is not a Python file.'
    
    start_args = ["python3", abs_file_path]
    final_args = start_args + args

    try:
        run_file = subprocess.run(args=final_args, timeout=30, capture_output=True)
        if run_file.stdout == "b''":
            return "No output produced"
        if run_file.returncode != 0:
            return f"STDOUT: {run_file.stdout}, STDERR: {run_file.stderr} \nProcess exited with code {run_file.returncode}"
        else:
            return f"STDOUT: {run_file.stdout}, STDERR: {run_file.stderr}"
    except Exception as e:
        return f"Error: executing Python file: {e}"