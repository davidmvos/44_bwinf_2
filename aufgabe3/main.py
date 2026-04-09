import os, sys
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

import copy

import heapq
from typing import List, Tuple, Dict

class Node:
    def __init__(self):
        pass

class Factory(Node):
    def __init__(self, workStep:int):
        super().__init__()
        self.work_step:int = workStep    

class Start(Node):
    def __init__(self):
        super().__init__()

class End(Node):
    def __init__(self):
        super().__init__()
        
        
class Graph:
    def __init__(self, matrix:np.array, work_steps:list):
        self.matrix = matrix
        self.factory_work_steps = work_steps
        
    
    @classmethod
    def from_input_file(cls, factories:list, streets:list):
        num_factories = len(factories)

        # Reihenfolge: Fabrik 0, Fabrik 1, Fabrik 2, ... Fabrik m, S, T
        matrix = np.zeros(shape=(num_factories+2, num_factories+2))
        
        for street in streets:
            start_idx = Graph._normalizeNodeName(street[0], num_factories)
            end_idx = Graph._normalizeNodeName(street[1], num_factories)
            weight = street[2]
            
            matrix[start_idx, end_idx] = weight
            matrix[end_idx, start_idx] = weight
        
        work_steps = []
        
        for factory in factories:
            work_steps.append(int(factory[1]))

        return cls(matrix, work_steps)
    
    def shortestPath(self, pWork_steps=None, pStrike_node:int=None, disabled_nodes:list[int]=[]):
        matrixSize = len(self.matrix)
        startNode = matrixSize -2
        endNode = matrixSize -1
        
        work_steps = None
        
        if pWork_steps == None:
            work_steps = self.factory_work_steps
        else: 
            work_steps = pWork_steps
        
            
        sequence = list(set(sorted(work_steps)))
        
        m = len(sequence)
        
        def get_next_index(v, current_index):
            """
            Gibt den Zustand / fortschritt an, wenn das nächste Node betreten werden würde
            """
            if v in disabled_nodes:
                return current_index
            if v < len(work_steps) and current_index < m and work_steps[v] == sequence[current_index]:
                return current_index +1
            return current_index
        
        distance = {}
        parent = {}
        
        # ( bisherige strecke , aktuelles node , fortschritt bzw zustand )
        start_node = (0.0, startNode, 0)
        
        start_node_state = (startNode, 0)
        distance[start_node_state] = 0.0
        
        
        q:list[tuple] = [start_node]
        
        heapq.heapify(q)
        
        
        while len(q) > 0:
            n = heapq.heappop(q)
            
            d = n[0]
            node = n[1]
            progress = n[2]
            
            
            if d > distance.get((node, progress), float("inf")):
                continue
            
            if node == endNode and progress == m:
                break
            
            for v in range(matrixSize): # iteriert durch alle knoten der adjaszenzmatrix
                w = self.matrix[node, v] # w = strecke zwischen aktuellem knoten und v
                
                if w == 0: # keine verbindung
                    continue
                
                new_index = get_next_index(v, progress) 
                
                nd = d + w # distanz bei begehen von v durch node
                
                state = (v, new_index) # zustand: knoten und fortschritt der herstellungssequenz
                
                if nd < distance.get(state, float('inf')):
                    
                    distance[state] = nd
                    parent[state] = (node, progress)
                    heapq.heappush(q, (nd, v, new_index))

        target_state = (endNode, m)
        if target_state not in distance: # kommt bestenfalls nicht vor
            print("Kein Pfad gefundne!")
            return float('inf'), []
        
        # Rekonstruktion des Pfades 
        
        path = []
        cur = target_state
        while cur != start_node_state:
            path.append(cur[0])
            cur = parent[cur]
        path.append(startNode)
        path.reverse()
        
        for i in range(len(path)):
            if path[i] == startNode:
                path[i] = "S"
            elif path[i] == endNode:
                path[i] = "T"
            else:
                path[i] = path[i] + 1
        parsed_path = self.parse_path(path=path, work_steps=work_steps, pStrike_node=pStrike_node, disabled_nodes=disabled_nodes)
        return float(distance[target_state]), path, parsed_path[0], parsed_path[1]
        
    def shortest_substitute(self, substitute_node:int, disabled_nodes:list[int]=[]):
        node_idx = substitute_node -1
        
        old_node_work_step = self.factory_work_steps[int(node_idx)] # Alter Arbeitsschritt der Fabrik
        new_work_steps = []
        # print(self.factory_work_steps)
        for el in self.factory_work_steps:
            if el < old_node_work_step:
                new_work_steps.append(el)
            else:
                new_work_steps.append(el+1)
        
        new_work_steps[node_idx] = old_node_work_step
        
        
        # print(self.factory_work_steps)
        # print(new_work_steps)
        # print(list(set(sorted(new_work_steps))))
        
        
        return self.shortestPath(new_work_steps, pStrike_node=substitute_node)
    
    def parse_path(self, path, work_steps, pStrike_node=None, disabled_nodes:list[int]=[]):
        """
        Wandelt den Pfad in das vorgegeben Ausgabeformat um
        
        TODO: In shortestPath integrieren
        """
        
        sequence = list(set(sorted(work_steps)))
        current_step = 0
        
        visited_nodes = []
        output = []
        used_factory_nodes = []
        strike_node_visited = False
        
        for n in path:
            if n == "S" or n == "T":
                output.append(n)
            else:
                if n == pStrike_node:                   
                    output.append(n)
                    if work_steps[n-1] == current_step + 1 and not strike_node_visited:
                        used_factory_nodes.append(n)
                        current_step += 1
                        strike_node_visited = True
                else: 
                    if n in disabled_nodes:
                        output.append(n)
                        continue
                    if work_steps[n-1] == current_step + 1:
                        if not strike_node_visited: 
                            output.append(f"[{n} {work_steps[n-1]}]")
                        else: 
                            output.append(f"[{n} {work_steps[n-1]-1}]")
                        used_factory_nodes.append(n)
                        current_step += 1
                    else: 
                        output.append(n)
                        
                visited_nodes.append(n)
                
        if pStrike_node != None:
            strike_node_visited = False
            out2 = copy.deepcopy(output)
            output = []
            
            for el in out2:
                if el == pStrike_node:
                    strike_node_visited = True
                
                if strike_node_visited:
                    output.append(el)
                        
        #print(" ".join([str(el) for el in output]))
        return " ".join([str(el) for el in output]), used_factory_nodes
        
        
        
    def _normalizeNodeName(pName:str, pNumFactories:int) -> str:
        """
        Macht aus Start- und Endknotenname einen index
        
        @param pName Node-String aus der Eingabedatei
        @param pNumFactories Anzahl der Fabriken
        """
        
        if pName == "S":
            return pNumFactories
        elif pName == "T":
            return pNumFactories+1
        else:
            return int(pName)-1
    
    def calculate(self, max_time:int, display:bool=False):
        """
        Berechnet eine Lösung
        """
        disabled_nodes = []
        running = True
        
        while running: 
            print("Iteration 0")
            base_solution = self.shortestPath(disabled_nodes=disabled_nodes)        
            
            all_subs_possible = True
            if not (float(base_solution[0]) <= max_time):
                return (False, [])

            else :
                for i in range(1, len(base_solution[1])-1):
                    current_substitute_node = base_solution[1][i]
                    if type(current_substitute_node) == type(""): continue
                    sub = self.shortest_substitute(current_substitute_node, disabled_nodes=disabled_nodes)
                    #print(f"Ausfall von {current_substitute_node}:", f"Machbar: {float(sub[0]) <= max_time}", f"In {int(sub[0])} Stunden")
                    #print("Pfad:",  sub[2])
                    
                    if float(sub[0]) > max_time:
                        all_subs_possible = False
            
            if all_subs_possible: 
                return (True, disabled_nodes)
            else:
                # TODO: Beenden
                # disabled_nodes.append()
                pass      
                    
                    
    
    def display(self):
        """
        Mithilfe von ChatGPT erstellt!
        """
        g:Graph = nx.from_numpy_array(self.matrix)
        
        labels = {}
        # Relabel factory nodes to be 1-based
        for i in range(len(self.matrix) - 2):
            labels[i] = i + 1
            
        labels[len(self.matrix[0])-2] = "S"
        labels[len(self.matrix[0])-1] = "T"
            
        g = nx.relabel_nodes(g, labels, copy=False)
        
        # Determine colors
        node_colors = []
        
        # Get unique work steps to map to colors
        unique_steps = sorted(list(set(self.factory_work_steps)))
        step_to_color_idx = {step: i for i, step in enumerate(unique_steps)}
        
        # Use a colormap with distinct colors (e.g. Set3 or Pastel1)
        # Fix deprecation warning: use matplotlib.colormaps['Set3'] if available or plt.cm.Set3
        try:
            import matplotlib
            cmap = matplotlib.colormaps['Set3']
        except (ImportError, AttributeError):
            cmap = plt.cm.get_cmap('Set3')
        
        for node in g.nodes():
            if node == "S" or node == "T":
                node_colors.append('white')
            else:
                # node is an integer representing a factory index (1-based now)
                try:
                    # Adjust index back to 0-based for list access
                    step = self.factory_work_steps[node - 1]
                    # Map step index to a color from the colormap
                    color_idx = step_to_color_idx[step] % 12 # Set3 has 12 colors
                    node_colors.append(cmap(color_idx))
                except (IndexError, KeyError):
                    # Fallback if something is wrong with indices
                    node_colors.append('lightgray')

        # Use spring layout for consistent positioning
        pos = nx.spring_layout(g)
        
        nx.draw_networkx(g, pos, node_color=node_colors, with_labels=True)
        
        # Draw edge labels
        edge_labels = nx.get_edge_attributes(g, "weight")
        nx.draw_networkx_edge_labels(g, pos, edge_labels=edge_labels)
        
        plt.axis('equal')
        plt.show()
    
    def __repr__(self):
        return str(self.matrix) + "\n " +str(self.factory_work_steps)

def write_output_file(pFileName:str, pData:list[str]):
    with open(os.path.join(os.getcwd(),"aufgabe3", "ausgabe", f"{pFileName}_out.txt"), "w") as f:
        f.writelines("\n".join(pData))
        f.close()
        
def read_and_parse_input_file(pFileName:str):
    with open(os.path.join(os.getcwd(),"aufgabe3", "eingabe", f"{pFileName}.txt"), "r") as f:
        max_time = f.readline()
        steps = f.readline()
        steps_factories = f.readline()
        
        factories_num = int(f.readline())
        factories = []
        for i in range(factories_num):
            factory = f.readline()[0:-1].split(" ")
            factories.append(factory)
            
        street_num = int(f.readline())
        streets = []
        for i in range(street_num):
            street = f.readline()[0:-1].split(" ")
            streets.append(street)

        f.close()
        
    grph = Graph.from_input_file(factories=factories, streets=streets)
    return [grph, int(max_time)]

def main(pFileName:str):
    grph : Graph = read_and_parse_input_file(pFileName=pFileName)[0]
    maxTime = int(read_and_parse_input_file(pFileName=pFileName)[1])
    """
    # print(grph)
    shortestPath = grph.shortestPath()
    print(shortestPath[2])
    
    print("Grundsätzlich im Zeitlimit machbar?" , float(shortestPath[0]) <= maxTime)
    if not (float(shortestPath[0]) <= maxTime):
        print("Zeitlimit: ", maxTime)
        print("Benötigte Zeit: ", float(shortestPath[0]))
    else :
        for i in range(1, len(shortestPath[1])-1):
            current_substitute_node = shortestPath[1][i]
            if type(current_substitute_node) == type(""): continue
            sub = grph.shortest_substitute(current_substitute_node)
            print(f"Ausfall von {current_substitute_node}:", f"Machbar: {float(sub[0]) <= maxTime}", f"In {int(sub[0])} Stunden")
            print("Pfad:",  sub[2])
            
            
    grph.display()"""
    
    #print(grph.calculate(max_time=maxTime))
    grph.display()
    

def formatted_test(pFileName:str, disabled_nodes:list=[]):
    input_data = read_and_parse_input_file(pFileName=pFileName)
    grph:Graph = input_data[0]
    maxTime = int(input_data[1])
    
    
    base_solution = grph.shortestPath(disabled_nodes=disabled_nodes)
    
    if base_solution[0] > maxTime:
        return ["UNMOEGLICH"]
    
    output = ["MOEGLICH", base_solution[0], "", str(int(base_solution[0])), base_solution[2]]
        
    permutation_solutions = []
    
    for substitute_node in base_solution[3]: 
        
        if type(substitute_node) == type(""): continue

        substitute_solution = grph.shortest_substitute(substitute_node=substitute_node, disabled_nodes=disabled_nodes)
        
        output.append(str(int(substitute_solution[0])))

        output.append(substitute_solution[2])
        
        if substitute_solution[0] > output[1]: output[1] = substitute_solution[0]
        
        if substitute_solution[0] > maxTime:
            return ["UNMOEGLICH"]
        
    
    output.append("")
    
    output[1] = str(int(output[1]))
    
    return output


if __name__ == "__main__":
    main("lieferung03")
    #output_data = formatted_test("lieferung02")
    #print("\n".join(output_data))
    #write_output_file("lieferung02", output_data)
    #generate_all_examples()