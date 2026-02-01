import os, sys
import numpy as np

class CardinalDirection:
    """
    Modelliert die Richungen (für Verbindungen) und wird mit einem str oder int initialisiert.
    Das funktioniert so: N/Norden/Oben = 0, E/O/Osten/Links = 1, usw.
    """    
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3
    def __init__(self, direction:str|int):
        
        
        
        if type(direction) == type("a"):
        
            self.stringDirection = direction
            assert self.stringDirection in ["n", "o", "e", "s", "w"]
            
            self.direction = -1
            match direction:
                case "n":
                    self.direction = 0
                case "o":
                    self.direction = 1
                case "e":
                    self.direction = 1
                case "s":
                    self.direction = 2
                case "w":
                    self.direction = 3
            assert self.direction > -1
            
            
        elif type(direction) == type(1):
            self.direction:int = direction #type: ignore typ wird durch die elif-abfrage bereits gechecked
            assert self.direction > -1
            assert self.direction < 4
            
            self.stringDirection = "unset"
            match direction:
                case 0:
                    self.stringDirection = "n"
                case 1:
                    self.stringDirection = "e"
                case 2:
                    self.stringDirection = "s"
                case 3:
                    self.stringDirection = "w"
        
        assert self.direction in [0, 1, 2, 3]
        assert self.stringDirection in ["n", "o", "e", "s", "w"]
        
            
    def __repr__(self):
        return f"CardinalDirection({self.direction})"
    
    def __getitem__(self, index):
        return self.direction
    
    def __eq__(self, value):
        if isinstance(self, value):
            return self.direction == value.direction
        return False
           
               
class Connection:
    def __init__(self, direction:CardinalDirection|int|str, active:bool):
        
        if type(direction) == type(CardinalDirection(1)):
            self.direction = direction
        elif type(direction) == type("a") or type(direction) == type(1):
            self.direction = CardinalDirection(direction) # type: ignore typ wird durch die elif abfrage bereits gecheckt
        self.active = active
    
    def __repr__(self):
        return f"Connection(direction={self.direction}, active={self.active})"
    
    def __hash__(self):
        return hash((self.direction, self.active))


class Tile:
    def __init__(self, n: bool, e: bool, s: bool, w: bool):
        self.connection_n = Connection(CardinalDirection.NORTH, n)
        self.connection_e = Connection(CardinalDirection.EAST, e)
        self.connection_s = Connection(CardinalDirection.SOUTH, s)
        self.connection_w = Connection(CardinalDirection.WEST, w)
    
    def __getitem__(self, item:int):
        connections = [self.connection_n, self.connection_e, self.connection_s, self.connection_w]
        return connections[item]
    
    def __repr__(self) -> str:
        return f"Node(n={int(self.connection_n.active)}, e={int(self.connection_e.active)}, s={int(self.connection_s.active)}, w={int(self.connection_w.active)})"
    
    def __hash__(self):
        return hash((self.connection_n, self.connection_e, self.connection_s, self.connection_w))

    
class Figure:
    def __init__(self, tiles:np.array):
        self.tiles = tiles
        
    def getAdjaszenzMatrix(self) -> np.array:
        rows, cols = self.tiles.shape
        
        valid_coords = []
        coord_map = {}
        idx = 0
        
        for r in range(rows):
            for c in range(cols):
                if self.tiles[r, c] is not None:
                    valid_coords.append((r, c))
                    coord_map[(r, c)] = idx
                    idx += 1
                    
        num_nodes = len(valid_coords)
        adj_matrix = np.zeros((num_nodes, num_nodes), dtype=int)
        
        for i, (r, c) in enumerate(valid_coords):
            tile = self.tiles[r, c]
            
            if tile.connection_n.active:
                neighbor = (r - 1, c)
                if neighbor in coord_map:
                    adj_matrix[i, coord_map[neighbor]] = 1
            
            if tile.connection_e.active:
                neighbor = (r, c + 1)
                if neighbor in coord_map:
                    adj_matrix[i, coord_map[neighbor]] = 1
            
            if tile.connection_s.active:
                neighbor = (r + 1, c)
                if neighbor in coord_map:
                    adj_matrix[i, coord_map[neighbor]] = 1
            
            if tile.connection_w.active:
                neighbor = (r, c - 1)
                if neighbor in coord_map:
                    adj_matrix[i, coord_map[neighbor]] = 1
                    
        return adj_matrix
    
    @classmethod
    def from_input_file(cls, lines:list[str], rows:int, cols:int):
        
        tiles = np.zeros(shape=(rows, cols), dtype=Tile)
        
        for r in range(rows):
            for c in range(cols):
                line_index = r * 2
                column_index = c*2
                
                if line_index < len(lines) and  column_index < len(lines[line_index]):
                    char = lines[line_index][column_index]
                    
                    if char == "o":
                        n = r > 0 and lines[line_index - 1][column_index] == "|"
                        e = c < cols -1 and column_index + 1 < len(lines[line_index]) and lines[line_index][column_index +1] == "-"
                        s = r < rows - 1 and line_index + 1 < len(lines) and column_index < len(lines[line_index+1]) and lines[line_index + 1][column_index] == '|'
                        w = c > 0 and lines[line_index][column_index - 1] == '-'
                        
                        node = Tile(n, e, s, w)
                        
                        
                        tiles[r, c] = node
                if tiles[r,c] == 0:
                    tiles[r,c] = None        
        
        return cls(tiles)
                        
                        
                    



def main(pFileName:str):
    fig_a, fig_b = read_and_parse_input_file(pFileName=pFileName)
    
    print(fig_a.getAdjaszenzMatrix())
    print(fig_b.getAdjaszenzMatrix())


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
    main("transform0y")