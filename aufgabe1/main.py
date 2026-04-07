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
        self.flipped = False
            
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
    def __init__(self, tiles:np.array, bridges:list[int]|set[int]|tuple[int]):
        self.tiles = tiles
        self.bridges = set(bridges)

            
    
    @classmethod
    def from_input_file(cls, lines:list[str], rows:int, cols:int):
        
        
        def find_bridge(c:tuple, tiles:np.array[Tile]) -> bool:     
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
            while q.qsize() > 0:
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
                        
                        
                        
                        
        return cls(tiles=tiles, bridges=set(bridges))      
                        
    def normalize(self) -> None:
        self.tiles:np.array = Figure._normalize(copy.deepcopy(self.tiles))
        
        self.bridges = []
        
        for element in copy.deepcopy(self.tiles).flatten():
            if element.type == "|" or element.type == "-":
                if element.is_bridge:
                    self.bridges.append(element.id)
        self.bridges:set = set(self.bridges)
        # FIXME: Nach dem normalisieren die koordinaten der Brücken neu berechnen!
    
    def _normalize(arr) -> np.array:
        
        def slice_empty(slice_:np.array|list[Tile]) -> bool:
            for element in slice_.flat:
                if element.type != ".":
                    return False
            return True

        arr = arr.copy()

        while arr.shape[1] > 0 and slice_empty(arr[:, :1]):
            arr = arr[:, 1:]
        
        while arr.shape[1] > 0 and slice_empty(arr[:, -1:]):
            arr = arr[:, :-1]

        while arr.shape[0] > 0 and slice_empty(arr[:1, :]):
            arr = arr[1:, :]
            
        while arr.shape[0] > 0 and slice_empty(arr[-1:, :]):
            arr = arr[:-1, :]
        
        return arr
            
    def permutate(self):
        pass
    

    def flipBridge(self, bridge:tuple, plate:tuple) -> np.array:
        
        bridge_element:Connection = self.tiles[bridge[1], bridge[0]]
        plate_element:Plate = self.tiles[plate[1], plate[0]]
        
        mirror_mode = bridge_element.type
        
        empty_tiles = np.full(self.tiles.shape, EmptyTile())
        
        tiles_copy = copy.deepcopy(self.tiles)
        
        width = len(empty_tiles[0])
        height = len(empty_tiles)
        
        x = bridge_element
        
        q = PriorityQueue()
        
        q.put(plate)
        
        visited = []
        
        while q.qsize() > 0:
            v = q.get()
            
            empty_tiles[v[1], v[0]] = tiles_copy[v[1], v[0]]
            
            up, down, left, right = (None, None, None, None)
            try:
                if tiles_copy[v[1]-1, v[0]].type == "|":
                    empty_tiles[v[1]-1, v[0]] = tiles_copy[v[1]-1, v[0]]
                    if tiles_copy[v[1]-1, v[0]].id != x.id:
                        
                        up = (v[0], v[1]-2)
            except IndexError:
                up = None
                
            try:
                if tiles_copy[v[1]+1, v[0]].type == "|":
                    empty_tiles[v[1]+1, v[0]] = tiles_copy[v[1]+1, v[0]]
                    if tiles_copy[v[1]+1, v[0]].id != x.id:
                        down = (v[0], v[1]+2)
            except IndexError:
                down = None
                
            try:
                if tiles_copy[v[1], v[0]-1].type == "-":
                    empty_tiles[v[1], v[0]-1] = tiles_copy[v[1], v[0]-1]
                    if tiles_copy[v[1], v[0]-1].id != x.id:
                        left = (v[0]-2, v[1])
            except IndexError:
                left = None

            try:
                if tiles_copy[v[1], v[0]+1].type == "-":
                    empty_tiles[v[1], v[0]+1] = tiles_copy[v[1], v[0]+1]
                    if tiles_copy[v[1], v[0]+1].id != x.id:
                        right = (v[0]+2, v[1])
            except IndexError:
                right = None

            visited.append(v)
            
            for element in (up, down, left, right):
                if element != None and element not in visited:
                    q.put(element)
        
        
        empty_tiles = np.pad(empty_tiles, pad_width=((height, height), (width, width)), mode="constant", constant_values=EmptyTile())
        tiles_copy = np.pad(copy.deepcopy(self.tiles), pad_width=((height, height), (width, width)), mode="constant", constant_values=EmptyTile())
        
        flip_x = bridge[0] + width
        flip_y = bridge[1] + height
        
        flipped_tiles = np.full(empty_tiles.shape, Tile())
        
        
        
        # TODO: Nesting entfernen
        # Erstellen vom geflippten Teilfigur
        for y in range(3*height):
            for x in range(3*width):
                element:Tile = empty_tiles[y, x]
                if element.type == ".":
                    continue
                
                dx = (x - flip_x) * 2
                dy = (y - flip_y) * 2
                
                if mirror_mode == "-": 
                    flipped_tiles[y-dy, x] = element
                    
                    if tiles_copy[y-dy, x].type != "." and dy>0: # flip wird im original blockiert
                        return False

                else:
                    flipped_tiles[y, x-dx] = element
                    
                    if tiles_copy[y, x-dx].type != "." and dx>0: # flip wird im original blockiert
                        return False

        
                    
        flipped_tiles[bridge[1] + height, bridge[0] + width].flipped = not tiles_copy[bridge[1] + height, bridge[0] + width].flipped
        
        
        # Tatsächliches Flippen
        for y in range(3*height):
            for x in range(3*width):
                if empty_tiles[y, x].type != ".":
                    tiles_copy[y, x] = EmptyTile()
                
                if flipped_tiles[y, x].type != "?":
                    tiles_copy[y, x] = flipped_tiles[y, x]
        
        
        
        
        # print(empty_tiles)
        # print(flipped_tiles)
        # print(tiles_copy)
        return Figure._normalize(tiles_copy)
          



def main(pFileName:str):
    fig_a, fig_b = read_and_parse_input_file(pFileName=pFileName)
    fig_a.normalize()
    #print(fig_a.tiles)
    print(fig_a.flipBridge((4, 1), (4, 0)))
    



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