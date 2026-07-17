import os
from google import genai
from google.genai import errors as genai_errors
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# Fail LOUD and IMMEDIATELY at startup if the key is missing - same
# reasoning as before: better to know before the server finishes
# starting than have every request crash later with a confusing error.
if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Add it to your .env file: "
        "GEMINI_API_KEY=your_key_here"
    )

client = genai.Client(api_key=api_key)
MODEL_NAME = "gemini-2.5-flash"


class LLMServiceError(Exception):
    """
    Wraps any Gemini API failure into one consistent shape (a status
    code + a clean user-facing message), instead of letting raw SDK
    exceptions leak all the way up to the HTTP response.
    """
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


def _generate(prompt: str) -> str:
    """
    Every single call to Gemini in this file goes through here - so
    error handling only has to be written once, not duplicated across
    ask_gemini, ask_repository, generate_tests, generate_documentation,
    and explain_bug separately.
    """
    try:
        response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
        return response.text

    except genai_errors.APIError as e:
        # The new google-genai SDK exposes the real HTTP status code
        # directly on the exception (e.code) - one catch block, branch
        # on the code, instead of needing to know each specific
        # exception subclass the way the old SDK required.
        if e.code == 401:
            raise LLMServiceError(
                status_code=401,
                detail="GEMINI_API_KEY is invalid or has been revoked. Check your .env file."
            )
        elif e.code == 403:
            raise LLMServiceError(
                status_code=403,
                detail="Gemini API key is valid but doesn't have permission for this request."
            )
        elif e.code == 429:
            raise LLMServiceError(
                status_code=429,
                detail="Gemini API quota exceeded. Wait a bit and try again, or check your usage limits."
            )
        elif e.code == 400:
            raise LLMServiceError(
                status_code=400,
                detail=f"Gemini rejected this request as invalid: {e.message}"
            )
        else:
            raise LLMServiceError(
                status_code=503,
                detail=f"Gemini API request failed: {e.message}"
            )

    except Exception as e:
        # Catch-all for anything unexpected (network issues, etc.)
        raise LLMServiceError(
            status_code=503,
            detail=f"Gemini API request failed unexpectedly: {str(e)}"
        )


def ask_gemini(question):
    return _generate(question)


def ask_repository(question, chunks):

    context_blocks = []
    for chunk in chunks:
        meta = chunk["metadata"]
        label = f"[{meta['file']} : lines {meta['start_line']}-{meta['end_line']}]"
        context_blocks.append(f"{label}\n{chunk['content']}")

    context = "\n\n---\n\n".join(context_blocks)

    prompt = f"""
You are an expert software engineer answering questions about a specific codebase.

Rules:
- Answer ONLY using the repository context below. Never invent file names, line numbers, or code not present in the context.
- Be SPECIFIC, not generic. Reference actual function names, class names, and variable names that appear in the context - do not write a vague high-level summary if the question asks about something concrete.
- Do not pad the answer with generic statements like "this project uses standard development practices" unless the question is genuinely asking for a broad overview.
- Match answer length to the question type:
  - "Where is X" -> 1-2 sentences, name the exact function/file.
  - "Explain how X works" -> 3-5 sentences walking through the actual logic, using real names from the context.
  - "Find all X" -> a short list, minimal prose, one line per match.
  - "Summarize the project" -> only then is a broader overview appropriate.
- Do not repeat full files. Reference only what's relevant.
- If the context does not contain the answer, respond exactly:
  "I couldn't find that information in the indexed repository."

Repository Context:
{context}

Question:
{question}

Answer:
"""
    return _generate(prompt)


def generate_documentation(file_path, code_content):
    prompt = f"""
You are an expert software engineer writing documentation for a codebase.

Write clear, structured Markdown documentation for the file below. Include:
- A one-paragraph summary of what this file is responsible for
- A list of each function/class defined, with: its purpose, parameters (with types if inferable), and what it returns
- Any notable dependencies this file relies on (imports that matter to understanding it)
- Anything a new developer should know before modifying this file (edge cases, assumptions, side effects)

Base the documentation ONLY on the actual code shown below - do not invent behavior,
parameters, or functions that are not present in the code.

File: {file_path}

Code:
{code_content}

Documentation:
"""
    return _generate(prompt)


def generate_tests(file_path, code_content, style_example=None):
    if style_example:
        style_section = f"""
For style and conventions (testing framework, naming, fixture patterns),
follow the example test file below from this same project:

Example test file ({style_example['file']}):
{style_example['content']}
"""
    else:
        style_section = "No existing test file was found in this repo - default to pytest conventions."

    prompt = f"""
You are an expert software engineer writing unit tests for the code below.

Rules:
- Write tests ONLY for functions/classes that actually appear in the code below - never invent functions that aren't present.
- Cover the normal case, at least one edge case, and error handling if the function can raise exceptions.
- Use mocks/stubs for external dependencies (database calls, network requests, file I/O) rather than requiring real infrastructure to run the tests.
- Output ONLY valid, runnable test code - no prose explanation before or after.

{style_section}

File being tested: {file_path}

Code:
{code_content}

Tests:
"""
    return _generate(prompt)


def explain_bug(error_message, chunks):
    context_blocks = []
    for chunk in chunks:
        meta = chunk["metadata"]
        label = f"[{meta['file']} : lines {meta['start_line']}-{meta['end_line']}]"
        context_blocks.append(f"{label}\n{chunk['content']}")

    context = "\n\n---\n\n".join(context_blocks)

    prompt = f"""
You are an expert software engineer helping debug an error in this codebase.

Structure your answer in two clearly separated parts:

## Likely Cause
Explain what in the code below is likely causing this error. Reference actual
function/file names from the context. If the context doesn't contain enough
information to diagnose it confidently, say so plainly rather than guessing.

## Suggested Fix
Propose a specific fix, referencing the exact function/file that needs to
change. If you're not confident in the fix, say what additional information
would help (e.g. "seeing the full stack trace" or "seeing how this function
is called elsewhere").

Do not invent code or files that aren't shown in the context below.

Repository Context:
{context}

Error / Bug Description:
{error_message}

Diagnosis:
"""
    return _generate(prompt)
