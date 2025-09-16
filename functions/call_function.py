import os
from google.genai import types
from .run_python_file import run_python_file
from .get_file_content import get_file_content
from .get_files_info import get_files_info
from .write_file import write_file


def call_function(function_call_part, verbose=False):
    if verbose is True:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    kwargs = dict(function_call_part.args or {})
    kwargs["working_directory"] = "./calculator"

    switch = {
        "get_file_content": get_file_content,
        "get_files_info": get_files_info,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }
    func = switch.get(function_call_part.name)
    if not func:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )
    result = func(**kwargs)
    if verbose:
        print(f"[debug] result type={type(result).__name__}, value={repr(result)}")

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    )
