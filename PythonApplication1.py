import tkinter as tk
from tkinter import filedialog, messagebox
import xml.etree.ElementTree as ET
import math

PIX_SIZE = 2 
CANVAS_WIDTH = 1100
CANVAS_HEIGHT = 800

def set_pixel(canvas, pixels, x, y, color):
    ix, iy = int(round(x)), int(round(y))
    if 0 <= iy < len(pixels) and 0 <= ix < len(pixels[0]):
        pixels[iy][ix] = 1
        canvas.create_rectangle(ix*PIX_SIZE, iy*PIX_SIZE, 
                                (ix+1)*PIX_SIZE, (iy+1)*PIX_SIZE, 
                                fill=color, outline=color)

def cda(canvas, pixels, x1, y1, x2, y2, color):
    dx, dy = x2 - x1, y2 - y1
    l = max(abs(dx), abs(dy))
    if l == 0:
        set_pixel(canvas, pixels, x1, y1, color); return
    x_inc, y_inc = dx / l, dy / l
    x, y = x1, y1
    for _ in range(int(l) + 1):
        set_pixel(canvas, pixels, x, y, color)
        x += x_inc; y += y_inc

def brez_float(canvas, pixels, x1, y1, x2, y2, color):
    x, y = int(round(x1)), int(round(y1))
    x2, y2 = int(round(x2)), int(round(y2))
    dx, dy = abs(x2 - x), abs(y2 - y)
    sx = 1 if x < x2 else -1
    sy = 1 if y < y2 else -1
    if dx > dy:
        err = dy / dx - 0.5
        for _ in range(dx + 1):
            set_pixel(canvas, pixels, x, y, color)
            if err >= 0:
                y += sy; err -= 1
            x += sx; err += dy / dx
    else:
        err = dx / dy - 0.5
        for _ in range(dy + 1):
            set_pixel(canvas, pixels, x, y, color)
            if err >= 0:
                x += sx; err -= 1
            y += sy; err += dx / dy

def brez_int(canvas, pixels, x1, y1, x2, y2, color):
    x, y = int(round(x1)), int(round(y1))
    x2, y2 = int(round(x2)), int(round(y2))
    dx, dy = abs(x2 - x), abs(y2 - y)
    sx = 1 if x < x2 else -1
    sy = 1 if y < y2 else -1
    err = dx - dy
    while True:
        set_pixel(canvas, pixels, x, y, color)
        if x == x2 and y == y2: break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x += sx
        if e2 < dx:
            err += dx; y += sy

class RhombusApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабораторная работа №3 - Вариант 4")
        
        frame = tk.Frame(root)
        frame.pack(side=tk.TOP, fill=tk.X)
        
        tk.Button(frame, text="Загрузить", command=self.load_svg).pack(side=tk.LEFT, padx=10, pady=5)
        tk.Button(frame, text="Построить", command=self.draw_all).pack(side=tk.LEFT, padx=10, pady=5)
        tk.Button(frame, text="Сохранить", command=self.on_save).pack(side=tk.LEFT, padx=10, pady=5)
        
        self.canvas = tk.Canvas(root, width=CANVAS_WIDTH, height=CANVAS_HEIGHT, bg="white")
        self.canvas.pack()
        
        self.pixels = [[0 for _ in range(1200)] for _ in range(800)]
        self.data = None 

    def load_svg(self):
        path = filedialog.askopenfilename(filetypes=[("SVG files", "*.svg")])
        if not path: return
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            
            line = None
            for elem in root.iter():
                if elem.tag.endswith('line'):
                    line = elem
                    break
            
            if line is not None:
                self.data = (
                    float(line.get('x1')), 
                    float(line.get('y1')),
                    float(line.get('x2')), 
                    float(line.get('y2')),
                    float(line.get('d2', 80)) 
                )
                self.draw_preview()
            else:
                messagebox.showwarning("Ошибка", "В файле не найден тег <line>")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка: {e}")

    def get_rhombus_edges(self, x1, y1, x2, y2, d2):
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        vx, vy = x2 - x1, y2 - y1
        mag = math.sqrt(vx**2 + vy**2)
        if mag == 0: return []
        ux, uy = -vy / mag, vx / mag
        x3, y3 = cx + ux * (d2 / 2), cy + uy * (d2 / 2)
        x4, y4 = cx - ux * (d2 / 2), cy - uy * (d2 / 2)
        return [(x1,y1,x3,y3), (x3,y3,x2,y2), (x2,y2,x4,y4), (x4,y4,x1,y1)]

    def draw_preview(self):
        self.canvas.delete("all")
        if not self.data: return
        edges = self.get_rhombus_edges(*self.data)
        for x1, y1, x2, y2 in edges:
            self.canvas.create_line((x1+20)*PIX_SIZE, (y1+150)*PIX_SIZE, 
                                    (x2+20)*PIX_SIZE, (y2+150)*PIX_SIZE, fill="black", width=2)
        self.canvas.create_text(120, 100, text="Исходный SVG (Ромб)", font=("Arial", 10, "bold"))

    def draw_all(self):
        if not self.data:
            messagebox.showwarning("Внимание", "Загрузите файл!")
            return
            
        edges = self.get_rhombus_edges(*self.data)
        self.pixels = [[0 for _ in range(1200)] for _ in range(800)]
        
        modes = [
            ("ЦДА", cda, "blue", 180, 50),
            ("Брезенхем (float)", brez_float, "red", 380, 50),
            ("Брезенхем (int)", brez_int, "green", 180, 250),
            ("Встроенный", None, "black", 380, 250)
        ]
        
        for name, func, color, ox, oy in modes:
            self.canvas.create_text((ox+35)*PIX_SIZE, (oy+25)*PIX_SIZE, text=name, fill=color, font=("Arial", 9, "bold"))
            for x1, y1, x2, y2 in edges:
                if func:
                    func(self.canvas, self.pixels, x1+ox, y1+oy, x2+ox, y2+oy, color)
                else:
                    self.canvas.create_line((x1+ox)*PIX_SIZE, (y1+oy)*PIX_SIZE, 
                                            (x2+ox)*PIX_SIZE, (y2+oy)*PIX_SIZE, fill=color, width=1)

    def on_save(self):
        fn = filedialog.asksaveasfilename(defaultextension=".pbm")
        if not fn: return
        with open(fn, "w") as f:
            h, w = len(self.pixels), len(self.pixels[0])
            f.write(f"P1\n{w} {h}\n")
            for row in self.pixels:
                f.write(" ".join(map(str, row)) + "\n")
        messagebox.showinfo("Успех", "Файл сохранен!")

if __name__ == "__main__":
    root = tk.Tk()
    app = RhombusApp(root)
    root.mainloop()