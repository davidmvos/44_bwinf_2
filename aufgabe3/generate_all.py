import main
import time

def generate_all_examples():
    for i in range(0, 11):
        example_name = f"lieferung{str(i).zfill(2)}"
        start = time.time()
        print("> Beispiel", example_name)
        print("Startzeit", time.asctime())
        output_data = main.formatted_test(example_name)
        print("\n".join(output_data[0:1]))
        main.write_output_file(example_name, output_data)
        print("Fertig nach", time.time()-start, "sekunden")
        print("Endzeit", time.asctime())
        print()
        
generate_all_examples()