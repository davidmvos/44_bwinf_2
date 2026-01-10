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
           
               
class Connection:
    def __init__(self, direction:CardinalDirection|int|str, active:bool):
        
        if type(direction) == type(CardinalDirection(1)):
            self.direction = direction
        elif type(direction) == type("a") or type(direction) == type(1):
            self.direction = CardinalDirection(direction) # type: ignore typ wird durch die elif abfrage bereits gecheckt
        self.active = active
    
    def __repr__(self):
        return f"Connection(direction={self.direction}, active={self.active})"


class Node:
    def __init__(self, n:Connection, e:Connection, s:Connection, w:Connection):
        self.connection_n = n
        self.connection_e = e
        self.connection_s = s
        self.connection_w = w
    
    def __getitem__(self, item:int):
        connections = [self.connection_n, self.connection_e, self.connection_s, self.connection_w]
        return connections[item]
    
    def __repr__(self) -> str:
        return f"Node(n={self.connection_n}, e={self.connection_e}, s={self.connection_s}, w={self.connection_w})"
    
    
def main(pFileName:str):
    read_and_parse_input_file(pFileName=pFileName)


def read_and_parse_input_file(pFileName:str):
    with open(os.path.join(os.getcwd(),"aufgabe1", "eingabe", f"{pFileName}.txt"), "r") as f:
        columns_a, rows_a  = [int(n) for n in f.readline().split(" ")[0:2]]
        
        fig_a = [] 
        for i in range(2*rows_a -1):
            fig_a.append(f.readline()[0:2*columns_a-1] )
        f.readline()
        
        
        columns_b, rows_b  = [int(n) for n in f.readline().split(" ")[0:2]]
        fig_b = [] 
        for i in range(2*rows_b -1):
            fig_b.append(f.readline()[0:2*columns_b-1])
        f.close()
    
    print()
    
    print("\n".join(fig_a))
    print()

    print("\n".join(fig_b))
    print() 
    
    print (fig_b)
    
        
        


if __name__ == "__main__":
    main("transform0n")