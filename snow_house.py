import random

def main():
    world = load_world("snow_house.txt")
    while True:
        open_count = add_snow(world)
        if open_count == 0:
            break
        print_world(world)
        drop_snow(world)

def load_world(filename):
    world = []
    with open(filename) as file:
        for line in file:
            line = line.strip('\n')
            world.append(list(line))
    max_length = len(max(world, key=len))
    for line in world:
        line += [' '] * max(max_length - len(line), 0)
    return world

def add_snow(world, chance=0.1):
    top_index = 0
    open_count = 0
    for i, v in enumerate(world[top_index]):
        if v==' ':
            open_count += 1
            if random.random()<chance:
                world[top_index][i] = '*'
    return open_count
    
def print_world(world):
    print()
    for line in world:
        print(''.join(line))

def drop_snow(w, side_chance=0.3):
    nr_lines = len(w)
    for y in reversed(range(nr_lines-1)):
        length = len(w[y])
        for x, v in enumerate(w[y]):
            for d in [0, -1, 1, -2, 2]:
                if (w[y][x] == '*' and 
                    w[y+1][x] != '#' and
                    0 <= x+d <= length-1 and  
                    w[y+1][x+d] == ' '):
                    if d == 0 or random.random()<side_chance:
                        w[y][x], w[y+1][x+d] = w[y+1][x+d], w[y][x]
            

main()    
