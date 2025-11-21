
import json, os, random
from agents.generator_agent import generate_problem
from agents.solver_agent_a import solve_a
from agents.solver_agent_b import solve_b
from agents.validator_agent import validate_answers

DATA="data"
os.makedirs(DATA,exist_ok=True)

def run(target=5, domains=["TSD","Work","Profit","Mixture","Age","Pipes"]):
    val=[]
    while len(val)<target:
        d=random.choice(domains)
        gen=generate_problem(d)
        A=solve_a(gen); B=solve_b(gen)
        validation = validate_answers(gen, A, B)
        if validation["final_validation"] == "valid":
            val.append(gen)
            print("✓ VALID:", gen["id"])
        else:
            print("x INVALID:", validation["reasoning"])

    json.dump(val, open(os.path.join(DATA,"validated_questions.json"),"w"),indent=2)
    print("Done")

if __name__=="__main__":
    run()
