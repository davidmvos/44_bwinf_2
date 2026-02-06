import os, sys
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx

from queue import Queue

from heapq import heappush, heappop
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
    
    def shortestPath(self):
        matrixSize = len(self.matrix)
        s = matrixSize -2
        t = matrixSize -1
        
        sequence = list(set(sorted(self.factory_work_steps)))
        m = len(sequence)
        
        def get_next_index(v, current_index):
            """
            Gibt den Zustand / fortschritt des nächsten Nodes an
            """
            if v < len(self.factory_work_steps) and current_index < m and self.factory_work_steps[v] == sequence[current_index]:
                return current_index +1
            return current_index
        
        distance = {}
        parent = {}
        
        # ( bisherige strecke , aktuelles node , fortschritt bzw zustand )
        start_node = (0.0, s, 0)
        
        start_node_state = (s, 0)
        distance[start_node_state] = 0.0
        
        
        q = Queue()
        q.put(start_node)
        
        while q.qsize() > 0:
            n = q.get()
            
            d = n[0]
            node = n[1]
            progress = n[2]
            
            
            if d > distance.get((node, progress), float("inf")):
                continue
            
            if node == t and progress == m:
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
                    q.put((nd, v, new_index)) # TODO: Queue nach distance sortieren

        target_state = (t, m)
        if target_state not in distance:
            return float('inf'), []
        
        # Rekonstruktion des Pfades durch rückwärtsgehen
        
        path = []
        cur = target_state
        while cur != start_node_state:
            path.append(cur[0])
            cur = parent[cur]
        path.append(s)
        path.reverse()
        
        for i in range(len(path)):
            if path[i] == s:
                path[i] = "S"
            elif path[i] == t:
                path[i] = "T"
            else:
                path[i] = path[i] + 1

        return distance[target_state], path
        
    
        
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
    
    def display(self):
        g:Graph = nx.from_numpy_array(self.matrix)
        
        labels = {}
        labels[len(self.matrix[0])-2] = "S"
        labels[len(self.matrix[0])-1] = "T"
            
        
        g = nx.relabel_nodes(g, labels, copy=False)
        nx.draw_networkx(g)
        plt.axis('equal')
        plt.show()
    
    def __repr__(self):
        return str(self.matrix) + "\n " +str(self.factory_work_steps)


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
    return grph

def main(pFileName:str):
    grph = read_and_parse_input_file(pFileName=pFileName)
    print(grph)
    print(grph.shortestPath())
    

if __name__ == "__main__":
    main("lieferung00")