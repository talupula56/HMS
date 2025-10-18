#######################################################################################################################################
#######################################################################################################################################
#######################################################################################################################################
import subprocess
from fastapi import HTTPException, status
import os
import time
import asyncio
from app.dependences.fileConvert import string_to_file, remove_file
from fastapi import FastAPI
import platform
from dotenv import load_dotenv

app = FastAPI()

if platform.system() == "Windows":
    load_dotenv("Windows.env")
elif platform.system() == "Linux":
    load_dotenv("Linux.env")

###########################
## create function which can run python code
def execute_python_code(file_name, inputs=None, execution_timeout = None):
    """EXECUTE THE PYTHON CODE and RETURN THE PROCESS output/error"""
    try:
        ## prepare running
        ### python .exe file

        cmd = [os.getenv("PythonExePath"), file_name]
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        output, error = process.communicate(input=inputs, timeout=execution_timeout)
        return output, error
    
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Python execution timed out after 10 seconds"
        )
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CalledProcessError: {e}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"FileNotFoundError: {e}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {e}"
        )

async def execute_python_code_async(file_name, inputs=None, execution_timeout = None):
    return await asyncio.to_thread(execute_python_code, file_name, inputs, execution_timeout)

###########################
## create function which can run php code
def execute_php_code(file_name, inputs=None, execution_timeout = None):
    """EXECUTE THE PYTHON CODE and RETURN THE PROCESS output/error"""
    try:
        ## prepare running
        ### php .exe file
        cmd = [os.getenv("PhpExePath"), file_name]
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        output, error = process.communicate(input=inputs, timeout=execution_timeout)
        return output, error
    
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="php execution timed out after 10 seconds"
        )
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CalledProcessError: {e}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"FileNotFoundError: {e}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {e}"
        )

async def execute_php_code_async(file_name, inputs=None, execution_timeout = None):
    return await asyncio.to_thread(execute_php_code, file_name, inputs, execution_timeout)


###########################
## create function which can run NodeJs code
def execute_NodeJs_code(file_name, inputs=None, execution_timeout = None):
    """EXECUTE THE PYTHON CODE and RETURN THE PROCESS output/error"""
    try:
        ## prepare running
        ### php .exe file
        cmd = [os.getenv("NodeJsExePath"), file_name]
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        output, error = process.communicate(input=inputs, timeout=execution_timeout)
        return output, error
    
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="php execution timed out after 10 seconds"
        )
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CalledProcessError: {e}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"FileNotFoundError: {e}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {e}"
        )

async def execute_NodeJs_code_async(file_name, inputs=None, execution_timeout = None):
    return await asyncio.to_thread(execute_NodeJs_code, file_name, inputs, execution_timeout)


###########################
## create function which can run java code
def execute_java_code(file_name, inputs=None, execution_timeout = None):
    """EXECUTE THE JAVA CODE and RETURN THE PROCESS output/error"""
    try:
        # Compile java
        cmd = [os.getenv("JavacExePath"), file_name]
        compile_process = subprocess.run(cmd, capture_output=True, text=True)
        if compile_process.returncode != 0:
            return "", compile_process.stderr  # Return compilation error as error output

        # Prep for running
        java_class = os.path.splitext(os.path.basename(file_name))[0]
        cmd = [os.getenv("JavaExePath"), '-cp', os.path.dirname(file_name), java_class]
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        output, error = process.communicate(input=inputs, timeout=execution_timeout)
        
        return output, error

    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Java execution timed out after 10 seconds"
        )
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"CalledProcessError: {e}"
        )
    except FileNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"FileNotFoundError: {e}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {e}"
        )

async def execute_java_code_async(file_name, inputs=None, execution_timeout = None):
    return await asyncio.to_thread(execute_java_code, file_name, inputs, execution_timeout)

async def handler(language, inputs, code):
    try:
        folder_name, file_name = await string_to_file(code, language)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    try:
        start_time = time.time()
        if language == "python":
            result = await execute_python_code_async(file_name, inputs, execution_timeout=300)
        elif language == "php":
            result = await execute_php_code_async(file_name, inputs, execution_timeout=300)
        elif language == "NodeJs":
            result = await execute_NodeJs_code_async(file_name, inputs, execution_timeout=300)
        elif language == "java":
            result = await execute_java_code_async(file_name, inputs, execution_timeout=300)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported language: {language}"
            )
        execution_time = time.time() - start_time
        return result[0], result[1], execution_time
    finally:
        remove_file(folder_name)




        