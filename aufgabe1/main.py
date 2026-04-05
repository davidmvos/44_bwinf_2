import os, sys
import numpy as np

    
class Figure:
    def __init__(self, tiles:np.array):
        self.tiles = tiles

            
    
    @classmethod
    def from_input_file(cls, lines:list[str], rows:int, cols:int):
        pass
                        
                        
                    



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