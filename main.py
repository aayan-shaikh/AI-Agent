import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def main():
    user_prompt = sys.argv[1]
    system_prompt = """
        You are a helpful AI coding agent.

        When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

        - List files and directories
        - Read file contents
        - Execute Python files with optional arguments
        - Write or overwrite files

        All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
        """
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_write_file,
            schema_get_file_content,
            schema_run_python_file,
        ]
    )

    config = types.GenerateContentConfig(
        tools=[available_functions], system_instruction=system_prompt
    )
    i = 0
    while i < 20:
        try:
            res = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=config,
            )

            for candidate in res.candidates:
                messages.append(candidate.content)

            if "--verbose" in sys.argv:
                print(f"User prompt: {user_prompt}")
                print(
                    f"Prompt tokens: {res.usage_metadata.prompt_token_count}\nResponse tokens: {res.usage_metadata.candidates_token_count}"
                )
            if res.function_calls:
                for function in res.function_calls:
                    # call the function
                    function_call_result = call_function(
                        function, verbose="--verbose" in sys.argv
                    )

                    # Validate the shape
                    if (
                        not function_call_result.parts
                        or not function_call_result.parts[0].function_response
                        or not function_call_result.parts[0].function_response.response
                    ):
                        raise RuntimeError("Function call returned no response")

                    resp = function_call_result.parts[
                        0
                    ].function_response.response  # dict like {"result": "..."}
                    if "--verbose" in sys.argv:
                        print(f"-> {resp['result']}")

                    messages.append(
                        types.Content(
                            role="user",
                            parts=[
                                types.Part(
                                    function_response=types.FunctionResponse(
                                        name=function.name,
                                        response=resp,  # the dict
                                    )
                                )
                            ],
                        )
                    )
            i += 1
            had_calls = bool(res.function_calls)
            if (res.text is not None) and not had_calls:
                print(f"Final response: {res.text}")
                break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
