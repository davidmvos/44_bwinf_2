from main import main, test

def test_single(pFileName:str, expectedOutcome:bool):
    result = test(pFileName=pFileName)
    
    assert result == expectedOutcome

if __name__ == "__main__":
    test_single("transform0n", False)
    test_single("transform0y", True)
    test_single("transform01", False)
    test_single("transform02", True)
    test_single("beispiel00", True)
    test_single("beispiel01", False)
    print("Alle Tests bestanden")

    
