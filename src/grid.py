import pygame
from .colors import *
from .case import Case
from random import randint

class Grid:

    def __init__(self, game, nc, nl, nb_bomb, case_width):
        self.font = pygame.font.Font('assets/fonts/roboto-bold.ttf', int(0.7*case_width))
        self.game = game
        self.x = 10
        self.y = 90
        self.cases = []
        self.nc = nc
        self.nl = nl
        self.nb_bomb = nb_bomb
        self.nb_cases_to_reveal = self.nl * self.nc - self.nb_bomb
        self.nb_cases_revealed = 0
        self.win = False
        self.loose = False
        self.case_width = case_width
        for l in range(nl):
            line = []
            for c in range(nc):
                line.append(Case(game.screen, l, c, self.x, self.y, case_width))
            self.cases.append(line)

    def define_bomb(self, first_case: Case):
        min_safe_case = min(self.nb_cases_to_reveal, 5)
        max_safe_case = max(min_safe_case, self.nb_cases_to_reveal // 10)
        nb_safe_cases = randint(min_safe_case, max_safe_case)
        safe_cases = [first_case]
        neighbours = self.select_neighbours(first_case)
        while len(safe_cases) < nb_safe_cases:
            new_case = neighbours.pop(0)
            safe_cases.append(new_case)
            new_neighbours = self.select_neighbours(new_case)
            for neighbour in new_neighbours:
                if not neighbour in neighbours:
                    neighbours.append(neighbour) 
        
        counter = 0
        while counter < self.nb_bomb:
            c = randint(0, self.nc - 1)
            l = randint(0, self.nl - 1)
            case = self.cases[l][c]
            if not case.bomb and not case in safe_cases:
                case.bomb = True
                counter += 1
    
    def see_bomb(self, case):
        nb_bomb = 0
        neighbours = self.select_neighbours(case)
        for neighbour in neighbours:
            if self.cases[neighbour.l][neighbour.c].bomb: nb_bomb += 1
        return nb_bomb

    def see_flag(self, case):
        nb_flag = 0
        neighbours = self.select_neighbours(case)
        for neighbour in neighbours:
            if self.cases[neighbour.l][neighbour.c].flag: nb_flag += 1
        return nb_flag
    
    def click(self, button, l, c):
        case = self.cases[l][c]
        if button == 1:
            self.left_click(case)
        elif button == 3:
            self.right_click(case)
    
    def left_click(self, case):
        if case.revealed:
            self.spread(case)
        else:
            if case.flag:
                self.remove_flag(case)
            else:
                self.add_flag(case)

    def right_click(self, case):
        if not case.revealed and not case.flag:
            self.reveal(case)

    def add_flag(self, case):
        case.draw(MIDDLE_GREY)
        flag = pygame.image.load('assets/flag.png')
        flag = pygame.transform.scale(flag, (0.8*self.case_width, 0.8*self.case_width))
        flag_rect = flag.get_rect()
        flag_rect.centerx = case.x + self.case_width // 2
        flag_rect.centery = case.y + self.case_width // 2
        self.game.screen.blit(flag, flag_rect)
        self.game.update_bomb_counter(-1)
        case.flag = True
    
    def remove_flag(self, case):
        case.draw(LIGHT_GREY)
        case.flag = False
        self.game.update_bomb_counter(1)

    def print_number(self, case, nb):
        if nb == 1:
            number = self.font.render(str(nb), 1, BLUE)
        elif nb == 2:
            number = self.font.render(str(nb), 1, DARK_GREEN)
        elif nb == 3:
            number = self.font.render(str(nb), 1, RED)
        else:
            number = self.font.render(str(nb), 1, BLACK)

        number_rect = number.get_rect()
        number_rect.centerx = case.x + self.case_width // 2
        number_rect.centery = case.y + self.case_width // 2
        self.game.screen.blit(number, number_rect)

    def reveal(self, case):
        if not case.revealed:
            case.revealed = True
            self.nb_cases_revealed += 1
            if self.nb_cases_revealed == 1:
                self.define_bomb(case)
                self.game.start()
            if self.nb_cases_revealed == self.nb_cases_to_reveal:
                self.win = True
                self.game_over()
            case.draw(MIDDLE_GREY)
            if case.bomb:
                bomb = pygame.image.load('assets/bomb.png')
                bomb = pygame.transform.scale(bomb, (0.8*self.case_width, 0.8*self.case_width))
                bomb_rect = bomb.get_rect()
                bomb_rect.centerx = case.x + self.case_width // 2
                bomb_rect.centery = case.y + self.case_width // 2
                self.game.screen.blit(bomb, bomb_rect)
                self.loose = True
                self.game_over()
            else:
                nb_bomb = self.see_bomb(case)
                if nb_bomb > 0:
                    self.print_number(case, nb_bomb)
                else:
                    neighbours = self.select_neighbours(case)
                    for neighbour in neighbours:
                        self.reveal(self.cases[neighbour.l][neighbour.c])

    def spread(self, case):
        if not case.bomb:
            nb_flag = self.see_flag(case)
            nb_bomb = self.see_bomb(case)
            if nb_flag == nb_bomb:
                neighbours = self.select_neighbours(case)
                for neighbour in neighbours:
                    case = self.cases[neighbour.l][neighbour.c]
                    if not case.flag:
                        self.reveal(case)

    def game_over(self):
        for l in self.cases:
            for c in l:
                if self.win and c.bomb and not c.flag: 
                    self.right_click(c)
                elif self.loose:
                    self.reveal(c)
        self.game.game_over()

    def select_neighbours(self, case):
        L = []
        for i in range(3):
            try:
                if case.l-1 >= 0 and case.c-1+i >= 0:
                    neighbour = self.cases[case.l-1][case.c-1+i]
                    L.append(neighbour)
            except IndexError as e:
                pass
            try:
                if case.c-1+i >= 0:
                    neighbour = self.cases[case.l+1][case.c-1+i]
                    L.append(neighbour)
            except IndexError as e:
                pass
        try:
            if case.c-1 >= 0:
                neighbour = self.cases[case.l][case.c-1]
                L.append(neighbour)
        except IndexError as e:
            pass
        try:
            neighbour = self.cases[case.l][case.c+1]
            L.append(neighbour)
        except IndexError as e:
            pass

        return L
