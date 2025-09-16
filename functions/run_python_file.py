import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["working_directory", "file_path"],
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The current directory to get file from",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the file",
            ),
            "args": types.Schema(
                items=types.Schema(type=types.Type.STRING),
                type=types.Type.ARRAY,
                description="List of arguments want to send to the python file, Optional. If left blank no arguments will be sent to the file",
            ),
        },
    ),
)


def run_python_file(working_directory, file_path, args=[]):
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    abs_working_dir = os.path.abspath(working_directory)
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    if not abs_file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    try:
        completed_process = subprocess.run(
            ["uv", "run", f"{abs_file_path}", *args], timeout=30
        )

        if completed_process.stdout == "":
            return "No output produced"
        if completed_process.returncode != 0:
            return f"STDOUT: {completed_process.stdout}\nSTDERR: {completed_process.stderr}\nProcess exited with code {completed_process.returncode}"
        return (
            f"STDOUT: {completed_process.stdout}\nSTDERR: {completed_process.stderr}\n"
        )
    except Exception as e:
        return f"Error: executing Python file: {e}"
