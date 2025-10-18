from fastapi import APIRouter, HTTPException, Body
from enum import Enum
import tempfile, os, subprocess, shutil

router = APIRouter()

# Enum for Swagger dropdown (only C#)
class Languages(str, Enum):
    csharp = "csharp"

@router.post("/compile_csharp")
async def compile_csharp_endpoint(
    language: Languages,
    inputs: str | None = None,
    code: str = Body(..., media_type='text/plain')
):
    """
    Compile and run C# code sent as plain text in the request body.

    - **language**: Must be `csharp`
    - **inputs**: Optional input string passed to the compiled program
    - **code**: C# source code as plain text
    """

    # ✅ Fix escaped characters from Swagger
    if inputs is not None:
        inputs = inputs.replace("\\n", "\n")
    if code:
        code = code.replace("\\n", "\n").replace("\\\"", "\"")

    # ✅ Validate code content
    if not code.strip():
        raise HTTPException(status_code=400, detail="No C# code provided")

    temp_dir = tempfile.mkdtemp()
    code_path = os.path.join(temp_dir, "Program.cs")
    project_dir = temp_dir

    try:
        # ✅ Create minimal C# project
        subprocess.run(
            ["dotnet", "new", "console", "-n", "MyApp", "--force"],
            cwd=project_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # ✅ Overwrite Program.cs with user code
        app_dir = os.path.join(project_dir, "MyApp")
        code_path = os.path.join(app_dir, "Program.cs")
        with open(code_path, "w", encoding="utf-8") as f:
            f.write(code)

        # ✅ Build the project (capture all output)
        build_proc = subprocess.run(
            ["dotnet", "build", "--nologo", "-v", "minimal"],
            cwd=app_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # ✅ If compilation fails, return both stdout and stderr
        if build_proc.returncode != 0:
            error_message = (build_proc.stdout + "\n" + build_proc.stderr).strip()
            return {
                "status": "error",
                "stage": "compilation",
                "message": error_message if error_message else "Unknown compilation error"
            }

        # ✅ Find the compiled executable (DLL)
        dll_path = os.path.join(app_dir, "bin", "Debug", "net8.0", "MyApp.dll")

        # ✅ Run the compiled program
        run_proc = subprocess.run(
            ["dotnet", dll_path],
            input=inputs if inputs else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10
        )

        # ✅ Return program output and errors (if any)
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
        # ✅ Always delete temporary directory
        shutil.rmtree(temp_dir, ignore_errors=True)
