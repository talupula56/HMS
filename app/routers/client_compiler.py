from fastapi import APIRouter, Body, HTTPException, status, Request, WebSocket, WebSocketDisconnect
from typing import Literal, List
from app.dependences.subprocessor import handler
from app.schemas.client_compiler import RunCompilerResult, RunCompilerResponse, RunTestCaseResponse, RunTestCaseResult, ViewQuestions, CodeEvalutionResponse, CodeEvalutionResult
from app.dependences.jsonHandeler import get_test_cases_by_id
from app.dependences.config import global_test_cases
from app.dependences.attemptValidator import validate_attempts
import tempfile
import os
import re
import subprocess
import pty
import asyncio
import threading
import time
import signal
import logging
import select
import shutil
import termios
import sys
import queue


router = APIRouter(prefix="/compiler")
# test_case_path = r"app\testCases\compilerQuestions.json"

logging.basicConfig(level=logging.INFO)

#################
## questions view
@router.get("/view-the-question", response_model=List[ViewQuestions], tags=["COMPILER"])
async def view_the_question():
    """view the qusetions"""
    return global_test_cases["compilerQuestions"]

languages = Literal['python', 'php', 'NodeJs', 'java']

################
## RUN BUTTON
@router.post("/run", response_model=RunCompilerResult, tags=["COMPILER"])
async def run_compiler(
    language: languages,
    inputs: str | None = None,
    code: str = Body(..., media_type='text/plain')
):
    """Run the compiler by taking inputs"""


    # Handle Swagger input parsing issue
    if inputs is not None:
        inputs = inputs.replace("\\n", "\n")

    # Handle Swagger input parsing issue
    if code:
        code = code.replace("\\n", "\n")
        code = code.replace("\\\"", "\"")

    # Capture the inputs and outputs
    output, error, execution_time = await handler(language=language, inputs=inputs, code=code)
    output, error = output.strip(), error.strip()

    print("*********OUTPUTS********")
    print(output)
    print("*********ERROR********")
    print(error)

    return RunCompilerResult(
        output=output,
        error=error,
        execution_time=execution_time
    )  


################
## RUN TEST CASES BUTTON
@router.post("/run-test-case", response_model=RunTestCaseResponse, tags=["COMPILER"])
async def run_test_case(
    request: Request,
    id: int,
    language: languages,
    user_inputs:str|None = None,
    code: str = Body(..., media_type='text/plain')
):
    """Run the test cases"""

    ## get host address
    host_address = request.client.host
    

    test_cases, sample_codes, sample_output = get_test_cases_by_id(id)
    print("******test_cases, sample_codes, sample_out*********")
    print(test_cases, "\n\n",sample_codes, "\n\n",sample_output)
    if not test_cases:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Question id : {id} invalid"
        )
    

    # Handle Swagger input parsing issue
    if code:
        code = code.replace("\\n", "\n")
        code = code.replace("\\\"", "\"")

    ## test case failed indicator
    failed_test_cases = False
    
    ## stotre test case result
    result = []

    ## if inputs from froent end i,e... before running test cases
    if user_inputs:
        user_inputs = user_inputs.replace("\\n", "\n")
        print("***********user_inputs*************")
        print(user_inputs)
        test_output, test_error, execution_time = await handler(language=language, inputs=user_inputs, code=code)
        test_output, test_error = test_output.strip(), test_error.strip()
        print("****test_output, test_error, execution_time***")
        print(test_output, "\n",test_error, "\n", execution_time)

        ## check the expected outputs and test outputs are same
        if test_output != sample_output:
            failed_test_cases = True

        ## add sample test case
        result += [RunTestCaseResult(
                actual_inputs= user_inputs,
                actual_outputs="Error" if test_error else test_output,
                expected_outputs=sample_output,
                execution_time=execution_time,
                success=True if test_output == sample_output else False

            ).__dict__]
    
    
    ## check if user_inputs not their i,e... run test cases
    if not user_inputs:
        
        for obj in test_cases:
            actual_inputs = obj.get('inputs')
            print("********TEST INPUTS**********")
            print(actual_inputs, type(actual_inputs))

            expected_outputs = obj.get('outputs')
            print("********TEST OUTPUTS**********")
            print(expected_outputs)

            print("********code********")
            print(code)

            ## capture the inputs and outputs
            output, error, execution_time = await handler(language=language, inputs=actual_inputs, code=code)
            output, error = output.strip(), error.strip()

            ## test case failed indicator
            if output != expected_outputs:
                failed_test_cases = True



            print("********SYSTEM OUTPUTS**********")
            print(output)

            print("********SYSTEM ERROR**********")
            print(error)

            result += [RunTestCaseResult(
                actual_inputs= actual_inputs,
                actual_outputs="Error" if error else output,
                expected_outputs=expected_outputs,
                execution_time=execution_time,
                success=True if output == expected_outputs else False

            ).__dict__]
        
    
    
    attempt_id = f"{host_address}_{id}_{language}"
    message = "congrates code success"
    if failed_test_cases:
        faied_attempt = validate_attempts(attempt_id=attempt_id, attempt_limit=2, status_code=0)
        print("**************FAILED ATTEMPT *****************")
        print(faied_attempt)
        if faied_attempt:
            message = sample_codes[language][f"hint{faied_attempt}"]
    else:
        validate_attempts(attempt_id=attempt_id, attempt_limit=2, status_code=1)


    return RunTestCaseResponse(
        message=message,
        test_case_result = result
    )



################
## RUN BUTTON AT QUESTIONS CHECKING
@router.post("/run-debuger", response_model=RunCompilerResponse, tags=["COMPILER"])
async def run_compiler(
    request: Request,
    language: languages,
    id:int,
    inputs: str | None = None,
    code: str = Body(..., media_type='text/plain')
):
    """Run the compiler by taking inputs"""

    ## get host address
    host_address = request.client.host

    # Handle Swagger input parsing issue
    if inputs is not None:
        inputs = inputs.replace("\\n", "\n")

    # Handle Swagger input parsing issue
    if code:
        code = code.replace("\\n", "\n")
        code = code.replace("\\\"", "\"")

    ## get required test cases, sample output, sample code
    test_cases, sample_codes, sample_output = get_test_cases_by_id(id)

    # Capture the inputs and outputs
    test_output, test_error, test_execution_time = await handler(language=language, inputs=inputs, code=code)
    test_output, test_error = test_output.strip(), test_error.strip()

    
    ## code logic test
    failed_test_cases = False
    result = []
    for obj in test_cases:
        actual_inputs = obj.get('inputs')
        print("********TEST INPUTS**********")
        print(actual_inputs, type(actual_inputs))

        expected_outputs = obj.get('outputs')
        print("********TEST OUTPUTS**********")
        print(expected_outputs)

        print("********code********")
        print(code)

        ## capture the inputs and outputs
        output, error, execution_time = await handler(language=language, inputs=actual_inputs, code=code)
        output, error = output.strip(), error.strip()

        ## test case failed indicator
        if expected_outputs not in output:
            failed_test_cases = True



        print("********SYSTEM OUTPUTS**********")
        print(output)

        print("********SYSTEM ERROR**********")
        print(error)

        result += [RunTestCaseResult(
            actual_inputs= actual_inputs,
            actual_outputs="Error" if error else output,
            expected_outputs=expected_outputs,
            execution_time=execution_time,
            success=True if output == expected_outputs else False

        ).__dict__]
    
    attempt_id = f"{host_address}_{id}_{language}"
    message = "congrates on debugger, code executed successfully.\nNote:\nmake sure while running test cases each output match with expected output"
    if test_error:
        message = "Check error in your code"
    elif failed_test_cases:
        faied_attempt = validate_attempts(attempt_id=attempt_id, attempt_limit=2, status_code=0)
        print("**************FAILED ATTEMPT *****************")
        print(faied_attempt)
        if faied_attempt:
            message = sample_codes[language][f"hint{faied_attempt}"]
    else:
        validate_attempts(attempt_id=attempt_id, attempt_limit=2, status_code=1)


    # message = "Code Not Executed successfully"
    # ## check with sample output
    # if not error and sample_output == output:
    #     message = "Congarts code Executed successfully, Output matched"
    # elif  not error and sample_output != output:
    #     message = "Congarts code Executed successfully, But output not matched"

    print("*********OUTPUTS********")
    print(test_output)
    print("*********ERROR********")
    print(test_error)

    return RunCompilerResponse(
        message=message,
        compiler_result=[
            RunCompilerResult(
                output=test_output,
                error=test_error,
                execution_time=test_execution_time
            ).__dict__
        ]
    )  




def strip_ansi_sequences(output: str) -> str:
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', output)

###################################################################################################
###################################################################################################

@router.websocket("/ws/terminal")
async def terminal_endpoint(websocket: WebSocket):
    await websocket.accept()
    all_outputs = []
    try:
        init_data = await websocket.receive_json()
        code = init_data.get("code")
        lang = init_data.get("language")
        questionId = init_data.get("questionId", None)
        print("******************* questionId **********************")
        print(questionId)
    except Exception as e:
        await websocket.send_text(f"Invalid request format: {e}")
        await websocket.close()
        return

    temp_dir = tempfile.mkdtemp()
    exec_cmd = []
    pid = None
    fd = None
    TIMEOUT_SECONDS = 120

    try:
        if lang == "python":
            code_path = os.path.join(temp_dir, "main.py")
            with open(code_path, "w") as f:
                f.write(code)
            exec_cmd = ["/usr/bin/python3", code_path]

        elif lang == "java":
            match = re.search(r'public\s+class\s+(\w+)', code)
            class_name = match.group(1) if match else "Main"
            code_path = os.path.join(temp_dir, f"{class_name}.java")
            with open(code_path, "w") as f:
                f.write(code)

            compile_proc = subprocess.run(
                ["/usr/bin/javac", code_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if compile_proc.returncode != 0:
                await websocket.send_text("[@child_error@]" + "ERROR!\n\n" + compile_proc.stderr)
                ## {"child_error":compile_proc.stderr}
                await websocket.send_text("[@child_error@]"+"ERROR!\n\nCompilation failed.")
                ## {"child_error":"ERROR!\n\nCompilation failed."}
                await websocket.close()
                return

            exec_cmd = ["/usr/bin/java", "-cp", temp_dir, class_name]

        elif lang == "php":
            code_path = os.path.join(temp_dir, "script.php")
            with open(code_path, "w") as f:
                f.write(code)

            check_proc = subprocess.run(
                ["/usr/bin/php", "-l", code_path],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            if check_proc.returncode != 0:
                await websocket.send_text("[@child_error@]"+"ERROR!\n\n" + check_proc.stderr)
                ## {"child_error":compile_proc.stderr}
                await websocket.send_text("[@child_error@]"+"ERROR!\n\nSyntax error.")
                ## {"child_error":"ERROR!\n\nCompilation failed."}
                await websocket.close()
                return

            exec_cmd = ["/usr/bin/php", "-f", code_path]

        elif lang in ["NodeJs", "javascript"]:
            code_path = os.path.join(temp_dir, "script.js")
            with open(code_path, "w") as f:
                f.write(code)
            exec_cmd = ["/usr/bin/node", code_path]

        else:
            await websocket.send_text("Unsupported language.")
            await websocket.close()
            return

        pid, fd = pty.fork()
        if pid == 0:
            # CHILD: Disable ECHO
            attr = termios.tcgetattr(sys.stdin)
            attr[3] = attr[3] & ~termios.ECHO
            termios.tcsetattr(sys.stdin, termios.TCSANOW, attr)
            os.execvp(exec_cmd[0], exec_cmd)

        else:
            loop = asyncio.get_event_loop()
            stop_event = threading.Event()

            def timeout_killer():
                time.sleep(TIMEOUT_SECONDS)
                if not stop_event.is_set():
                    try:
                        os.kill(pid, signal.SIGKILL)
                        asyncio.run_coroutine_threadsafe(
                            websocket.send_text("[@timeout_error@]"+f"\n⏱️ Execution timed out after {TIMEOUT_SECONDS} seconds.\n"),
                            loop
                        )
                        ## {"timeout_error":f"\n⏱️ Execution timed out after {TIMEOUT_SECONDS} seconds.\n"}
                    except Exception as e:
                        logging.warning(f"Timeout kill failed: {e}")

            threading.Thread(target=timeout_killer, daemon=True).start()

            def stream_output():
                try:
                    while not stop_event.is_set():
                        r, _, _ = select.select([fd], [], [], 10)
                        if fd in r:
                            try:
                                output = os.read(fd, 1024).decode(errors="ignore").strip()
                                if output:
                                    print("**** if OUTPUT ***")
                                    print(output)
                                    cleaned_output = strip_ansi_sequences(output)
                                    all_outputs.append(cleaned_output)  # Collect output
                                    asyncio.run_coroutine_threadsafe(
                                        websocket.send_text(f"[@child_output@]{cleaned_output}"), loop
                                    )
                                    ## {"child_output":cleaned_output}
                            except OSError as e:
                                logging.error(f"Read error: {e}")
                                break
                except Exception as e:
                    logging.error(f"Stream thread error: {e}")

            output_thread = threading.Thread(target=stream_output, daemon=True)
            output_thread.start()

            try:
                while True:
                    done_pid, _ = os.waitpid(pid, os.WNOHANG)
                    if done_pid == pid:
                        break
                    try:
                        user_input = await asyncio.wait_for(websocket.receive_text(), timeout=1)
                        # 🚨 Stop command from frontend
                        if user_input.strip().upper() in ["STOP"]:
                            os.kill(pid, signal.SIGINT)
                            await websocket.send_text("[@interrupted_error@]"+"\n🛑 Execution interrupted by user.\n")
                            ## {"interrupted_error":"\n🛑 Execution interrupted by user.\n"}
                            break
                        os.write(fd, user_input.encode())
                    except asyncio.TimeoutError:
                        continue
                    except WebSocketDisconnect:
                        break
            finally:
                stop_event.set()
                try:
                    print("*****************all_outputs**********************")
                    print(all_outputs)
                    if questionId:
                        _, _, sample_output = get_test_cases_by_id(question_id=questionId)
                        
                        if sample_output.strip() == all_outputs[-1].strip():
                            await websocket.send_text("[@compareTrue@]"+"\nOutput is matched with expected value\n")
                            ## {"compare":"\nOutput is matched with expected value\n"}
                        else:
                            await websocket.send_text("[@compareFalse@]"+"\nOutput is not matched with expected value\n")
                            ## {"compare":"\nOutput is not matched with expected value\n"}
                    os.close(fd)
                except Exception as e:
                    logging.error(f"Output comparison error: {e}")
                await websocket.send_text("\n[Execution Finished]\n")
                ## {"common_output":"\n[Execution Finished]\n"}

    except Exception as e:
        logging.error(f"Server error: {e}")
        try:
            await websocket.send_text(f"Server error: {e}")
            ## {"common_output":f"Server error: {e}"}
        except:
            pass
    finally:
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except Exception as e:
                logging.warning(f"Temp folder cleanup failed: {e}")
        try:
            await websocket.close()
        except:
            pass


###################################################################################################
###################################################################################################


