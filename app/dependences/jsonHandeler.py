###########################################################################################################################
###########################################################################################################################
###########################################################################################################################

import json
from fastapi import HTTPException, status
from app.dependences.config import global_test_cases

## get test cases
def get_test_cases_by_id(question_id):
    """Retrieve test cases for a given question ID from cached JSON data"""
    try:
        data = global_test_cases
        for question in data['compilerQuestions']:
            if question['id'] == question_id:
                return question['test_cases'], question["sample_code"], question["sample_output"]
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Question id: {question_id} not found"
        )
    except KeyError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="'compilerQuestions' key not found in JSON data"
        )


