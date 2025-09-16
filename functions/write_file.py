import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The current directory to get file from",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative path to the file",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write in the file",
            ),
        },
    ),
)


def write_file(working_directory: str, file_path: str, content: str) -> str:
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(abs_working_dir, file_path))

    # Prevent path traversal outside working dir
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    # Ensure parent directory exists
    parent_dir = os.path.dirname(abs_file_path)
    try:
        os.makedirs(parent_dir, exist_ok=True)
    except Exception as e:
        return f"Error creating directories for {file_path}: {e}"

    # Disallow writing to a path that is actually a directory
    if os.path.isdir(abs_file_path):
        return f'Error: "{file_path}" is a directory, not a file'

    try:
        with open(abs_file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return (
            f'Successfully wrote to "{file_path}" '
            f"({len(content)} characters written)"
        )
    except FileNotFoundError as e:
        # Shouldn't occur after makedirs, but handle explicitly
        return f'Error: File or directory not found for "{file_path}": {e}'
    except PermissionError as e:
        return f'Error: Permission denied for "{file_path}": {e}'
    except IsADirectoryError as e:
        return f'Error: "{file_path}" refers to a directory: {e}'
    except OSError as e:
        return f'Error writing to "{file_path}": {e}'
