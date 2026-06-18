from tkinter import *
from tkinter import messagebox

# Classe Algorithmes (simplifiée, basée sur le premier code)
class Algorithmes:
    def __init__(self, taille=6):
        self.taille = taille
        self.board = [[0 for _ in range(taille)] for _ in range(taille)]
        self._init_positions_defaut()
        self.turn = 1  # 1 = joueur 1 (white), 2 = joueur 2 (black)
        self.selected = None
        self.pion_deplace = None
        self.etape = "selection"

    def _init_positions_defaut(self):
        if self.taille == 6:
            self.board[0][3] = 1
            self.board[2][5] = 1
            self.board[3][0] = 2
            self.board[5][2] = 2

    def selection_valide(self, i, j):
        joueur = self.turn
        if not (0 <= i < self.taille and 0 <= j < self.taille):
            return False
        if self.board[i][j] != joueur:
            return False
        if not self._pion_peut_bouger(i, j):
            return False
        self.selected = (i, j)
        return True

    def _pion_peut_bouger(self, i, j):
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        for di, dj in directions:
            for distance in range(1, self.taille):
                new_i = i + di * distance
                new_j = j + dj * distance
                if self._chemin_libre(i, j, new_i, new_j):
                    return True
        return False

    def deplacement(self, new_i, new_j):
        if not self.selected:
            return False, "Aucune pièce sélectionnée"

        old_i, old_j = self.selected
        joueur = self.turn

        if self.etape == "selection":
            if self.board[new_i][new_j] == joueur:
                if self.selection_valide(new_i, new_j):
                    return True, "Pièce sélectionnée"
                else:
                    return False, "Sélection invalide"
            else:
                if not self._chemin_libre(old_i, old_j, new_i, new_j):
                    return False, "Déplacement invalide"
                else:
                    self.board[new_i][new_j] = joueur
                    self.board[old_i][old_j] = 0
                    self.pion_deplace = (new_i, new_j)
                    self.selected = (new_i, new_j)
                    self.etape = "tir"
                    return True, "Déplacement effectué, choisissez une case à bloquer"

        elif self.etape == "tir":
            pion_i, pion_j = self.pion_deplace
            if self.board[new_i][new_j] in [1, 2, 3]:  # Case occupée par amazone ou flèche
                return False, "Impossible de tirer sur une case occupée"
            else:
                if not self._chemin_libre(pion_i, pion_j, new_i, new_j):
                    return False, "Tir invalide"
                else:
                    self.board[new_i][new_j] = 3
                    self._changer_joueur()
                    return True, "Tir effectué, au joueur suivant"

        return False, "Action invalide"

    def _chemin_libre(self, old_i, old_j, new_i, new_j):
        if not (0 <= new_i < self.taille and 0 <= new_j < self.taille):
            return False
        if self.board[new_i][new_j] != 0:
            return False
        diff_i = new_i - old_i
        diff_j = new_j - old_j
        if diff_i != 0 and diff_j != 0 and abs(diff_i) != abs(diff_j):
            return False
        steps = max(abs(diff_i), abs(diff_j))
        if steps == 0:
            return False
        step_i = diff_i // steps if diff_i != 0 else 0
        step_j = diff_j // steps if diff_j != 0 else 0
        for k in range(1, steps):
            ci = old_i + k * step_i
            cj = old_j + k * step_j
            if self.board[ci][cj] != 0:
                return False
        return True

    def _changer_joueur(self):
        self.turn = 2 if self.turn == 1 else 1
        self.selected = None
        self.pion_deplace = None
        self.etape = "selection"

    def verifier_victoire(self):
        joueur = self.turn
        for i in range(self.taille):
            for j in range(self.taille):
                if self.board[i][j] == joueur:
                    if self._pion_peut_bouger(i, j):
                        return False
        return True

    def get_gagnant(self):
        return 2 if self.turn == 1 else 1

# Classe Player (basée sur le premier code, simplifiée)
class Player:
    def __init__(self, name, number):
        self.name = name
        self.number = number
        self.active = False
        self.winner = False

# Classe Jeu (basée sur le premier code, simplifiée, sans inutiles)
class Jeu:
    def __init__(self, fenetre, p1, p2, taille=6, first_player=1):
        self.fenetre = fenetre
        self.fenetre.title("Jeu des Amazones")
        self.logic = Algorithmes(taille)
        self.player1 = p1
        self.player2 = p2
        self.players = [Player(p1, 0), Player(p2, 1)]
        self.players[first_player-1].active = True
        self.joueur_actuel = p1 if first_player == 1 else p2
        self.tailleCase = 60
        self.canvas = Canvas(fenetre, width=self.logic.taille * self.tailleCase, height=self.logic.taille * self.tailleCase, bg="bisque3")
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self.clic)
        couleur = "red" if self.logic.turn == 1 else "blue"
        self.label_joueur = Label(fenetre, text=f"Joueur Actuel : {self.joueur_actuel} ({couleur})", font=("Helvetica", 14))
        self.label_joueur.pack()
        self.message_label = Label(fenetre, text="", fg="red", font=("Arial", 12))
        self.message_label.pack()
        self.dessinerPlateau()
        self.dessinerPieces()

    def dessinerPlateau(self):
        self.canvas.delete("all")
        t = self.logic.taille
        for row in range(t):
            for col in range(t):
                x1 = col * self.tailleCase
                y1 = row * self.tailleCase
                x2 = x1 + self.tailleCase
                y2 = y1 + self.tailleCase
                if (row + col) % 2 == 0:
                    couleur = "white"
                else:
                    couleur = "rosybrown"
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=couleur, outline="black")

    def dessinerPieces(self):
        self.canvas.delete("piece")
        couleurs = {1: "red2", 2: "blue", 3: "red"}
        for i in range(self.logic.taille):
            for j in range(self.logic.taille):
                piece = self.logic.board[i][j]
                if piece:
                    x1 = j * self.tailleCase
                    y1 = i * self.tailleCase
                    x2 = x1 + self.tailleCase
                    y2 = y1 + self.tailleCase
                    if piece == 3:
                        self.canvas.create_line(x1+5, y1+5, x2-5, y2-5, fill="red", width=3, tags="piece")
                        self.canvas.create_line(x2-5, y1+5, x1+5, y2-5, fill="red", width=3, tags="piece")
                    else:
                        self.canvas.create_oval(x1+5, y1+5, x2-5, y2-5, fill=couleurs[piece], outline="black", tags="piece")

    def clic(self, event):
        j = event.x // self.tailleCase
        i = event.y // self.tailleCase
        if self.logic.selection_valide(i, j):
            self.message_label.config(text="Pièce sélectionnée")
            return
        ok, msg = self.logic.deplacement(i, j)
        if not ok:
            self.message_label.config(text=msg)
            return
        self.message_label.config(text="")
        self.dessinerPlateau()
        self.dessinerPieces()
        self.joueur_actuel = self.player2 if self.logic.turn == 2 else self.player1
        couleur = "blue" if self.logic.turn == 2 else "red"
        self.label_joueur.config(text=f"Joueur Actuel : {self.joueur_actuel} ({couleur})")
        if self.logic.verifier_victoire():
            gagnant = self.logic.get_gagnant()
            winner_name = self.player2 if gagnant == 2 else self.player1
            messagebox.showinfo("Victoire", f"{winner_name} gagne !")
            self.reset_game()
            self.dessinerPlateau()
            self.dessinerPieces()

    def reset_game(self):
        self.logic = Algorithmes(self.logic.taille)
        self.players[0].active = True
        self.players[1].active = False

    def run(self):
        self.fenetre.mainloop()

root = Tk()
Jeu(root, "Joueur 1", "Joueur 2", taille=6, first_player=1).run()