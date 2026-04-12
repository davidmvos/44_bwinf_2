import os, sys
import numpy as np

from queue import PriorityQueue
import copy
from collections import deque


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
        #if self.is_bridge: return str(self.id)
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
    def __init__(self, tiles:np.array, bridges:list[int]|set[int]|tuple[int], changed_plate:tuple=()):
        self.tiles = tiles
        self.bridges = list(bridges)
        self.changed_plate = changed_plate

    def _findBridge(c:tuple, tiles:np.array[Tile]):
        x:Connection = tiles[c[1], c[0]]
        if x.type == "-":
            a = (c[0]+1, c[1])
            b = (c[0]-1, c[1])
        elif x.type == "|":
            a = (c[0], c[1]+1)
            b = (c[0], c[1]-1)
        else: 
            raise ValueError(c, "ist keine Verbindung!")
        q = deque([a])
        visited = {a}
        while len(q) > 0:
            v = q.popleft()
            
            up, down, left, right = (None, None, None, None)
            
            if v[1]-1 >= 0 and tiles[v[1]-1, v[0]].type == "|":
                if tiles[v[1]-1, v[0]].id != x.id:
                    up = (v[0], v[1]-2)
            
            if v[1]+1 < tiles.shape[0] and tiles[v[1]+1, v[0]].type == "|":
                if tiles[v[1]+1, v[0]].id != x.id:
                    down = (v[0], v[1]+2)
            
            if v[0]-1 >= 0 and tiles[v[1], v[0]-1].type == "-":
                if tiles[v[1], v[0]-1].id != x.id:
                    left = (v[0]-2, v[1])

            if v[0]+1 < tiles.shape[1] and tiles[v[1], v[0]+1].type == "-":
                if tiles[v[1], v[0]+1].id != x.id:
                    right = (v[0]+2, v[1])

            for el in (up, down, left, right):
                if el is not None and el not in visited:
                    if el == b:
                        return False
                    visited.add(el)
                    q.append(el)
                
        return True
    
    @classmethod
    def from_input_file(cls, lines:list[str], rows:int, cols:int):
        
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
            bridge = Figure._findBridge(element, tiles)
            tiles[element[1], element[0]].is_bridge = bridge
            if bridge:
                bridges.append((element, tiles[element[1], element[0]] ))
        
        bridges = sorted(bridges, key = lambda el: el[1].id)
        
        return cls(tiles=tiles, bridges=bridges)      
    
    @classmethod
    def from_array(cls, arr:np.array, changed_plate:tuple=()):
        
        
        tiles:np.array = Figure._normalize(arr)
    
        bridges = []
        for y in range(len(tiles)):
            for x in range(len(tiles[y])):
                if type(tiles[y, x]) == type(Connection("", "")) and tiles[y, x].is_bridge:
                    bridges.append(((x, y), tiles[y, x]))
        bridges = sorted(bridges, key = lambda el: el[1].id)
        
        return cls(tiles=tiles, bridges=bridges, changed_plate=changed_plate)
    
                        
    def normalize(self) -> None:
        self.tiles:np.array = Figure._normalize(self.tiles.copy())
    
        self.bridges = []
        for y in range(len(self.tiles)):
            for x in range(len(self.tiles[y])):
                if type(self.tiles[y, x]) == type(Connection("", "")) and self.tiles[y, x].is_bridge:
                    self.bridges.append(((x, y), self.tiles[y, x]))
        self.bridges = sorted(self.bridges, key = lambda el: el[1].id)
               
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
    
    def flip(self, bridge:tuple, plate:tuple) -> np.array:
        
        bridge_element:Connection = self.tiles[bridge[1], bridge[0]]
        
        plate_element:Plate = self.tiles[plate[1], plate[0]]
        
        mirror_mode = bridge_element.type
        
        empty_tiles = np.full(self.tiles.shape, EmptyTile())
        
        tiles_copy = self.tiles.copy()
        
        width = len(empty_tiles[0])
        height = len(empty_tiles)
        
        
        q = deque([plate])
        visited = {plate}
        
        flip_coords = set([])
        
        while len(q) > 0:
            v = q.popleft()
            
            empty_tiles[v[1], v[0]] = tiles_copy[v[1], v[0]]
            
            up, down, left, right = (None, None, None, None)
            
            flip_coords.add(v)
            
            if v[1]-1 >= 0 and tiles_copy[v[1]-1, v[0]].type == "|":
                empty_tiles[v[1]-1, v[0]] = tiles_copy[v[1]-1, v[0]]
                if tiles_copy[v[1]-1, v[0]].id != bridge_element.id:
                    flip_coords.add((v[0], v[1]-1))
                    up = (v[0], v[1]-2)
            
            if v[1]+1 < tiles_copy.shape[0] and tiles_copy[v[1]+1, v[0]].type == "|":
                empty_tiles[v[1]+1, v[0]] = tiles_copy[v[1]+1, v[0]]
                if tiles_copy[v[1]+1, v[0]].id != bridge_element.id:
                    flip_coords.add((v[0], v[1]+1))
                    down = (v[0], v[1]+2)
            
            if v[0]-1 >= 0 and tiles_copy[v[1], v[0]-1].type == "-":
                empty_tiles[v[1], v[0]-1] = tiles_copy[v[1], v[0]-1]
                if tiles_copy[v[1], v[0]-1].id != bridge_element.id:
                    flip_coords.add((v[0]-1, v[1]))
                    left = (v[0]-2, v[1])

            if v[0]+1 < tiles_copy.shape[1] and tiles_copy[v[1], v[0]+1].type == "-":
                empty_tiles[v[1], v[0]+1] = tiles_copy[v[1], v[0]+1]
                if tiles_copy[v[1], v[0]+1].id != bridge_element.id:
                    flip_coords.add((v[0]+1, v[1]))
                    right = (v[0]+2, v[1])

            for element in (up, down, left, right):
                if element is not None and element not in visited:
                    visited.add(element)
                    q.append(element)
                    flip_coords.add(element)
        
        
        empty_tiles = np.pad(empty_tiles, pad_width=((height, height), (width, width)), mode="constant", constant_values=EmptyTile())
        tiles_copy = np.pad(self.tiles.copy(), pad_width=((height, height), (width, width)), mode="constant", constant_values=EmptyTile())
        
        
        flip_x = bridge[0] + width
        flip_y = bridge[1] + height
        
        flipped_tiles = np.full(empty_tiles.shape, Tile())
        
        """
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
                    if tiles_copy[y-dy, x].type != "." and dy!=0 and dx!=0: # flip wird im original blockiert
                        return self.tiles.copy()

                else:
                    flipped_tiles[y, x-dx] = element
                    
                    if tiles_copy[y, x-dx].type != "." and dy!=0 and dx!=0: # flip wird im original blockiert
                        return self.tiles.copy()
        """
        
        flip_coords_2 = set([])
        for el in flip_coords:
            x = el[0] + width
            y = el[1] + height
            
            element:Tile = empty_tiles[y, x]
            if element.type == ".":
                continue
            
            dx = (x - flip_x) * 2
            dy = (y - flip_y) * 2
            
            if mirror_mode == "-": 
                flipped_tiles[y-dy, x] = element
                flip_coords_2.add((x, y-dy))
                if tiles_copy[y-dy, x].type != "." and dy!=0 and dx!=0: # flip wird im original blockiert
                    return self.tiles.copy()

            else:
                flipped_tiles[y, x-dx] = element
                flip_coords_2.add((x-dx, y))

                if tiles_copy[y, x-dx].type != "." and dy!=0 and dx!=0: # flip wird im original blockiert
                    return self.tiles.copy()
        
        flipped_tiles[bridge[1]+height, bridge[0]+width] = bridge_element
        
                             
        flipped_tiles[bridge[1] + height, bridge[0] + width].flipped = not tiles_copy[bridge[1] + height, bridge[0] + width].flipped
        
        flip_coords = [(el[0] + width, el[1] + height) for el in list(flip_coords)]
        flip_coords.extend(list(flip_coords_2))
        flip_coords = set(flip_coords)
        
        """
        # Tatsächliches Flippen
        for y in range(3*height):
            for x in range(3*width):
                if empty_tiles[y, x].type != ".":
                    tiles_copy[y, x] = EmptyTile()
                
                if flipped_tiles[y, x].type != "?":
                    tiles_copy[y, x] = flipped_tiles[y, x]
        """
        
        for el in flip_coords:
            x = el[0]
            y = el[1]
            
            if empty_tiles[y, x].type != ".":
                tiles_copy[y, x] = EmptyTile()
            
            if flipped_tiles[y, x].type != "?":
                tiles_copy[y, x] = flipped_tiles[y, x]
        
        # print(empty_tiles)
        # print(flipped_tiles)
        # print(tiles_copy)
        return Figure._normalize(tiles_copy)
    
    def flipBridge(self, bridge_id:int, connection:int=1) -> list[Figure]:
        assert connection == 1 or connection == 0
        for el in self.bridges:
            if el[1].id == bridge_id:
                bridge_coords:tuple = el[0]
                bridge_element:Connection = el[1]
                
        if bridge_element.type == "-":
            plate_a = (bridge_coords[0]-1, bridge_coords[1])
            plate_b = (bridge_coords[0]+1, bridge_coords[1])
        elif bridge_element.type == "|":
            plate_a = (bridge_coords[0], bridge_coords[1]-1)
            plate_b = (bridge_coords[0], bridge_coords[1]+1)
        
        
        
        output = []
        if connection == 0:
            flip_a = self.flip(bridge=bridge_coords, plate=plate_a)
            return Figure.from_array(flip_a, plate_a)
        elif connection == 1:
            flip_b = self.flip(bridge=bridge_coords, plate=plate_b)
            return Figure.from_array(flip_b, plate_b)
            

    
    def string_repr(self):
        output = np.full(self.tiles.shape, "")
        for y in range(len(self.tiles)):
            for x in range(len(self.tiles[y])):
                output[y][x] = self.tiles[y, x].type
        
        return output
                

class FigureGraph:
    def __init__(self, base_figure:Figure, end_figure:Figure):
        self.fig_a:Figure = base_figure
        self.fig_a.normalize()
        self.fig_a_bridges:list = [[el[1].id, el[1].type, False, False] for el in self.fig_a.bridges]
        
        self.fig_b = end_figure
        self.fig_b.normalize()
        
        self.permutations:list[Figure] = [self.fig_a]
            
    def permutate(self):

        def figure_signature(fig: Figure) -> str:
            repr_array = fig.string_repr()
            return "\n".join(
                "".join(str(cell) for cell in row.tolist())
                for row in repr_array
            )

        start = self.fig_a
        start_sig = figure_signature(start)

        # Adjazenzliste: {signatur: [(plaettchen_coords, ziel_signatur), ...]}
        adjacency: dict[str, list[tuple[tuple, str]]] = {start_sig: []}

        # Mapping von Signatur zu Figure
        sig_to_figure: dict[str, Figure] = {start_sig: start}

        b_sig = figure_signature(self.fig_b)
        
        q = deque([start])

        while q:
            current = q.popleft()
            current_sig = figure_signature(current)

            for _, bridge in current.bridges:
                bridge_id = bridge.id

                for connection in (0, 1):
                    candidate = current.flipBridge(bridge_id=bridge_id, connection=connection)
                    candidate_sig = figure_signature(candidate)

                    # Drehung blockiert -> Kante weglassen
                    if candidate_sig == current_sig:
                        continue

                    # Kante hinzufuegen
                    plate_coords = candidate.changed_plate
                    adjacency[current_sig].append((plate_coords, candidate_sig))

                    # Neuen Zustand entdeckt
                    if candidate_sig not in adjacency:
                        adjacency[candidate_sig] = []
                        sig_to_figure[candidate_sig] = candidate
                        q.append(candidate)
                    
                    if candidate_sig == b_sig:
                        self.adjacency = adjacency
                        self.sig_to_figure = sig_to_figure
                        self.permutations = list(sig_to_figure.values())
                        return adjacency

        self.adjacency = adjacency
        self.sig_to_figure = sig_to_figure
        self.permutations = list(sig_to_figure.values())

        return adjacency

    def can_reach_fig_b(self) -> bool:

        def figure_signature(fig: Figure) -> str:
            repr_array = fig.string_repr()
            return "\n".join(
                "".join(str(cell) for cell in row.tolist())
                for row in repr_array
            )
            
        if not self.basic_count_check():
            return False

        adjacency = self.permutate()
        target_sig = figure_signature(self.fig_b)



        return target_sig in adjacency.keys()
    
    def generate_output(self) -> any:
        def figure_signature(fig: Figure) -> str:
            repr_array = fig.string_repr()
            return "\n".join(
                "".join(str(cell) for cell in row.tolist())
                for row in repr_array
            )
        
        def mark_point(sig:str, xy:tuple):
            sig = sig.split("\n")
            sig = [list(el) for el in sig]
            
            sig[xy[1]][xy[0]] = "#"
            
            sig = ["".join(el) for el in sig]            
            return "\n".join(sig)
        
        def get_signature_size(sig:str) -> tuple:
            z = round((len(sig.split("\n"))+1) /2)
            s = round((len(sig.split("\n")[0])+1) /2)
            return (s, z)
            
            
        output = []
        
        if not self.basic_count_check():
            output.append("n")
            return output
        
        if not self.can_reach_fig_b():
            output.append("n")
            return output



        output.append("y")
        
        q = deque()

        q.append(figure_signature(self.fig_a))
        
        target = figure_signature(self.fig_b)
        
        parent:dict = {}
        
        parent[figure_signature(self.fig_a)] = ("Start", (0, 0))
    
        x = []
        while len(q) > 0:
            n = q.popleft()
                        
            for element in self.adjacency[n]:
                if element[1] not in parent:
                    parent[element[1]] = (n, element[0])
                    q.append(element[1])
                
                if element[1] == target:
                    
                    x.append((f"{get_signature_size(target)[0]} {get_signature_size(target)[1]}", target))
                    current_element = target
                    
                    while current_element != figure_signature(self.fig_a):
                        
                        tmp = parent[current_element][0]
                        
                        x.append((f"{get_signature_size(tmp)[0]} {get_signature_size(tmp)[1]}", mark_point(tmp, parent[current_element][1])))

                        current_element = parent[current_element][0]
                        
                    output.append(f"{len(x)}")
                    
                    x = reversed(x)
                    y = []
                    for element in x:
                        y.append(element[0])
                        y.append(element[1])
                        y.append("")
                    output.extend(y)
                    
                    return output
    
    def basic_count_check(self):
        def letter_frequency(string):
            frequency = {}
            for letter in string:
                if letter in ["o", "-", "|"]:
                    letter = letter.lower()
                    frequency[letter] = frequency.get(letter, 0) + 1
            return frequency
        def figure_string(fig: Figure) -> str:
            repr_array = fig.string_repr()
            return "".join(
                "".join(str(cell) for cell in row.tolist())
                for row in repr_array
            )

        l_a = letter_frequency(figure_string(self.fig_a))
        l_b = letter_frequency(figure_string(self.fig_b))
        
        
        return l_a["o"] == l_b["o"] and l_a["|"] + l_a["-"] == l_b["|"] + l_b["-"]
            
                    
                
            
            
            

def main(pFileName:str):
    fig_a, fig_b = read_and_parse_input_file(pFileName=pFileName)
    fig_a.normalize()
    
    grph:FigureGraph = FigureGraph(fig_a, fig_b)
    #adjacency = grph.permutate()
    
    output = grph.generate_output()
    
    for element in output:
        print(element)

    #print(grph.generate_output())
    
    #print(grph.basic_count_check())


    return output[0] == "y"

def test(pFileName:str):
    fig_a, fig_b = read_and_parse_input_file(pFileName=pFileName)
    fig_a.normalize()
    
    grph:FigureGraph = FigureGraph(fig_a, fig_b)
    output = grph.generate_output()
    
    return output[0] == "y"

    
def formatted_output(pFileName:str):
    fig_a, fig_b = read_and_parse_input_file(pFileName=pFileName)
    fig_a.normalize()
    
    grph:FigureGraph = FigureGraph(fig_a, fig_b)
    # adjacency = grph.permutate()
    output = grph.generate_output()
    write_output_file(pFileName=pFileName, pData=output)
    return output
    

def write_output_file(pFileName:str, pData:list[str]):
    with open(os.path.join(os.getcwd(),"aufgabe1", "ausgabe", f"{pFileName}_out.txt"), "w") as f:
        f.writelines("\n".join(pData))
        f.close()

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
    print(formatted_output("beispiel00"))