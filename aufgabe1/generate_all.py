import main
import time

def generate_all_examples():
    for i in range(1, 14):
        if i in [4, 9,8, 12, 13]: continue
        example_name = f"transform{str(i).zfill(2)}"
        start = time.time()
        print("> Beispiel", example_name)
        print("Startzeit", time.asctime())
        output_data = main.formatted_output(example_name)
        print("\n".join(output_data[0:1]))
        print("Fertig nach", time.time()-start, "sekunden")
        print("Endzeit", time.asctime())
        print()
        
generate_all_examples()