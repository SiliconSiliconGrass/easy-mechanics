import yaml
import numpy as np
import matplotlib.pyplot as plt
from sympy import Circle, Line, Point2D as Point, solve, symbols, Eq
from math import sin, cos, tan, pi
from tqdm import tqdm
from pathlib import Path

from visualization import visualize, save_image, save_frames_as_video


def solve_edges(h, psi, K, N, a, b) -> tuple[float, float, float, float, float]:

    theta = pi * (K - 1) / (K + 1) # rad

    # 1. 求解l3和l4 (摇杆长度和滑块连杆长度)
    x, y = symbols('x y')
    eq1 = Eq(x + y, b+h)
    eq2 = Eq(x**2 + b**2 - 2*x*b*cos(psi), y**2)
    solutions = solve([eq1, eq2], (x, y), dict=True)

    # # DEBUG
    # print("所有可能的解：")
    # for i, sol in enumerate(solutions, 1):
    #     x_val = float(sol[x])
    #     y_val = float(sol[y])
    #     print(f"解{i}:")
    #     print(f"  x = {x_val:.6f}")
    #     print(f"  y = {y_val:.6f}")
    #     print(f"  检验: x+y = {x_val + y_val:.6f} (应为{b+h})")
    #     print()

    solution = solutions[0]
    l3 = solution[x]
    l4 = solution[y]

    # print(l3, l4)

    # 2. 求解l1和l2 (曲柄长度和与之相连的连杆长度)
    C = Point(0, 0)
    E1 = C + (0, -b)     # 滑块最高位置
    E2 = C + (0, -b - h) # 滑块最低位置
    D1 = C + (l3 * sin(psi), -l3 * cos(psi))
    D2 = C + (0, -l3)

    D2D1 = D1 - D2
    D2P = D2D1.rotate(pi/2) / tan(theta)
    P = D2P + D2
    circle = Circle(D1, D2, P) # A在该圆上，因为 `角 D1 D2 P` 是圆周角，等于theta

    line = Line(C + Point(-a, 0), C + Point(-a, -1))
    intersections = circle.intersection(line)
    A: Point = min(intersections, key=lambda p: p.y)

    d_AD1 = A.distance(D1)
    d_AD2 = A.distance(D2)
    l1 = (d_AD1 - d_AD2) / 2
    l2 = (d_AD1 + d_AD2) / 2

    c: float = -A.y.evalf()

    # # DEBUG
    # from solution_visualization import visualize_solution
    # img = visualize_solution(A, C, D1, D2, E1, E2, l1, l2, l3, l4)
    # save_image(img, "test/solution.png")

    return l1, l2, l3, l4, c

def simulation_step(t, h, psi, K, N, a, b, l1, l2, l3, l4, c) -> tuple[Point, Point, Point, Point, Point]:
    omega = N * 2 * pi / 60 # 曲柄角速度 rad/s
    phi = omega * t # rad

    # A, B, C
    C = Point(0, 0)
    A = C + Point(-a, -c)
    B = A + Point(l1 * cos(phi), -l1 * sin(phi)) # 曲柄AB顺时针旋转

    # D
    circle1 = Circle(C, l3)
    circle2 = Circle(B, l2)
    intersections = circle1.intersection(circle2)
    D: Point = max(intersections, key=lambda p: p.x)

    # E
    line_CD = Line(C, C + Point(0, -1))
    circle3 = Circle(D, l4)
    intersections = circle3.intersection(line_CD)
    E: Point = min(intersections, key=lambda p: p.y)

    return A, B, C, D, E

def simulation_main(t_start, t_end, dt, h, psi, K, N, a, b, l1, l2, l3, l4, c, output_dir="test", should_visualize=True):

    param_a = a

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    list_data = []
    for t in tqdm(np.arange(t_start, t_end, dt), desc="simulating", unit="step"):
        A, B, C, D, E = simulation_step(t, h, psi, K, N, a, b, l1, l2, l3, l4, c)
        list_data.append((A, B, C, D, E, t))

    if should_visualize:
        frames = []
        for data in tqdm(list_data, desc="visualizing", unit="step"):
            A, B, C, D, E, t = data
            image = visualize(A, B, C, D, E)
            frames.append(image)

    list_phi = []
    list_x = []
    list_v = []
    list_a = []

    omega = N * 2 * pi / 60

    # x-phi
    for data in list_data:
        A, B, C, D, E, t = data
        phi = omega * t * 180 / pi # deg
        x = -b - E.y.evalf()
        list_x.append(x)
        list_phi.append(phi)

    x_min_index = list_x.index(min(list_x))
    list_x = list_x[x_min_index:] + list_x[:x_min_index]

    plt.figure(figsize=(10, 6))
    plt.plot(list_phi, list_x)
    plt.title("x-phi")
    plt.xlabel("phi (deg)")
    plt.ylabel("x (mm)")
    plt.savefig(output_dir / "x-phi.png", dpi=300)
    plt.close()

    # v-phi
    for i in range(len(list_data)):
        prev_i = (i - 1 + len(list_data)) % len(list_data)
        next_i = (i + 1 + len(list_data)) % len(list_data)
        v = (list_x[prev_i] - list_x[next_i]) / (2 * dt)
        list_v.append(v)
    plt.figure(figsize=(10, 6))
    plt.plot(list_phi, list_v)
    plt.title("v-phi")
    plt.xlabel("phi (deg)")
    plt.ylabel("v (mm/s)")
    plt.savefig(output_dir / "v-phi.png", dpi=300)
    plt.close()

    # a-phi
    for i in range(len(list_data)):
        prev_i = (i - 1 + len(list_data)) % len(list_data)
        next_i = (i + 1 + len(list_data)) % len(list_data)
        a = (list_v[prev_i] - list_v[next_i]) / (2 * dt)
        list_a.append(a)
    plt.figure(figsize=(10, 6))
    plt.plot(list_phi, list_a)
    plt.title("a-phi")
    plt.xlabel("phi (deg)")
    plt.ylabel("a (mm/s^2)")
    plt.savefig(output_dir / "a-phi.png", dpi=300)
    plt.close()

    if should_visualize:
        save_frames_as_video(frames * 5, output_dir / "video.mp4", fps=1/dt)

    clamp_threshold = 2.5
    x_array = np.array(list_x)
    clamp_duration = np.sum(np.abs(x_array - h) < clamp_threshold) * dt

    v_max = max(list_v)
    a_max = max(list_a)

    a = param_a
    data = {
        "l1": float(l1),
        "l2": float(l2),
        "l3": float(l3),
        "l4": float(l4),
        "c": float(c),
        "a": float(a),
        "b": float(b),
        "clamp_duration": float(clamp_duration),
        "v_max": float(v_max),
        "a_max": float(a_max)
    }
    with open(output_dir / "params.yaml", 'w') as f:
        yaml.safe_dump(data, f)
    
def main(config_path, should_visualize=True):

    with open(config_path, 'r', encoding='utf-8') as file:
        config = yaml.safe_load(file)
    

    h = config['h']     # mm
    psi = config['psi'] # deg
    K = config['K']     # 1
    N = config['N']     # 1/min
    a = config['a']     # mm
    b = config['b']     # mm
    name = config['name']
    fps = config['fps']


    # preliminary
    psi = psi / 180 * pi # rad

    # solve length of edges
    l1, l2, l3, l4, c = solve_edges(h, psi, K, N, a, b)

    # print('solution:', l1, l2, l3, l4, c)

    # do simulation & save results
    t_start = 0
    t_end = 60 / N # 仿真时长为一个周期
    dt = 1 / fps
    simulation_main(t_start, t_end, dt, h, psi, K, N, a, b, l1, l2, l3, l4, c, output_dir=f"./{name}", should_visualize=should_visualize)

if __name__ == "__main__":
    main("test.yaml")