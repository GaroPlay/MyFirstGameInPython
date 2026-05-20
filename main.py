import random
import tkinter
import math
from PIL import Image, ImageTk
# Этот исключительно для изображений в собранной версии игры.
import os
import sys

def get_resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)
# Этот исключительно для изображений в собранной версии игры.

# Создаём временное окно чтобы узнать реальный размер экрана пользователя.
TempGameRoot = tkinter.Tk()
ScreenWidth = TempGameRoot.winfo_screenwidth()
ScreenHeight = TempGameRoot.winfo_screenheight()
TempGameRoot.destroy()

# Константы.
# Рассчитываем максимальный возможный размер клетки ширины высоты.
AVAILABLEWIDTH = int(ScreenWidth * 0.85)
AVAILABLEHEIGHT = int(ScreenHeight * 0.85)

GRIDCOLS = 20 # Количество столбцов клеток.
GRIDROWS = 20 # Количество строк клеток.

# Получаем максимальный размер одной квадратной клетки.
MAXCELLWIDTH = AVAILABLEWIDTH // GRIDCOLS
MAXCELLHEIGHT = AVAILABLEHEIGHT // GRIDROWS
CALCULATECELLSIZE = min(MAXCELLWIDTH, MAXCELLHEIGHT)

MAXCELLSIZE = 60 # Максимальный размер одной клетки.
MINCELLSIZE = 20 # Минимальный размер одной клетки.


BODYSIZE = max(MINCELLSIZE, min(CALCULATECELLSIZE, MAXCELLSIZE))# Ограничиваем размер клетки.

WIDTH = GRIDCOLS * BODYSIZE # Определяем размер Canvas по оси (x).
HEIGHT = GRIDROWS * BODYSIZE # Определяем размер Canvas по оси (y).

GRIDCELLCOLOR = "#c2a075" # Цвет сетки.

STARTDELAY = 240 # Интервал таймера движения при старте игрового процесса.
MINDELAY = 90 # Максимально малый интервал срабатывания таймера игрового процесса.
STEPDELAY = 10 # Шаг для уменьшения интервала таймера движения игрового процесса при росте змеи.
STARTLENGTHSNAKE = 3 # Начальная количество сегментов змеи.

# Определили количество клеток в игровом пространстве по длине и ширине.
COUNTBODYW = WIDTH // BODYSIZE
COUNTBODYH = HEIGHT // BODYSIZE

class SnakeCanvas(tkinter.Canvas):
    NoChangesHeadSnakeImagePillow = False # Атрибут класса в который загрузим оригинальное изображение головы змеи.
    HeadSnakeImageTkinter = False # Атрибут класса в который поместим изображение которое конвертируем,
    # в PhotoImage из модуля ImageTk который можно использовать в виджетах из пакета tkinter.

    BodySnakeImageTkinter = False
    AppleImageTkinter = False

    Delay = 0 # Интервал таймера движения после старта игрового процесса.
    Direction = "Right" # Направление движения змейки при старте игры.

    DirectionNext = "Right"# Направление движения змейки которое пользователь нажал но которое еще не применили к движению змейки.
    Loss = False # Эта переменная состояния того проиграл ли игрок.

    GrowSnake = False # Флаг того что змея скушала яблоко при текущем перемещение.

    def __init__(self):
        super().__init__(width=WIDTH, height=HEIGHT, background="black", highlightthickness=0)
        self.focus_set() # Установили фокус на холст.
        self.bind_all("<Key>", self.OnKeyPressed) # Используем глобальный перехватчик.
        self.LoadResources()
        self.BeginPlay()
        self.grid() # После создания холста вызываем для него менеджер геометрии.

    def DrawBackGroundGrid(self):
        for x in range(0, WIDTH, BODYSIZE):
            for y in range(0, HEIGHT, BODYSIZE):
                MarginCell = 2
                self.create_rectangle(x + MarginCell, y + MarginCell, x + BODYSIZE - MarginCell,
                                      y + BODYSIZE - MarginCell, outline=GRIDCELLCOLOR, width=2)

    def LoadResources(self):
        self.NoChangesHeadSnakeImagePillow = Image.open(get_resource_path("Images/head.png"))
        self.BodySnakeImageTkinter = ImageTk.PhotoImage(Image.open(get_resource_path("Images/body.png")).
                                        resize((BODYSIZE, BODYSIZE),resample=Image.Resampling.LANCZOS))
        self.AppleImageTkinter = ImageTk.PhotoImage(Image.open(get_resource_path("Images/apple.png")).
                                        resize((BODYSIZE, BODYSIZE),resample=Image.Resampling.LANCZOS))

    def DrawBackgroundElements(self):
        self.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#d2b48c") # Фон земля.

        CountFlowers = int((WIDTH * HEIGHT) / 10000)# Количество всех цветов.

        HalfFlowerWhite = CountFlowers // 2  # Половина белые.
        HalfFlowerPurple = CountFlowers // 2  # Половина фиолетовые.

        for i in range(HalfFlowerWhite):
            RandomFlowerPointX = random.randint(0, WIDTH - BODYSIZE)
            RandomFlowerPointY = random.randint(0, HEIGHT - BODYSIZE)

            CenterCellX = RandomFlowerPointX + BODYSIZE // 2
            CenterCellY = RandomFlowerPointY + BODYSIZE // 2

            SizePetal = BODYSIZE // 5 # Относительный радиус лепестка.

            for angle in range(0, 360, 45):# Цикл создания лепестков.
                AngleToRadian = math.radians(angle)
                CenterEachPetalX = CenterCellX + SizePetal * math.cos(AngleToRadian)
                CenterEachPetalY = CenterCellY + SizePetal * math.sin(AngleToRadian)

                self.create_oval(CenterEachPetalX - SizePetal // 2, CenterEachPetalY - SizePetal // 2,
                                 CenterEachPetalX + SizePetal // 2, CenterEachPetalY + SizePetal // 2,fill="white", outline="")

            self.create_oval(CenterCellX - SizePetal // 3, CenterCellY - SizePetal // 3,CenterCellX + SizePetal // 3,
                             CenterCellY + SizePetal // 3,fill="Gold", outline="")# Золотистый центр у цветка.

        for i in range(HalfFlowerPurple):# Фиолетовые цветы
            RandomFlowerPointX = random.randint(0, WIDTH - BODYSIZE)
            RandomFlowerPointY = random.randint(0, HEIGHT - BODYSIZE)

            CenterCellX = RandomFlowerPointX + BODYSIZE // 2
            CenterCellY = RandomFlowerPointY + BODYSIZE // 2

            SizePetal = BODYSIZE // 6

            for angle in range(0, 360, 72):
                AngleToRadian = math.radians(angle)
                CenterEachPetalX = CenterCellX + SizePetal * math.cos(AngleToRadian)
                CenterEachPetalY = CenterCellY + SizePetal * math.sin(AngleToRadian)

                self.create_oval(CenterEachPetalX - SizePetal // 2, CenterEachPetalY - SizePetal // 2,CenterEachPetalX + SizePetal // 2,
                                 CenterEachPetalY + SizePetal // 2,fill="MediumPurple", outline="")

            self.create_oval(CenterCellX - SizePetal // 4, CenterCellY - SizePetal // 4,CenterCellX + SizePetal // 4,
                             CenterCellY + SizePetal // 4,fill="LightYellow", outline="")  # Светлый центр


    def BeginPlay(self): # Данный метод вызывается при начале игры.
        self.Delay = STARTDELAY
        self.Direction = "Right"
        self.DirectionNext = "Right"
        self.Loss = False

        self.HeadSnakeImageTkinter = ImageTk.PhotoImage(
            self.NoChangesHeadSnakeImagePillow.resize((BODYSIZE, BODYSIZE), resample=Image.Resampling.LANCZOS))

        self.delete(tkinter.ALL) # При старте игрового процесса очищаем холст.

        self.DrawBackgroundElements() # Генерация элементов заднего фона.
        self.DrawBackGroundGrid() # Генерация сетки на заднем фоне.
        self.SpawnActors()

        self.after(self.Delay, self.Timer)

    def SpawnActors(self): # При старте игрового процесса спавним все необходимые объекты.
        self.SpawnApple()
        # Определили координаты спавна головы и сегментов змеи при старте игрового процесса.
        StartHeadSnakeX = int(COUNTBODYW / 2) * BODYSIZE
        StartHeadSnakeY = int(COUNTBODYH / 2) * BODYSIZE

        self.create_image(StartHeadSnakeX, StartHeadSnakeY, image=self.HeadSnakeImageTkinter, anchor="nw", tag="HeadSnake")

        for i in reversed(range(1, STARTLENGTHSNAKE)):
            StartBodySegmentSnakeX = StartHeadSnakeX - BODYSIZE * i
            StartBodySegmentSnakeY = StartHeadSnakeY
            self.create_image(StartBodySegmentSnakeX, StartBodySegmentSnakeY, image=self.BodySnakeImageTkinter, anchor="nw", tag="BodySnake")

    def SpawnApple(self):
        CurentApple = self.find_withtag("Apple")
        if CurentApple:
            self.delete(CurentApple[0])

        while True:
            RandomPointSpawnAppleX = random.randint(0, COUNTBODYW - 1) * BODYSIZE
            RandomPointSpawnAppleY = random.randint(0, COUNTBODYH - 1) * BODYSIZE

            AllOverlapAppleAtSpawn = self.find_overlapping(RandomPointSpawnAppleX, RandomPointSpawnAppleY,
                                            RandomPointSpawnAppleX + BODYSIZE, RandomPointSpawnAppleY + BODYSIZE)

            ListOverlapAppleTags = [] # Список кортежей всех тегов объектов которые попали в пересечение.
            for item in AllOverlapAppleAtSpawn:
                TagObjectOverlap = self.gettags(item)
                ListOverlapAppleTags.append(TagObjectOverlap)

            AvailableCell = True # Флаг доступности клетки для спавна яблока.
            for tags in ListOverlapAppleTags:
                if "HeadSnake" in tags or "BodySnake" in tags:
                    AvailableCell = False
                    break

            if AvailableCell:
                break
        self.create_image(RandomPointSpawnAppleX, RandomPointSpawnAppleY, image=self.AppleImageTkinter, anchor="nw", tag="Apple")

    def CheckApple(self):
        Apple = self.find_withtag("Apple")[0]
        ShakeHeadX1,ShakeHeadY1,ShakeHeadX2,ShakeHeadY2 = self.bbox(self.find_withtag("HeadSnake")[0])

        # Заглядываем на одну клетку вперед от головы змейки.
        if self.DirectionNext == "Right":
            ShakeHeadX2 += BODYSIZE
        elif self.DirectionNext == "Left":
            ShakeHeadX1 -= BODYSIZE
        elif self.DirectionNext == "Down":
            ShakeHeadY2 += BODYSIZE
        elif self.DirectionNext == "Up":
            ShakeHeadY1 -= BODYSIZE

        ShakeHeadOverlaps = self.find_overlapping(ShakeHeadX1,ShakeHeadY1,ShakeHeadX2,ShakeHeadY2)

        for actor in ShakeHeadOverlaps:
            if actor == Apple:
                self.SpawnApple()
                self.GrowSnake = True
                if self.Delay > MINDELAY:
                    self.Delay -= STEPDELAY

    def CheckCollision(self):
        HeadSnake = self.find_withtag("HeadSnake")
        BodySnake = self.find_withtag("BodySnake")

        ShakeHeadX1, ShakeHeadY1, ShakeHeadX2, ShakeHeadY2 = self.bbox(HeadSnake)
        ShakeHeadOverlaps = self.find_overlapping(ShakeHeadX1, ShakeHeadY1, ShakeHeadX2, ShakeHeadY2)

        common_elements = set(BodySnake) & set(ShakeHeadOverlaps)
        if common_elements:
            self.Loss = True

        if ShakeHeadX1 < 0:
            self.Loss = True
        if ShakeHeadX2 > WIDTH:
            self.Loss = True
        if ShakeHeadY1 < 0:
            self.Loss = True
        if ShakeHeadY2 > HEIGHT:
            self.Loss = True

    def OnKeyPressed(self, event):
        PressedKey = event.keysym

        if PressedKey == "Left" and self.Direction != "Right":
            self.DirectionNext = PressedKey
        elif PressedKey == "Right" and self.Direction != "Left":
            self.DirectionNext = PressedKey
        elif PressedKey == "Up" and self.Direction != "Down":
            self.DirectionNext = PressedKey
        elif PressedKey == "Down" and self.Direction != "Up":
            self.DirectionNext = PressedKey
        elif PressedKey == "space" and self.Loss:
            self.BeginPlay()

    def UpdateDirection(self):
        self.Direction = self.DirectionNext
        HeadSnakeSegment = self.find_withtag("HeadSnake")
        HeadSnakeSegmentX,HeadSnakeSegmenY = self.coords(HeadSnakeSegment[0])
        self.delete(HeadSnakeSegment[0])

        if self.Direction == "Left":
            self.HeadSnakeImageTkinter = ImageTk.PhotoImage(self.NoChangesHeadSnakeImagePillow.transpose
                                                            (Image.FLIP_LEFT_RIGHT).resize((BODYSIZE,BODYSIZE),resample=Image.Resampling.LANCZOS))
            self.create_image(HeadSnakeSegmentX, HeadSnakeSegmenY, image=self.HeadSnakeImageTkinter, anchor="nw",tag="HeadSnake")
        else:
            RotadeSnakeHead = {"Right":0, "Up":90, "Down":-90}
            self.HeadSnakeImageTkinter = ImageTk.PhotoImage(self.NoChangesHeadSnakeImagePillow.rotate(RotadeSnakeHead[self.Direction])
                                                            .resize((BODYSIZE,BODYSIZE),resample=Image.Resampling.LANCZOS))
            self.create_image(HeadSnakeSegmentX,HeadSnakeSegmenY,image = self.HeadSnakeImageTkinter,anchor="nw", tag="HeadSnake")


    def Timer(self):
        self.CheckCollision()
        if not self.Loss:
            self.CheckApple()
            self.UpdateDirection()
            self.MoveSnake()
            self.after(self.Delay, self.Timer)# Зациклил таймер.
        else:
            self.GameOver()

    def MoveSnake(self):
        DrawnNowHeadForCanvas = self.find_withtag("HeadSnake")
        DrawnNowBodyForCanvas = self.find_withtag("BodySnake")

        OldSnakeSegmentX, OldSnakeSegmentY = self.coords(DrawnNowHeadForCanvas[0])

        if self.Direction == "Left":
            self.move(DrawnNowHeadForCanvas, -BODYSIZE, 0)
        elif self.Direction == "Right":
            self.move(DrawnNowHeadForCanvas, BODYSIZE, 0)
        elif self.Direction == "Up":
            self.move(DrawnNowHeadForCanvas, 0, -BODYSIZE)
        elif self.Direction == "Down":
            self.move(DrawnNowHeadForCanvas, 0, BODYSIZE)

        if self.GrowSnake:
            self.GrowSnake = False
        else:
            self.delete(DrawnNowBodyForCanvas[0])

        self.create_image(OldSnakeSegmentX, OldSnakeSegmentY, image=self.BodySnakeImageTkinter, anchor="nw", tag="BodySnake")

    def GameOver(self):
        SnakeBody = self.find_withtag("BodySnake")
        self.delete(tkinter.ALL)
        self.create_text(self.winfo_width()/2,self.winfo_height()/2 - 60,text="Вы проиграли!",fill="White",
                         font="Tahoma 32",tag = "TextLosser")
        self.create_text(self.winfo_width() / 2, self.winfo_height() / 2, text="Длинна змейки: "+str(len(SnakeBody)+1), fill="White",
                         font="Tahoma 32", tag="TextLosser")
        self.create_text(self.winfo_width() / 2, self.winfo_height() / 2 + 60, text="Нажмите пробел для новой игры",
                         fill="White",font="Tahoma 32", tag="TextLosser")

GameRoot = tkinter.Tk()
GameRoot.title("Game Snake")
GameRoot.board = SnakeCanvas() # Задаем конкретному объекту холста ссылочное имя через окно.
GameRoot.resizable(False, False)

GameRoot.update_idletasks()

# Получили ширину и высоту окна программы которое способно вместить в себя все дочерние элементы.
GameRootWidthRequired = GameRoot.winfo_reqwidth()
GameRootHeightRequired = GameRoot.winfo_reqheight()

# Получили ширину и высоту экрана пользователя.
UserMonitorWidth = GameRoot.winfo_screenwidth()
UserMonitorHeight = GameRoot.winfo_screenheight()

# Получи точку для размещения калькулятора по центру экрана пользователя.
WindowsProgramRootLeftAngleWidth = int(UserMonitorWidth / 2 - GameRootWidthRequired / 2)
WindowsProgramRootLeftAngleHeight = int(UserMonitorHeight / 2 - GameRootHeightRequired / 2)

# Задали позицию верхнего левого угла для GameRoot.
GameRoot.geometry(f"+{WindowsProgramRootLeftAngleWidth}+{WindowsProgramRootLeftAngleHeight}")

GameRoot.mainloop()
