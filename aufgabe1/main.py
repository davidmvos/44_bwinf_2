import os, sys
import numpy as np

from queue import PriorityQueue
import copy

class Tile:
    def __init__(self):
        self.type = "?"
    def __repr__(self):
        return "?"
    def __str__(self):
        return "?"

class EmptyTile(Tile):
    def __init__(self):
        self.type = "."
    def __repr__(self):
        return "."
    
    def __str__(self):
        return "."

class Connection(Tile):
    def __init__(self, type, id):
        self.type = type
        self.id = id
        self.is_bridge = False
            
    def __repr__(self):
        #if self.is_bridge: return "x"
        return self.type
    
    def __str__(self):
        return self.type

class Plate(Tile):
    def __init__(self):
        self.type = "o"
    def __repr__(self):
        return "o"
    
    def __str__(self):
        return "o"
    
class Figure:
    def __init__(self, tiles:np.array, bridges:list[int]):
        self.tiles = tiles
        self.bridges = bridges

            
    
    @classmethod
    def from_input_file(cls, lines:list[str], rows:int, cols:int):
        
        
        def find_bridge(c:tuple, tiles:np.array[Tile]):     
            x:Connection = tiles[c[1], c[0]]
            if x.type == "-":
                a = (c[0]+1, c[1])
                b = (c[0]-1, c[1])
            elif x.type == "|":
                a = (c[0], c[1]+1)
                b = (c[0], c[1]-1)
            else: 
                raise ValueError(c, "ist keine Verbindung!")
            q = PriorityQueue()
            q.put(a)
            visited = []
            while not q.empty():
                v = q.get()
                
                up, down, left, right = (None, None, None, None)
                try:
                    if tiles[v[1]-1, v[0]].type == "|":
                        if tiles[v[1]-1, v[0]].id != x.id:
                            up = (v[0], v[1]-2)
                except IndexError:
                    up = None
                    
                try:
                    if tiles[v[1]+1, v[0]].type == "|":
                        if tiles[v[1]+1, v[0]].id != x.id:
                            down = (v[0], v[1]+2)
                except IndexError:
                    down = None
                    
                try:
                    if tiles[v[1], v[0]-1].type == "-":
                        if tiles[v[1], v[0]-1].id != x.id:
                            left = (v[0]-2, v[1])
                except IndexError:
                    left = None

                try:
                    if tiles[v[1], v[0]+1].type == "-":
                        if tiles[v[1], v[0]+1].id != x.id:
                            right = (v[0]+2, v[1])
                except IndexError:
                    right = None

                visited.append(v)
                for el in (up, down, left, right):
                    if el not in visited and el != None:
                        q.put(el)
                    if el == b:
                        return False
                    
            return True
                
            
        
        tiles = np.full((rows*2-1, cols*2-1), Tile() )
        bridges = []
        
        connections = []
                
        id = 0
        for i in range(len(lines)):
            el = lines[i]
            for j in range(len(el)):
                match el[j]:
                    case ".":
                        tiles[i, j] = EmptyTile()
                    case "o":
                        tiles[i, j] = Plate()
                    case "-":
                        tiles[i, j] = Connection("-", id)
                        connections.append((j, i))
                        id += 1
                    case "|":
                        tiles[i, j] = Connection("|", id)
                        connections.append((j,i))
                        id += 1
        
        for element in connections:
            bridge = find_bridge(element, tiles)
            tiles[element[1], element[0]].is_bridge = bridge
            bridges.append((element, tiles[element[1], element[0]]))
                        
                        
                        
                        
        return cls(tiles=tiles, bridges=bridges)      
                        
    def normalize(self):
        print(self.tiles[0::, 0])        
                



def main(pFileName:str):
    fig_a, fig_b = read_and_parse_input_file(pFileName=pFileName)
    fig_a.normalize()    



def read_and_parse_input_file(pFileName:str):
    with open(os.path.join(os.getcwd(),"aufgabe1", "eingabe", f"{pFileName}.txt"), "r") as f:
        columns_a, rows_a  = [int(n) for n in f.readline().split(" ")[0:2]]
        
        fig_a_input = [] 
        for i in range(2*rows_a -1):
            fig_a_input.append(f.readline()[0:2*columns_a-1] )
        f.readline()
        
        
        columns_b, rows_b  = [int(n) for n in f.readline().split(" ")[0:2]]
        fig_b_input = [] 
        for i in range(2*rows_b -1):
            fig_b_input.append(f.readline()[0:2*columns_b-1])
        f.close()
    
    """print()
    
    print("\n".join(fig_a_input))
    print()

    print("\n".join(fig_b_input))
    print() """
    
    fig_a = Figure.from_input_file(fig_a_input, rows_a, columns_a)
    fig_b = Figure.from_input_file(fig_b_input, rows_b, columns_b)
    
    return (fig_a, fig_b)    
    
        
        


if __name__ == "__main__":
    main("beispiel00")