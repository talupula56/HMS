###################################################################################################################################
###################################################################################################################################
###################################################################################################################################


from pydantic import BaseModel
from typing import List, Dict

################
## run compiler response
class RunCompilerResult(BaseModel):
    output: str
    error: str
    execution_time: float

class RunCompilerResponse(BaseModel):
    message:str
    compiler_result:List[RunCompilerResult]



################
## Run Test case response
class RunTestCaseResult(BaseModel):
    actual_inputs: str
    actual_outputs:str
    expected_outputs:str
    success:bool
    execution_time:float

class RunTestCaseResponse(BaseModel):
    message:str 
    test_case_result:List[RunTestCaseResult]




################
## View the questions
class ViewQuestions(BaseModel):
    id:int
    title:str
    question:str
    description:str
    sample_input:str
    sample_output:str


class CodeEvalutionResult(BaseModel):
    output:str
    error:str
    executing_time:float
    code_logic: bool

class CodeEvalutionResponse(BaseModel):
    message:str
    evalution_result:List[CodeEvalutionResult]


