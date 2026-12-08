#!/usr/bin/env python3
from random import randint
import curses
from curses import wrapper
from time import sleep
from terrain import Terrain


class Game_screen:
    def __init__(self, stdscr):
        self.y, self.x = stdscr.getmaxyx()

    def resize(self, stdscr):
        self.y, self.x = stdscr.getmaxyx()


class Player:
    def __init__(self, fall, pos=(1, 0)):
        self.pos = pos
        self.fall = fall
        self.fuel = 5
        self.shape = "]@["
        self.size = (1, len(self.shape) + 2)

    def descent(self):
        if self.fall > 0:
            self.move((1, 0))
        else:
            self.fuel -= 1

    def hover(self):
        if self.fuel > 0:
            self.fall *= -1
        elif self.fall < 0:
            self.fall *= -1

    @property
    def pos(self):
        return self.__pos

    @pos.setter
    def pos(self, pos):
        self.__pos = pos

    def move(self, speed):
        self.pos = tuple(x + y for x, y in zip(self.pos, speed))

    def reset(self, x):
        self.pos = (1, randint(0, x))

    def control(self, key, scr):
        try:
            if key != -1:
                if key == 119 or key == 259:  # w
                    # self.move((-1,0))
                    self.hover()
                elif key == 115 or key == 258:  # s
                    self.move((1, 0))
                elif key == 97 or key == 260:  # a
                    self.move((0, -1))
                elif key == 100 or key == 261:  # d
                    self.move((0, 1))
                curses.flushinp()

        except curses.error:
            stdscr.addstr(
                scr.y // 2, (scr.x // 2) - (len("uh oh key") // 2), "uh oh key"
            )
            pass


class Menu:
    def __init__(self, stdscr, scr):
        self.scr = scr
        self.stdscr = stdscr
        self.state = True
        self.screen = "MM"
        self.dif = "Easy"

    def main_menu(self):
        MM = ["S: Start", f"E|M|H: {self.dif}", "Q: Quit"]
        for i, option in enumerate(MM):
            stdscr.addstr(
                (self.scr.y // 2) + i,
                (self.scr.x // 2) - (len(option) // 2), option
            )

    def refresh(self, stdscr):
        stdscr.clear()

        self.main_menu()
        stdscr.refresh

    def display(self, stdscr, scr):
        while True:
            stdscr.nodelay(False)
            scr.resize(stdscr)
            self.refresh(stdscr)
            key = stdscr.getch()
            if key != -1:
                if key == 115:  # s
                    stdscr.clear()
                    stdscr.nodelay(True)
                    self.game = Engine(self.dif)
                    self.game.start(stdscr, scr)
                    curses.flushinp()

                elif key == 111:  # o
                    pass
                elif key == 101:  # e
                    self.dif = "Easy"
                elif key == 109:  # m
                    self.dif = "Medium"
                elif key == 104:  # h
                    self.dif = "Hard"
                elif key == 113:  # q
                    exit()
                self.refresh(stdscr)


class Engine:
    def __init__(self, difficulty="Easy"):
        self.difficulty = difficulty
        self.fall = self.determine_fall(self.difficulty)
        self.ship = Player(self.fall)

    def determine_fall(self, config):
        if config == "Easy":  # moon
            return 10
        elif config == "Medium":  # mars
            return 5
        elif config == "Hard":  # earth
            return 3
        else:
            return False

    def start(self, stdscr, scr):
        scr.resize(stdscr)
        if scr.y < 20:
            self.end_screen(
                stdscr,
                scr,
                f"!!Please resize screen to be 20 tall (currently {scr.y})!!",
            )
        else:
            self.ship.reset(scr.x)
            terrain = Terrain(scr.y, scr.x, self.difficulty)
            blank_win = curses.newwin(
                self.ship.size[0], self.ship.size[1],
                self.ship.pos[0], self.ship.pos[1]
            )
            status_bar = curses.newwin(1, scr.x, 1, 0)
            terrain.show()
            self.loop(stdscr, scr, blank_win, terrain, status_bar)

    def fuel_display(self, status_bar, scr):
        if self.ship.fuel <= 0:
            self.ship.hover()
            status = "Empty"
        elif self.ship.fall > 0:
            status = "Disabled"
        else:
            status = "Enabled"

        status_bar.erase()
        text = f"Hover: {status} || Fuel: {self.ship.fuel}"
        status_bar.addstr(0, scr.x // 2 - (len(text) // 2), text)
        status_bar.refresh()

    def loop(self, stdscr, scr, blank_win, terrain, status_bar):
        iteration = 0
        while True:
            terrain.show()
            # curses.flushinp()
            sleep(0.01)
            blank_win.clear()
            self.fuel_display(status_bar, scr)
            try:
                blank_win.mvwin(self.ship.pos[0], self.ship.pos[1])
                iteration += 1
                if iteration % self.fall == 1:
                    self.ship.descent()
            except curses.error:
                self.end_screen(stdscr, scr, "GameOver you got lost")
                break
            # terrain.show()
            self.ship.control(stdscr.getch(), scr)

            self.clean_up(scr, blank_win)
            if terrain.is_below(self.ship.pos):
                if terrain.landed(self.ship.pos, len(self.ship.shape)):
                    text = "Congrats you landed!"
                else:
                    text = "GameOver you hit the terrain"
                self.end_screen(stdscr, scr, text)
                break

    def end_screen(self, stdscr, scr, text):
        stdscr.clear()
        stdscr.addstr(scr.y // 2, (scr.x // 2) - (len(text) // 2), text)
        stdscr.refresh()
        curses.flushinp()
        sleep(5)

    def clean_up(self, scr, blank_win):
        try:
            blank_win.addstr(0, 1, self.ship.shape)
        except curses.error:
            stdscr.clear()
            stdscr.addstr(
                scr.y // 2,
                (scr.x // 2) - (len("uh oh ship draw") // 2),
                "uh oh ship draw",
            )
            stdscr.refresh()
            sleep(2)
        blank_win.refresh()
        sleep(0.15)


def main(stdscr):
    scr = Game_screen(stdscr)
    menu = Menu(stdscr, scr)
    curses.curs_set(0)
    while True:
        menu.display(stdscr, scr)


if __name__ == "__main__":
    stdscr = curses.initscr()
    wrapper(main)
