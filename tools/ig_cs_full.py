"""Model answers that show the actual pseudocode, one mark point per block. Keyed by the start of the question."""

FULL = {
    "The array Temp[1:7]": ["Count ← 0", "FOR Day ← 1 TO 7",
        "  IF Temp[Day] < 0 THEN\n    Count ← Count + 1\n  ENDIF\nNEXT Day", "OUTPUT Count"],
    "Write pseudocode to input 15 numbers": ["Count ← 0\nFOR Index ← 1 TO 15", "  INPUT Num",
        "  IF Num MOD 2 = 0 THEN\n    Count ← Count + 1\n  ENDIF\nNEXT Index", "OUTPUT Count"],
    "The array Names[1:5]": ['OPENFILE "Names.txt" FOR WRITE', "FOR Index ← 1 TO 5",
        '  WRITEFILE "Names.txt", Names[Index]\nNEXT Index', 'CLOSEFILE "Names.txt"'],
    "Write pseudocode that asks the user to enter the password": ["REPEAT\n  INPUT Password", 'UNTIL Password = "Secret"', 'OUTPUT "Welcome"'],
    "A mark is input. Write pseudocode": ["INPUT Mark", 'IF Mark >= 80 THEN\n  OUTPUT "Distinction"\nELSE',
        '  IF Mark >= 60 THEN\n    OUTPUT "Merit"\n  ELSE',
        '    IF Mark >= 40 THEN\n      OUTPUT "Pass"\n    ELSE\n      OUTPUT "Fail"\n    ENDIF\n  ENDIF\nENDIF'],
    "A cinema charges": ["INPUT Age", "IF Age < 12 THEN\n  OUTPUT 5", "ELSE\n  OUTPUT 8", "ENDIF"],
    "Write pseudocode to input five numbers": ["Total ← 0", "FOR Index ← 1 TO 5\n  INPUT Num\n  Total ← Total + Num\nNEXT Index",
        "Average ← Total / 5", "OUTPUT Average"],
    "Write pseudocode to input a string and output the number of lower-case vowels": ["INPUT Text\nCount ← 0", "FOR Index ← 1 TO LENGTH(Text)",
        "  Letter ← SUBSTRING(Text, Index, 1)",
        '  IF Letter = "a" OR Letter = "e" OR Letter = "i" OR Letter = "o" OR Letter = "u" THEN\n    Count ← Count + 1\n  ENDIF\nNEXT Index', "OUTPUT Count"],
}
