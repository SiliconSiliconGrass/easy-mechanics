"""for debug purpose"""
import cv2
import cv2
import numpy as np
from sympy import Point2D as Point
from visualization import TransferCoord

def visualize_solution(A: Point, C: Point, D1: Point, D2: Point, E1: Point, E2: Point, l1, l2, l3, l4) -> np.ndarray:
    WIDTH = 800
    HEIGHT = 600
    VISION_HEIGHT = 800
    img = np.ones((HEIGHT, WIDTH, 3), dtype=np.uint8) * 255
    transfer_coord = TransferCoord(WIDTH / 2, HEIGHT / 4, HEIGHT / VISION_HEIGHT, -HEIGHT / VISION_HEIGHT)

    def draw_line(p1: Point, p2: Point, color=(255,0,0), thickness=1):
        cv2.line(img, transfer_coord(p1), transfer_coord(p2), color=color, thickness=thickness)

    def draw_point(p: Point, color=(0,0,255), radius=3, border_thickness=1, border_color=(0,0,0)):
        if border_thickness:
            cv2.circle(img, transfer_coord(p), radius + border_thickness, color=border_thickness, thickness=-1)
        cv2.circle(img, transfer_coord(p), radius, color=color, thickness=-1)


    # # breakpoint()
    # draw_line(A, B)
    # draw_line(B, D)
    # draw_line(C, D)
    # draw_line(D, E)
    for p in [A, C, D1, D2, E1, E2]:
        draw_point(p)

    text = "Hello OpenCV"
    position = (50, 150)  # 文字左下角位置
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.8
    color = (0, 0, 0)
    thickness = 2
    cv2.putText(img, "A", transfer_coord(A), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "C", transfer_coord(C), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "D1", transfer_coord(D1), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "D2", transfer_coord(D2), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "E1", transfer_coord(E1), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "E2", transfer_coord(E2), font, font_scale, color, thickness, cv2.LINE_AA)

    draw_point(C)

    return img