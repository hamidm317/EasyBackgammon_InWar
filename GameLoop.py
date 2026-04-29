from WarTimeBackGammon import BackGammonGameBorad as BG_brd
from WarTimeBackGammon import GameLoopCheck

Game = BG_brd()
# Game._show_minimal_board_plot()

GLC = GameLoopCheck()

while Game.game_ongoing:

    turn_valid = Game.current_turn

    # player = Game._current_player_()

    Game.DICE()
    Game._show_minimal_board_plot()

    if Game._is_move_available():

        ctrl_ctr = 0

        if Game.current_turn == turn_valid:

            while Game._is_move_available() and ctrl_ctr < 20 and Game.game_ongoing:

                Game._possible_moves_()

                print("Enter the Pin location number:")
                pin_location = int(input())

                if GLC.pin_valid(pin_location):

                    print("Enter the dice choice:")
                    dice_choice = int(input())

                    if GLC.dice_valid(dice_choice):

                        Game.move_or_attack(orig_ = pin_location, DiceChoice = dice_choice)
                        Game._show_minimal_board_plot()

                ctrl_ctr = ctrl_ctr + 1

print(f"Game is ended and player {Game.winner_name} has won!")