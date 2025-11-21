
from .helpers import is_close

def option_value_matches(val, ans):
    try: return is_close(float(val), float(ans))
    except: return False

def simple_consistency_check(gen, A, B, rules):
    solA=A.get("numeric_answer"); solB=B.get("numeric_answer")
    agree=is_close(solA, solB)
    opt_ok=option_value_matches(gen["options"][gen["correct_option"]], solA)
    valid = agree and opt_ok
    return {"valid":valid,"agree":agree,"option_ok":opt_ok}
