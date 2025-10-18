attempt_validator = {} ## {"196.0.0.1_1_python":1}
def validate_attempts(attempt_id, attempt_limit, status_code):
    print("****************** attempt_validator BEFORE *******************")
    print(attempt_validator)
    ## failed condition
    if not status_code:
        ## if no previous failed record --> add failed record
        if attempt_id not in attempt_validator:
            attempt_validator[attempt_id] = 1

        ## if their is previous failed record --> update or remove
        else:
            ## if not meet attempt_limit --> update the attempts
            if attempt_validator[attempt_id] < attempt_limit:
                attempt_validator[attempt_id] = attempt_validator[attempt_id] + 1
            elif attempt_validator[attempt_id] == attempt_limit: ## this is at final attempt
                final_attempt = attempt_validator[attempt_id] + 1
                del attempt_validator[attempt_id]
                print("****************** attempt_validator AFTER *******************")
                print(attempt_validator)
                return final_attempt
             
        print("****************** attempt_validator AFTER *******************")
        print(attempt_validator)
        return attempt_validator[attempt_id]
    ## success condition
    else:
        ## remove the existed record
        if attempt_id in attempt_validator:
            del attempt_validator[attempt_id]
        print("****************** attempt_validator AFTER *******************")
        print(attempt_validator)
        return 







