
import json, os, random
from agents.generator_agent import generate_problem
from agents.solver_agent_a import solve_a
from agents.solver_agent_b import solve_b
from utils.validation import simple_consistency_check

DATA="data"
os.makedirs(DATA,exist_ok=True)

def run(target=5, domains=["TSD","Work","Profit","Mixture","Age","Pipes"]):
    val=[]
    while len(val)<target:
        d=random.choice(domains)
        gen=generate_problem(d)
        A=solve_a(gen); B=solve_b(gen)
        chk=simple_consistency_check(gen,A,B,{})
        if chk["valid"]:
            val.append(gen)
            print("✓ Valid:",gen["id"])
        else:
            print("x Invalid")
    json.dump(val, open(os.path.join(DATA,"validated_questions.json"),"w"),indent=2)
    print("Done")

if __name__=="__main__":
    run()
