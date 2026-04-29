import numpy as np
import matplotlib.pyplot as plt

class GameLoopCheck():
    
    ErrorLessStates = ['D000', 'MA0000100', 'MA0000001', 'MA0000000']

    def __init__(self):
        
        self.valid_pin_locs = np.arange(0, 25)
        self.valid_dice_choice = [0, 1]

    def pin_valid(self, pin_loc):

        return pin_loc in self.valid_pin_locs
    
    def dice_valid(self, dice_choice):

        return dice_choice in self.valid_dice_choice

def initial_board(style = '2535'):

        iBoard = np.int16(np.zeros((2, 26))) # Loc 0 is reserved for omitted Pin and 26 for born out Pins!

        Ls = [int(s_) for s_ in style]

        assert np.sum(Ls) == 15, "OY OY OY, there are 15 pins!"

        # Player 1 Initializations:

        iBoard[0, 1] = Ls[0]
        iBoard[0, 12] = Ls[1]
        iBoard[0, 17] = Ls[2]
        iBoard[0, 19] = Ls[3]

        # Player 2 Initializations:

        iBoard[1, 24] = Ls[0]
        iBoard[1, 13] = Ls[1]
        iBoard[1, 8] = Ls[2]
        iBoard[1, 6] = Ls[3]

        return np.int64(iBoard)

class BGGB_CV():

    # Game Variables:

    PlyrsLkUP = np.array([np.arange(26), np.arange(26)[::-1]])
    WOMB = 0
    GRAVE = 25
    ELDER_ZONE = 19
    PIN_Num = 15
    MAX_STATE_BOARD = 5
    PlyrsSym = ['x', 'o']

    # Plot Variables:

    MINIBRD_dict = {

        'characters': {'d': '|',
                        1: PlyrsSym[1],
                        -1: PlyrsSym[0],
                        0: '_',
                        2: '-'
        },

        'delimiters': [0, 7, 14],

        'all_in_row': 16,
        'half': 13

    }

    BRD = {
        'BoradLabels': [f'{l}\n{25 - l}' for l in np.arange(1, 13)[::-1]],
        'HLF_BRKR': 13,
        'DIRECTIONs': ['top', 'bottom', 'right', 'left'],
        'BRD_SIZE': (8, 16 / 3),
        'XLIMs': [0.5, 13.5],
        'YLIMs': [-1.5, 9.5],
    }

    

    HVLines = {
        'vlines': [0.5, 6.5, 12.5, 13.5],
        'hlines': [-1.5, -0.5, 4, 8.5, 9.5],
        'line_lw': 2,
        'vlims': [1 / 11, 10 / 11],
        'color': 'k',
    }

    PIN_Vs = {
        'Thickness': 6,
        'PlayerColors': ['y', 'b'],
        'AddBias': 0.5,
        'GRAVE_Bias': [1, 10, -1],
        'UpperBias': 8,
        'x_locs': np.concatenate((np.arange(1, BRD['HLF_BRKR'] + 1)[::-1], np.arange(1, BRD['HLF_BRKR'] + 1))),
    }

class BackGammonGameBorad():

    def __init__(self, style = '2535', board = None):

        if self._assigned_board_is_valid(board):

            self.current_board = board

        else:

            self.current_board = initial_board(style = style)

        self.next_board = self.current_board
        self.prev_board = self.current_board
        self.current_dice = [0, 0]
        self._todo_moves = []
        self._done_moves = []
        self.current_turn = np.random.randint(low = 0, high = 2)
        # self.current_player = self._current_player_()
        self.current_turn_end = True
        self.winner = None
        self.game_ongoing = True
        self.max_state_board_length = BGGB_CV.MAX_STATE_BOARD
        self.turn_number = 0

        # Status Parameters:

        self._current_state_ = []
        self.latest_state = []

        self.history_board = []

        print(f'Player {self._current_player_()} plays first.')

    def _current_player_(self):

        return BGGB_CV.PlyrsSym[self.current_turn]

    def _assigned_board_is_valid(self, board):

        if board is None:

            return False

        else:

            if type(board) not in [list, np.ndarray]:

                print("The data type of the assigned board is not valid!")

                return False
            
            else:

                if self.check_sum(board) and self.conflict_check(board):

                    return True
                
                else:

                    print("The assigned board is not valid!")

                    return False
            
    def conflict_check(self, board):

        return not np.any(np.logical_and(board[0, :], board[1, :]))
        
    def check_sum(self, board): # check if players have exactly 15 pins (in game and ongoing)

        return np.all([np.sum(plyr_brd) == BGGB_CV.PIN_Num for plyr_brd in board])

    def _dice_generate(self):

        return [np.random.randint(1, 7) for _ in range(2)]
    
    def _initial_move_buffers(self):

        self._todo_moves = []
        self._done_moves = []

        self.current_turn_end = False

    def _update_state_(self, in_ = None, req = 'D'):

        if in_ is None:

            if req in ['D', 'MA']:

                self._current_state_ = req           

        else:

            if in_ in ['0', '1']:

                self._current_state_ = self._current_state_ + in_

            else:
                
                if in_:

                    self._current_state_ = self._current_state_ + '0'

                else:

                    self._current_state_ = self._current_state_ + '1'

                return in_

    def _display_state_text_gen_(self):

        state_coding = {

            'D1': f'Player {self._current_player_()} has won the game!',
            'D01': f'Oops! play the current dice player {self._current_player_()} - it is {self.current_dice[0]} and {self.current_dice[1]}',
            'D001': f'No possible move of this dice :( (Current dice is {self.current_dice[0]} and {self.current_dice[1]})',
            'D000': f'Current Dice is {self.current_dice[0]} and {self.current_dice[1]} for player {self._current_player_()}',

            'MA1': f'Player {self._current_player_()} has won the game!',
            'MA01': f'No move is available!',
            'MA001': f'There is at least a pin out of the board',
            'MA0001': f'No such a pin!',
            'MA000011': f' Destination is out of board ...',
            'MA0000101': f'Bear-off overflow is not permitted yet!',
            'MA0000100': f'A pin of player {self._current_player_()} is born-off ...',
            'MA000001': f'Destination is occupied',
            'MA0000001': f'Move DONE! Remained moves: {self._todo_moves}',
            'MA0000000': f'An opponent\'s pin is killed',
        }

        return state_coding[self._current_state_]
    
    def _update_state_board(self):

        if len(self.latest_state) > self.max_state_board_length:

            self.latest_state.pop(0)

        self.latest_state.append(self._display_state_text_gen_())
        self._update_raw_score()
        self._current_state_ = []

    def show_state_board(self, ptr = None):

        print(f'Player x: {self.raw_score[0]} - Player o: {self.raw_score[1]} - Current Turn Player {BGGB_CV.PlyrsSym[self.current_turn]}')
        
        if ptr is None:

            for state in self.latest_state:

                print(state)

        else:

            try:

                print(self.latest_state[ptr])

            except:

                print(self.latest_state[-1])

    def _update_history_board(self):

        self.turn_number = self.turn_number + 1

        history_dict = {
            'turn_number': self.turn_number,
            'player': self.current_turn,
            'p_board': self.current_board,
            'moves': self._todo_moves,
        }

        self.history_board.append(history_dict)

    def _undone_dice_gen_(self):

        D_ = self.current_dice.copy()

        if self._is_dice_pair():

            self.undone_dices = [D_[0] for _ in range(4)]

        else:

            self.undone_dices = D_

    def DICE(self):

        self._update_state_(req = 'D')

        if self._update_state_(self.game_ongoing):

            if self._update_state_(self.current_turn_end):
                
                self._initial_move_buffers()

                self.current_dice = self._dice_generate()
                self._undone_dice_gen_()
                
                self._possible_moves_()

                # if not self._update_state_(len(self._todo_moves) > 0):
                if not self._update_state_(self._is_move_available()):

                    self._pass_turn_()

                self._update_history_board()

        self._update_state_board()

    def _is_move_available(self):

        self.all_move_in_turn = self._all_possible_moves_()

        return len(self.all_move_in_turn) > 0
    
    def _is_enemy_killable(self, dest):
    
        return self.current_board[1 - self.current_turn, dest] == 1 # Potential BUG!
    
    def _is_pin_available(self, orig):

        return self.current_board[self.current_turn, orig] > 0
    
    def _is_destination_available(self, dest):

        return self.current_board[1 - self.current_turn, dest] <= 1 # Potential BUG!

    def move_or_attack(self, orig_, DiceChoice = 0):

        self._update_state_(req = 'MA')
        self._update_win_loss_flag()
        self._possible_moves_()

        if self._update_state_(self.game_ongoing):

            # if DiceChoice >= len(self._todo_moves):
            if DiceChoice >= len(self.undone_dices):

                DiceChoice = len(self.undone_dices) - 1

            if self._update_state_(self._is_move_available()):

                PlyrNum = self.current_turn

                if self._update_state_(self._is_womb_free() or orig_ == 0):

                    # dest_ = orig_ + self._todo_moves[DiceChoice] # it should be very checked to be valid or not!
                    dest_ = orig_ + self.undone_dices[DiceChoice]

                    orig = BGGB_CV.PlyrsLkUP[PlyrNum, orig_]

                    if self._update_state_(self._is_pin_available(orig)):

                        if self._update_state_(dest_ < BGGB_CV.GRAVE):

                            dest = BGGB_CV.PlyrsLkUP[PlyrNum, dest_]

                            if self._update_state_(self._is_destination_available(dest)):

                                if self._update_state_(self._is_enemy_killable(dest)):

                                    self._kill_enemy(loc = dest)

                                self._move_pin(orig, dest)

                                self._update_turns(DiceChoice)

                        else:
                            
                            if self._update_state_(self.is_bearoff_permitted()):

                                if self.bearoff_overflow_valid(orig_):

                                    dest_ = BGGB_CV.GRAVE

                                if self._update_state_(dest_ == BGGB_CV.GRAVE):

                                    dest = BGGB_CV.PlyrsLkUP[PlyrNum, dest_]

                                    self._move_pin(orig, dest)
                                    self._update_turns(DiceChoice)

            self._update_raw_score()
            # self._update_win_loss_flag()

        self._update_state_board()

    def is_bearoff_permitted(self, PlyrNum = None):

        if PlyrNum is None:

            PlyrNum = self.current_turn

        return np.sum(self.current_board[PlyrNum, BGGB_CV.PlyrsLkUP[PlyrNum][:BGGB_CV.ELDER_ZONE]]) == 0

    def _update_turns(self, DiceChoice = None): # Real Potential BUG!

        self._update_win_loss_flag()

        # if len(self._todo_moves) == 1 or not self._is_dice_moves_possible():
        if len(self.undone_dices) == 1 or not self._is_dice_moves_possible():

            self.current_turn = 1 - self.current_turn
            self.current_turn_end = True

        if self._is_dice_moves_possible():

            # self._done_moves.append(self._todo_moves.copy()[DiceChoice])
            self._done_moves.append(self.undone_dices.copy()[DiceChoice])
            # self._todo_moves.pop(DiceChoice)
            self.undone_dices.pop(DiceChoice)
        
        self.prev_board = self.current_board.copy()
        self.current_board = self.next_board

    def _move_pin(self, orig, dest):

        PlyrNum = self.current_turn

        self.next_board[PlyrNum, orig] = self.next_board[PlyrNum, orig] - 1
        self.next_board[PlyrNum, dest] = self.next_board[PlyrNum, dest] + 1

    def _kill_enemy(self, loc):

        EnemyNum = 1 - self.current_turn

        self.next_board[EnemyNum, loc] = self.next_board[EnemyNum, loc] - 1
        self.next_board[EnemyNum, BGGB_CV.PlyrsLkUP[EnemyNum, 0]] = self.next_board[EnemyNum, BGGB_CV.PlyrsLkUP[EnemyNum, 0]] + 1
    
    def _update_raw_score(self):

        penalty_table = BGGB_CV.GRAVE - BGGB_CV.PlyrsLkUP

        self.raw_score = np.sum(penalty_table * self.current_board, axis = 1)
    
    def undo(self): # It doesn't work properly yet ...

        self.current_board = self.prev_board

    def _is_dice_pair(self):

        return self.current_dice.copy()[0] == self.current_dice.copy()[1]

    def _possible_moves_(self):

        self._todo_moves = self._update_possibilities_()

    def _is_womb_free(self):

        PlyrNum = self.current_turn

        return self.current_board[PlyrNum, BGGB_CV.PlyrsLkUP[PlyrNum, BGGB_CV.WOMB]] == 0
        
    def _current_turn_pin_locs(self):

        PlyrNum = self.current_turn
        PlyrBoard = self.current_board[PlyrNum, BGGB_CV.PlyrsLkUP[PlyrNum, :]]

        return np.where(PlyrBoard > 0)[0]
    
    def is_loc_free(self, orig_, dest_, PlyrNum = None):

        if PlyrNum is None:

                PlyrNum = self.current_turn

        if dest_ < BGGB_CV.GRAVE - 1:

            return self.current_board[1 - PlyrNum, BGGB_CV.PlyrsLkUP[PlyrNum, dest_]] < 2
            
        elif self.is_bearoff_permitted():

            return dest_ == BGGB_CV.GRAVE or self.bearoff_overflow_valid(orig_)
                
    def _is_very_end_board(self, orig_):

        PlyrBoard = self.current_board[self.current_turn, BGGB_CV.PlyrsLkUP[self.current_turn, :]]

        return np.sum(PlyrBoard[BGGB_CV.ELDER_ZONE : orig_]) == 0
                
    def bearoff_overflow_valid(self, orig_):

        return self.is_bearoff_permitted() and self._is_very_end_board(orig_)

    def _update_win_loss_flag(self):

        for PlyrNum in range(2):

            if self.raw_score[PlyrNum] == 0:

                self.game_ongoing = False
                self.winner = PlyrNum
                self.winner_name = BGGB_CV.PlyrsSym[PlyrNum]

    def _is_dice_moves_possible(self):

        # dice_moves = self._todo_moves.copy()
        dice_moves = self.undone_dices.copy()

        if self._is_womb_free():

            # check other locs

            ct_pin_locs = self._current_turn_pin_locs()

            for dice_move in dice_moves:

                for ct_pin_loc in ct_pin_locs:

                    if self.is_loc_free(ct_pin_loc, dice_move + ct_pin_loc):

                        return True

        else:

            for dice_move in dice_moves:

                if self.is_loc_free(BGGB_CV.WOMB, dice_move):

                    return True

        self._pass_turn_()
                
        return False
    
    def _pass_turn_(self):

        self.current_turn = 1 - self.current_turn
        self.current_turn_end = True

        self._initial_move_buffers()
    
    # plot functions and utils

    def plot_board(self, ax = None, xlims = BGGB_CV.BRD['XLIMs'], ylims = BGGB_CV.BRD['YLIMs'], 
                   vlines = BGGB_CV.HVLines['vlines'], hlines = BGGB_CV.HVLines['hlines'], line_lw = BGGB_CV.HVLines['line_lw']):

        if ax == None:

            fig, ax = plt.subplots(1, 1, figsize = BGGB_CV.BRD['BRD_SIZE'])

        for loc in range(self.current_board.shape[-1]):

            for PlyrNum in range(2):

                if self.current_board[PlyrNum, loc]:

                    pin_in_loc = self.current_board[PlyrNum, loc]

                    for pin_c in range(pin_in_loc):

                        x, y = self._pin_locator(loc, pin_c, PlyrNum)

                        ax.scatter(x, y, color = BGGB_CV.PIN_Vs['PlayerColors'][PlyrNum], lw = BGGB_CV.PIN_Vs['Thickness'])

        ax.set_xlim(xlims)
        ax.set_ylim(ylims)

        for vline in vlines:

            ax.axvline(vline, ymax = BGGB_CV.HVLines['vlims'][1], ymin = BGGB_CV.HVLines['vlims'][0], color = BGGB_CV.HVLines['color'], lw = line_lw)

        for hline in hlines:

            ax.axhline(hline, color = BGGB_CV.HVLines['color'], lw = line_lw)

        for direction in BGGB_CV.BRD['DIRECTIONs']:

            ax.spines[direction].set_visible(False)

        ax.set_xticks(np.arange(np.min(BGGB_CV.PIN_Vs['x_locs']), np.max(BGGB_CV.PIN_Vs['x_locs'])), BGGB_CV.BRD['BoradLabels'], rotation = 0)
        ax.set_yticks([])

        plt.show()

    def _pin_locator(self, board_loc, pin_column, PlyrNum, GRAVE_bias = BGGB_CV.PIN_Vs['GRAVE_Bias'], AddBias = BGGB_CV.PIN_Vs['AddBias']):

        pin_in_game = True
        PlyrLocBoard = BGGB_CV.PlyrsLkUP[PlyrNum, board_loc]

        if PlyrLocBoard == BGGB_CV.GRAVE:

            pin_in_game = False

        if pin_in_game:

            y = self._y_locs(PN = pin_column, UD = int(board_loc / BGGB_CV.BRD['HLF_BRKR']), AddBias = AddBias)
            x = self._x_locs(board_loc)

        else:

            y = GRAVE_bias[1] * PlyrNum + GRAVE_bias[2]
            x = GRAVE_bias[0] + pin_column * AddBias

        return x, y
        

    def _x_locs(self, loc):
            
            if loc == BGGB_CV.WOMB or loc == BGGB_CV.GRAVE:

                return BGGB_CV.BRD['HLF_BRKR']
            
            else:

                return BGGB_CV.PIN_Vs['x_locs'][loc]


    def _y_locs(self, PN, UD, AddBias, UBias = BGGB_CV.PIN_Vs['UpperBias']):

        AddCoeff = -1 * int((UD - 0.5) * 2)

        return UD * UBias + AddCoeff * PN * AddBias
    
    # Minimal Plot views :/

    def _diff_board_array_gen_(self):

        brd_u = self.current_board[:, :BGGB_CV.BRD['HLF_BRKR']][::-1, ::-1]
        brd_d = self.current_board[:, BGGB_CV.BRD['HLF_BRKR']:][::-1, :]

        return [brd_u[0] - brd_u[1], brd_d[0] - brd_d[1]]

    def _board_minimal_matrix_form_gen_(self, null_line_number = 1):

        self._diff_board_array_ = self._diff_board_array_gen_()

        max_loc = np.max(np.abs(self._diff_board_array_[:12]))

        board_plt_matrix = []
        self.bornoff_pins = [0, 0]

        for si, brd_side in enumerate(self._diff_board_array_):

            brd_side_single = np.zeros((max_loc + null_line_number, 13))

            for li, loc in enumerate(brd_side):

                if loc != 0:

                    loc_a = np.abs(loc)

                    for pin_i in range(loc_a):

                        if li != 12:

                            brd_side_single[pin_i, li] = np.sign(loc)

                        else:

                            if -2 * si + 1 == np.sign(loc):
                                
                                self.bornoff_pins[si] = self.bornoff_pins[si] + 1

                            else:

                                brd_side_single[1 + pin_i, li] = np.sign(loc)

            if si == 1:

                brd_side_single = brd_side_single[::-1, :]
                
            board_plt_matrix.append(brd_side_single)

        return np.int16(np.concatenate(board_plt_matrix))
    
    def _line_generator_(self, line_list, delimiter = BGGB_CV.MINIBRD_dict['delimiters'], all_in = BGGB_CV.MINIBRD_dict['all_in_row'], simple = False):

        line_str = ''

        if len(line_list) != BGGB_CV.MINIBRD_dict['half']:

            return line_str
        
        else:

            if not simple:

                line_ctr = 0

                for one_in in range(all_in):

                    if one_in in delimiter:

                        line_str = line_str + self._char_generator('d')

                    else:

                        line_str = line_str  + ' ' + self._char_generator(line_list[line_ctr]) + ' '
                        line_ctr = line_ctr + 1

            else:

                line_str = line_str + ' '

                for line_char in line_list:

                    # line_str = line_str  + ' ' + self._char_generator(line_list[line_ctr]) + ' '
                    line_str = line_str + self._char_generator(line_char)

            return line_str

    def _char_generator(self, char_in):

        return BGGB_CV.MINIBRD_dict['characters'][char_in]

    def _minimal_board_string_gen_(self):

        minimal_matrix_board = self._board_minimal_matrix_form_gen_()

        self.minimal_view = ''

        for line_i, sample_line in enumerate(minimal_matrix_board):

            self.minimal_view = self.minimal_view + '\n' + self._line_generator_(sample_line)

        self.minimal_view = self.minimal_view + '\n' + f'Player {self._current_player_()}\'s turn - Dice: {self._todo_moves}, {self.undone_dices} - Done Moves: {self._done_moves}' + '\n' + f'Born-off pins: x: {self.bornoff_pins[1]} - o: {self.bornoff_pins[0]}'

    def _show_minimal_board_plot(self):

        self._minimal_board_string_gen_()

        print(self.minimal_view)

    # All possible Moves...

    def _all_possible_moves_(self):

        dice_moves = self.undone_dices.copy()

        all_possible_moves = []

        if self._is_womb_free():

            # check other locs

            ct_pin_locs = self._current_turn_pin_locs()

            for dice_move in dice_moves:

                move_allowed = False

                for ct_pin_loc in ct_pin_locs:

                    if self.is_loc_free(ct_pin_loc, dice_move + ct_pin_loc):

                        all_possible_moves.append([ct_pin_loc, dice_move])

        else:

            for dice_move in dice_moves:

                if self.is_loc_free(0, dice_move):

                    all_possible_moves.append([ct_pin_locs, dice_move])

        return all_possible_moves
    
    def _update_possibilities_(self):

        all_dices_possible = []

        self.all_move_in_turn = self._all_possible_moves_()

        if len(self.all_move_in_turn) > 0:

            all_ = np.unique([move_pair[1] for move_pair in self.all_move_in_turn])

            if len(all_) == 2:

                all_dices_possible = [all for all in all_]

            elif self._is_dice_pair() and len(all_) == 1:

                all_dices_possible = [all_[0] for _ in range(4)]

            else:

                all_dices_possible = [all_[0]]

        return all_dices_possible