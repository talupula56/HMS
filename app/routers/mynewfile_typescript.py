from fastapi import APIRouter, HTTPException, Body
from enum import Enum
import tempfile, os, subprocess, shutil

router = APIRouter()

# Enum for Swagger dropdown (only TypeScript)
class Languages(str, Enum):
    typescript = "typescript"

@router.post("/compile_typescript")
async def compile_typescript_endpoint(
    language: Languages,
    inputs: str | None = None,
    code: str = Body(..., media_type='text/plain')
):
    """
    Compile and run TypeScript code sent as plain text in the request body.

    - **language**: Must be `typescript`
    - **inputs**: Optional input string passed to the compiled program
    - **code**: TypeScript source code as plain text
    """

    # ✅ Fix escaped characters from Swagger
    if inputs is not None:
        inputs = inputs.replace("\\n", "\n")
    if code:
        code = code.replace("\\n", "\n").replace("\\\"", "\"")

    # ✅ Validate code
    if not code.strip():
        raise HTTPException(status_code=400, detail="No TypeScript code provided")

    temp_dir = tempfile.mkdtemp()
    ts_file = os.path.join(temp_dir, "main.ts")
    js_file = os.path.join(temp_dir, "main.js")

    try:
        # ✅ Save TS code
        with open(ts_file, "w", encoding="utf-8") as f:
            f.write(code)

        # ✅ Compile TypeScript to JavaScript
        compile_proc = subprocess.run(
            ["tsc", ts_file, "--target", "es6", "--outFile", js_file],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        if compile_proc.returncode != 0:
            # Capture both stdout and stderr for full error context
            error_message = (compile_proc.stdout + "\n" + compile_proc.stderr).strip()
            return {
                "status": "error",
                "stage": "compilation",
                "message": error_message if error_message else "TypeScript compilation failed."
            }

        # ✅ Run compiled JS with Node.js
        run_proc = subprocess.run(
            ["node", js_file],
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
