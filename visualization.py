import cv2
import numpy as np
from sympy import Point2D as Point
from typing import Union

class TransferCoord:
    def __init__(self, center_x: float, center_y: float, scale_x: float, scale_y: float):
        self.center_x = center_x
        self.center_y = center_y
        self.scale_x = scale_x
        self.scale_y = scale_y

    def __call__(self, x: Union[Point, float], y: float = None, to_int: bool=True) -> tuple[float, float]:
        if isinstance(x, Point):
            point = x
            x = point.x
            y = point.y
        x_ = x * self.scale_x + self.center_x
        y_ = y * self.scale_y + self.center_y
        if to_int:
            x_ = int(x_)
            y_ = int(y_)
        return (x_, y_)

def visualize(A: Point, B: Point, C: Point, D: Point, E: Point) -> np.ndarray:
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


    # breakpoint()
    draw_line(A, B)
    draw_line(B, D)
    draw_line(C, D)
    draw_line(D, E)
    for p in [A, B, C, D, E]:
        draw_point(p)

    text = "Hello OpenCV"
    position = (50, 150)  # 文字左下角位置
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.8
    color = (0, 0, 0)
    thickness = 2
    cv2.putText(img, "A", transfer_coord(A), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "B", transfer_coord(B), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "C", transfer_coord(C), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "D", transfer_coord(D), font, font_scale, color, thickness, cv2.LINE_AA)
    cv2.putText(img, "E", transfer_coord(E), font, font_scale, color, thickness, cv2.LINE_AA)

    draw_point(C)

    return img

def save_image(image: np.ndarray, path: str):
    cv2.imwrite(path, image)

def save_frames_as_video(frames: list[np.ndarray], output_path: str, fps=30):
    """将图像帧序列保存为MP4视频"""
    if not frames:
        raise ValueError("没有图像帧可用于创建视频")
    
    # 获取第一帧的尺寸
    height, width = frames[0].shape[:2]
    
    # 定义视频编码器
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    # 写入每一帧
    for frame in frames:
        # 如果图像是RGBA或灰度图，需要转换为BGR
        if len(frame.shape) == 2:  # 灰度图
            frame = cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
        elif frame.shape[2] == 4:  # RGBA
            frame = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
        elif frame.shape[2] == 3:  # RGB
            frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
        video_writer.write(frame)
    
    # 释放视频写入器
    video_writer.release()
    print(f"视频已保存为: {output_path}")