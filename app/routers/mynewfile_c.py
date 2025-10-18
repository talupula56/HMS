# newfile.py
from fastapi import APIRouter, HTTPException, Body
from enum import Enum
import tempfile, os, subprocess, shutil

router = APIRouter()

# Enum for Swagger dropdown (only C)
class Languages(str, Enum):
    c = "c"

@router.post("/compile_c")
async def compile_c_endpoint(
    language: Languages,
    inputs: str | None = None,
    code: str = Body(..., media_type='text/plain')
):
    """
    Compile and run C code sent as plain text in the request body.

    - **language**: Must be `c`
    - **inputs**: Optional input string passed to the compiled program
    - **code**: C source code as plain text
    """

    # ✅ Handle escaped characters (Swagger UI bug fix)
    if inputs is not None:
        # Replace literal "\n" with actual newline
        inputs = inputs.replace("\\n", "\n")

    if code:
        # Replace escaped newlines and quotes
        code = code.replace("\\n", "\n").replace("\\\"", "\"")

    # ✅ Validate code content
    if not code.strip():
        raise HTTPException(status_code=400, detail="No C code provided")

    temp_dir = tempfile.mkdtemp()
    code_path = os.path.join(temp_dir, "main.c")
    output_file = os.path.join(temp_dir, "main")

    try:
        # ✅ Save code to file
        with open(code_path, "w") as f:
            f.write(code)

        # ✅ Compile C code
        compile_proc = subprocess.run(
            ["gcc", code_path, "-o", output_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        if compile_proc.returncode != 0:
            return {
                "status": "error",
                "stage": "compilation",
                "message": compile_proc.stderr
            }

        # ✅ Run compiled program with optional input
        run_proc = subprocess.run(
            [output_file],
            input=inputs if inputs else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10
        )

        return {
            "status": "success",
            "output": run_proc.stdout.strip(),
            "errors": run_proc.stderr.strip()
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "stage": "execution",
            "message": "Execution timed out!"
        }

    except Exception as e:
        return {
            "status": "error",
            "stage": "internal",
            "message": str(e)
        }

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
