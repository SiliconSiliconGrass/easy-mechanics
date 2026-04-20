import yaml
import json
import matplotlib.pyplot as plt
from main import main as do_experiment
from tqdm import tqdm

list_param_a = list(range(0, 200, 5))
list_a_max = []
list_clamp_duration = []

for a in tqdm(list_param_a, desc="experiment process", unit="exp"):

    config = {
        "name": f"./script_results/a={a}",
        "fps": 240,
        "h": 90,
        "b": 300,
        "psi": 45,
        "K": 1.2,
        "N": 30,
        "a": a
    }

    with open("./temp_config.yaml", "w") as f:
        yaml.safe_dump(config, f)
    
    do_experiment("./temp_config.yaml", should_visualize=False)

    with open(f"./script_results/a={a}/params.yaml", "r") as f:
        params = yaml.safe_load(f)
    
    a_max = params["a_max"]
    clamp_duration = params["clamp_duration"]
    list_a_max.append(a_max)
    list_clamp_duration.append(clamp_duration)

    with open("./script_results.json", "w") as f:
        json.dump({
            "list_param_a": list_param_a,
            "list_a_max": list_a_max,
            "list_clamp_duration": list_clamp_duration
        }, f, indent=4)
    
plt.figure(figsize=(10, 6))
plt.plot(list_param_a, list_a_max)
plt.xlabel("a (mm)")
plt.ylabel("a_max (mm/s^2)")
plt.savefig("script_results_a_max.png")
plt.close()

plt.figure(figsize=(10, 6))
plt.plot(list_param_a, list_clamp_duration)
plt.xlabel("a (mm)")
plt.ylabel("clamp_duration (s)")
plt.savefig("script_results_clamp_duration.png")
plt.close()
