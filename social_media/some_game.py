import random
import json

#agents
class agents:
    def __init__(self, name, sign):
        self.name = name
        self.sign = sign
        self.data = [0 for _ in range(9)]
        self.agent_avail_boxes = []
        self.agent_boxes = []
        self.current_result = 4

#Clearing the agents boxes that are used.
    def clear(self):
        self.agent_boxes = []

#Looks for any available indexxx values availablle in local grid
#reuns -1 when finds nothing(important)
    def lookup(self, local_grid):
        self.agent_avail_boxes = []
        grid_index = 0
        for value in local_grid:
            if not value:
                self.agent_avail_boxes.append(grid_index)
            
            grid_index += 1

        if len(self.agent_avail_boxes) == 0:
            return -1

        return 1

#an agent evaluates the board and updates its "data"
    def evaluate(self):
        counted = 1
        length = len(self.agent_boxes)
        if self.current_result == 1:
            for value in self.agent_boxes:
                marks = round((counted/length), 2)
                self.data[value] += marks
                counted += 1

        elif self.current_result == 2:
            for value in self.agent_boxes:
                marks = round((-(counted/length)), 2)
                self.data[value] += marks
                counted += 1

        elif self.current_result == 3:
            for value in self.agent_boxes:
                marks = ((counted/length) / 2)
                self.data[value] += marks
                counted += 1

#Claclates which move to use next
    def calculate(self):
        epsilon = max(0.0, 1.0 - (loop/255168))


        if random.random() <= epsilon:
            assump = random.choice(self.agent_avail_boxes)

        else:
            assump = self.agent_avail_boxes[0]
            for index in self.agent_avail_boxes:
                 if self.data[index] > self.data[assump]:
                    assump = index
                

        self.agent_boxes.append(assump)
        return assump

#checks for if its a winner
    def winner(self, winning_streak):
        if len(self.agent_boxes) >= 3:
            for pos in winning_streak:
                if set(pos).issubset(self.agent_boxes):
                    return 1
        
        return 0

#checks the boards for any special events
#like a win or lose
def checkup():
        global match, result, log, Local_grid, loop
        if result[0] == 1:
            log.append("Agent1 won!")
            loop +=1
            Local_grid = ["" for _ in range(9)]
            agent_1.current_result = 1
            agent_2.current_result = 2
            agent_1.evaluate()
            agent_2.evaluate()
            agent_1.clear()
            agent_2.clear()
            match = False

            return 1
            

        elif result[1] == 1:
            log.append("Agent2 won!")
            loop += 1
            Local_grid = ["" for _ in range(9)]
            agent_1.current_result = 2
            agent_2.current_result = 1
            agent_1.evaluate()
            agent_2.evaluate()
            agent_1.clear()
            agent_2.clear()
            match = False

            return 1


        elif result[2] == True:
            if loop % 10000 == 0:
                print(loop)
                print("Draw!")

            log.append("Draw!")
            loop += 1
            Local_grid = ["" for _ in range(9)]
            agent_1.current_result = 3
            agent_2.current_result = 3
            agent_1.evaluate()
            agent_2.evaluate()
            agent_1.clear()
            agent_2.clear()
            match = False

            return 1

        else:
            return -1

#sets the turn of a bot dynamically
def dynamic_move():
    global last_result
    last_result = log[-1]

    if last_result == "Agent1 won!":
        return 1
    elif last_result == "Agent2 won!":
        return 2
    elif last_result == "Draw!":
        return random.choice([1, 2])
    
#Pre-defined winning streaks as finding every possible wins at start or... everytime? is just waste of time
winning_streak = [[0, 1, 2], [0, 4, 8], [0, 3, 6],[3, 4, 5], 
               [2, 4, 6], [1, 4, 7], [6, 7, 8], [2, 5, 8]]


#Creates two bots/agents
agent_1 = agents("Bot_1", "X")
agent_2 = agents("Bot_2", "O")

#creates loca grid which is accessed by both of the bots
Local_grid = ["" for _ in range(9)]

#logs every subset of 0th to 255168th wins, lose and draws
log = []

#loop variable for knowning the current mactch number
loop = 0

#play
def play(to_move):
        global result, counter, Local_grid, checker_play

        counter = 0

        play_loop = True
        checker_play = 0
        while play_loop:
            if to_move == 1 or to_move == 3:
                Move_lookup = agent_1.lookup(Local_grid)

                if Move_lookup != -1:
                    Local_grid[agent_1.calculate()] = agent_1.sign

                result = (agent_1.winner(winning_streak), 0, False)
                checkup_ = checkup()

                play_loop = False

                to_move = 3

                if checkup_ == 1:
                    return -1.5

            for val in Local_grid:
                if not val:
                    counter += 1
            
            if counter == 0:
                result = (0, 0, True)
            
                checkup()

                return -1.5

            else:

                pass

            if checker_play == 1:
                break
                

            if to_move == 2 or to_move == 3:
                Move_lookup_2 = agent_2.lookup(Local_grid)
                if Move_lookup_2 != -1:
                    Local_grid[agent_2.calculate()] = agent_2.sign

                result = (0, agent_2.winner(winning_streak), False)

                checkup_ = checkup()

                to_move = 3

                if checker_play == 0:
                    checker_play = 1

                if checkup_ == 1:
                    return -1.5

#mian game loop, every function, and var are used here
for _ in range(255168):
    match = True

    #for checking if its first match 
    match_nloop = True

    #to_move is used by play; it is used for knowing which playes has to move.
    #by default to_move is 1 
    to_move = 1

    if loop >= 1:
        to_move = dynamic_move()
    
    while match:


        if match_nloop or loop == 0:
            play(to_move)
            match_nloop = False

        else:

            place_holder = play(to_move)

            if place_holder == -1.5:
                break






print("Match Ended: 255168 !")

#saving logs and updated "data" of both agents
result_1 = {
    1 : agent_1.data[0],
    2 : agent_1.data[1],
    3 : agent_1.data[2],
    4 : agent_1.data[3],
    5 : agent_1.data[4],
    6 : agent_1.data[5],
    7 : agent_1.data[6],
    8 : agent_1.data[7],
    9 : agent_1.data[8],
}

#https://www.youtube.com/watch?v=dQw4w9WgXcQ

result_2 = {
    1 : agent_2.data[0],
    2 : agent_2.data[1],
    3 : agent_2.data[2],
    4 : agent_2.data[3],
    5 : agent_2.data[4],
    6 : agent_2.data[5],
    7 : agent_2.data[6],
    8 : agent_2.data[7],
    9 : agent_2.data[8],
}


print("Loaded data!")

result_overall = {
    "agent1": result_1,
    "agent2": result_2
}

text = "results_dynamic.json"
res = "results_dynamic_WID.txt"

print("Writing agent data, json.")

with open(text, "w") as dat:
    json.dump(result_overall, dat, indent = 4)

print("Json writing completed!")

print("Writing logs")

times = 1
with open(res, "w") as res_:
    for data in log:
        if times == 1:
            res_.write(data)
            times = -1
        res_.write("\n" + data)

print("Written logs")

print("Exiting!")
