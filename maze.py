from tkinter import Tk, BOTH, Canvas
import time

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Line:
    def __init__(self, p1, p2):
        self.p1 = p1
        self.p2 = p2

    def draw(self, canvas, fill_color):
        canvas.create_line(
            self.p1.x, self.p1.y, self.p2.x, self.p2.y, fill=fill_color, width=2
        )

class Window:
    def __init__(self, width, height):
        self.__root = Tk()
        self.__root.title("Maze Solver")
        self.__canvas = Canvas(self.__root, bg="white", height=height, width=width)
        self.__canvas.pack(fill=BOTH, expand=True)
        self.__running = False
        self.__root.protocol("WM_DELETE_WINDOW", self.close)

    def redraw(self):
        self.__root.update_idletasks()
        self.__root.update()

    def wait_for_close(self):
        self.__running = True
        while self.__running:
            self.redraw()

    def close(self):
        self.__running = False

    def draw_line(self, line, fill_color):
        line.draw(self.__canvas, fill_color)

class Cell:
    def __init__(self, win=None):
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.visited = False
        self.__x1 = -1.0
        self.__x2 = -1.0
        self.__y1 = -1.0
        self.__y2 = -1.0
        self.__win = win

    def draw(self, x1, y1, x2, y2):
        self.__x1 = x1
        self.__y1 = y1
        self.__x2 = x2
        self.__y2 = y2
        if self.__win is None:
            return
        
        line = Line(Point(self.__x1, self.__y1), Point(self.__x1, self.__y2))
        self.__win.draw_line(line, "black" if self.has_left_wall else "white")
            
        line = Line(Point(self.__x1, self.__y1), Point(self.__x2, self.__y1))
        self.__win.draw_line(line, "black" if self.has_top_wall else "white")
            
        line = Line(Point(self.__x2, self.__y1), Point(self.__x2, self.__y2))
        self.__win.draw_line(line, "black" if self.has_right_wall else "white")
            
        line = Line(Point(self.__x1, self.__y2), Point(self.__x2, self.__y2))
        self.__win.draw_line(line, "black" if self.has_bottom_wall else "white")

    def draw_move(self, to_cell, undo=False):
        if self.__win is None:
            return
        center_x1 = (self.__x1 + self.__x2) / 2
        center_y1 = (self.__y1 + self.__y2) / 2
        
        center_x2 = (to_cell.__x1 + to_cell.__x2) / 2
        center_y2 = (to_cell.__y1 + to_cell.__y2) / 2
        
        fill_color = "gray" if undo else "red"
        
        line = Line(Point(center_x1, center_y1), Point(center_x2, center_y2))
        self.__win.draw_line(line, fill_color)

class Maze:
    def __init__(self, x1, y1, num_rows, num_cols, cell_size_x, cell_size_y, win=None):
        self.__x1 = x1
        self.__y1 = y1
        self.__num_rows = num_rows
        self.__num_cols = num_cols
        self.__cell_size_x = cell_size_x
        self.__cell_size_y = cell_size_y
        self.__win = win
        self.__cells = []
        self.__create_cells()
        self.__break_entrance_and_exit()
        self.__reset_cells_visited()

    def __create_cells(self):
        for i in range(self.__num_cols):
            col = []
            for j in range(self.__num_rows):
                col.append(Cell(self.__win))
            self.__cells.append(col)
            
        for i in range(self.__num_cols):
            for j in range(self.__num_rows):
                self.__draw_cell(i, j)

    def __draw_cell(self, i, j):
        x1 = self.__x1 + i * self.__cell_size_x
        y1 = self.__y1 + j * self.__cell_size_y
        x2 = x1 + self.__cell_size_x
        y2 = y1 + self.__cell_size_y
        
        self.__cells[i][j].draw(x1, y1, x2, y2)
        self.__animate()

    def __break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)
        
        self.__cells[self.__num_cols - 1][self.__num_rows - 1].has_bottom_wall = False
        self.__draw_cell(self.__num_cols - 1, self.__num_rows - 1)

    def __reset_cells_visited(self):
        for i in range(self.__num_cols):
            for j in range(self.__num_rows):
                self.__cells[i][j].visited = False

    def __animate(self):
        if self.__win is None:
            return
        self.__win.redraw()
        time.sleep(0.05)

    def solve(self):
        return self._solve_r(0, 0)

    def _solve_r(self, i, j):
        self.__animate()
        self.__cells[i][j].visited = True
        
        if i == self.__num_cols - 1 and j == self.__num_rows - 1:
            return True
            
        # Left
        if i > 0 and not self.__cells[i][j].has_left_wall and not self.__cells[i-1][j].visited:
            self.__cells[i][j].draw_move(self.__cells[i-1][j])
            if self._solve_r(i-1, j):
                return True
            self.__cells[i][j].draw_move(self.__cells[i-1][j], undo=True)
            
        # Right
        if i < self.__num_cols - 1 and not self.__cells[i][j].has_right_wall and not self.__cells[i+1][j].visited:
            self.__cells[i][j].draw_move(self.__cells[i+1][j])
            if self._solve_r(i+1, j):
                return True
            self.__cells[i][j].draw_move(self.__cells[i+1][j], undo=True)
            
        # Up
        if j > 0 and not self.__cells[i][j].has_top_wall and not self.__cells[i][j-1].visited:
            self.__cells[i][j].draw_move(self.__cells[i][j-1])
            if self._solve_r(i, j-1):
                return True
            self.__cells[i][j].draw_move(self.__cells[i][j-1], undo=True)
            
        # Down
        if j < self.__num_rows - 1 and not self.__cells[i][j].has_bottom_wall and not self.__cells[i][j+1].visited:
            self.__cells[i][j].draw_move(self.__cells[i][j+1])
            if self._solve_r(i, j+1):
                return True
            self.__cells[i][j].draw_move(self.__cells[i][j+1], undo=True)
            
        return False
