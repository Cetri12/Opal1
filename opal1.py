#Opal1 Parser. Modified 11/8/2026 for opal1 use. origianlly ESPython parser
import shutil
import sys
import subprocess
from pathlib import Path
import os
import time

LINES = [] #The individual lines
POS = 0 #Position in the line
READ = True #Tells the parser if it should read the code. off for comments and strings
DEPTH = 0 #Depth in the parenthesis
LCHAR = [] #line split into it's chars
DubSTRIN = False #If the parser is in a " string
SinSTRIN = False #If the parser is in a ' string
GRID = [] #The list of each edited line. is re-inserted back into the file at the end.
COMMENT = False #Tracker to check if the parer is in a comment
runtime = "python" #The runtime of final executable
LIBS = [] #The python libraries used in the code
EQONLIN = False #If there is an operator such as =, ==, or != on that line
output = "" #the final code to be executed by the opal1 module
LNUM = 0 #Line number
MLS = False #Multi line comment

Version = "Version 1.1.3"
Build_Data = [Version, "Opal1 Modular Parser", "Gen1"]
def run(opal, Export=False):
    global READ
    global DEPTH
    global POS
    global LCHAR
    global DubSTRIN
    global SinSTRIN
    global GRID
    global COMMENT
    global LIBS
    global EQONLIN
    global output
    global LNUM
    global MLS

    with open(opal, "r") as file:
        lines = file.readlines()

    if not lines:
        print()
        print("Opal1 Error: File is empty")
        print("\033[31m~~~~~~~~~~~~~~~~~~~~~~~~~~\033[0m")
        print()
        return

    for line in lines:
        LCHAR = list(line)
        POS = 0
        READ = True
        DubSTRIN = False
        SinSTRIN = False
        COMMENT = False
        EQONLIN = False
        LNUM = 1

        #provides a copy of the line split by whitespace
        linestring = line.strip().split(" ")

        #records libraries
        if line.startswith("import"):
            LIBS.append(linestring[1])

        while POS < len(LCHAR):

            if not COMMENT:
                if "".join(LCHAR[POS:POS+3]) == '"""' :
                    READ = not READ #Flips reading state
                    DubSTRIN = not DubSTRIN #Flips string mode
                    MLS = not MLS #Flips multiline string state

                elif "".join(LCHAR[POS:POS+3]) == "'''" :
                    READ = not READ #Flips reading state
                    SinSTRIN = not SinSTRIN #Flips string mode
                    MLS = not MLS #Flips multiline string state

            if not COMMENT and not MLS:
            
                if LCHAR[POS] == '"':
                    READ = not READ #Flips reading state
                    DubSTRIN = not DubSTRIN #Flips string mode

                elif LCHAR[POS] == "'":
                    READ = not READ #Flips reading state
                    SinSTRIN = not SinSTRIN #Flips string mode

                elif LCHAR[POS] == '\\' and LCHAR[POS+1] == '"':
                    print("Escaped qoute")
                    READ = not READ
                    DubSTRIN = not DubSTRIN

            elif READ:
                if LCHAR[POS] == "#":
                    READ = False
                    COMMENT = True

            #====================
            #Main syntax loop 
            #=====================
            if READ and not DubSTRIN and not SinSTRIN and not COMMENT and not MLS:

                # $$ Comments
                if "".join(LCHAR[POS:POS+2]) == "$$":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "#")
                    READ = False #Turns off for the comment :D
                    COMMENT = True

                # // Comments
                startingslash = False
                endingslash = False
                if line.startswith("//") and startingslash == False: 
                    startingslash = True
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "#")
                    READ = False
                    COMMENT = True

                elif "".join(LCHAR[POS:POS+3]) == ";//" and endingslash == False:
                    endingslash = True
                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, " #")
                    READ = False
                    COMMENT = True

                    if "".join(LCHAR[POS:POS+4]) == "; //" and endingslash == False:
                        endingslash = True
                        del LCHAR[POS:POS+4]
                        LCHAR.insert(POS, " #")
                        READ = False
                        COMMENT = True

                #Removing semicolons
                elif LCHAR[POS:POS+1] == ";":
                    del LCHAR[POS]

                #Formal Detector for =
                elif LCHAR[POS] == "=":
                    EQONLIN = True    

                #equals --> ==
                elif "".join(LCHAR[POS:POS+6]) == "equals":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "==")
                    EQONLIN = True

                #Incremental
                elif "".join(LCHAR[POS:POS+2]) == "++":
                    if not EQONLIN:
                        del LCHAR[POS:POS+2]
                        LCHAR.insert(POS, " += 1")
                        
                    elif EQONLIN:
                        del LCHAR[POS:POS+2]
                        LCHAR.insert(POS, " + 1")
                        EQONLIN = False

                    else:
                        print("Unexpected Error Parsing ++")
                        return "fail"
            
                #Decremental
                elif "".join(LCHAR[POS:POS+2]) == "--":
                    if not EQONLIN:
                        del LCHAR[POS:POS+2]
                        LCHAR.insert(POS, " -= 1")
                        
                    elif EQONLIN:
                        del LCHAR[POS:POS+2]
                        LCHAR.insert(POS, " - 1")
                        EQONLIN = False

                    else:
                        print("Unexpected Error Parsing --")
                        return "fail"
            
                # else if
                elif "".join(LCHAR[POS:POS+7]) == "else if":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "elif")

                #unless
                elif "".join(LCHAR[POS:POS+6]) == "unless":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "if not")

                # && (logical and)
                elif "".join(LCHAR[POS:POS+2]) == "&&":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "and")

                # || (logical or)
                elif "".join(LCHAR[POS:POS+2]) == "||":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "or")

                # ! (logical not)
                elif "".join(LCHAR[POS:POS+2]) == " !":
                    del LCHAR[POS:POS+2]
                    LCHAR.insert(POS, "not")

                # println()
                elif "".join(LCHAR[POS:POS+7]) == "println":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "print")   

                #out(). prints text without a newline
                #A horrible pain to code
                elif "".join(LCHAR[POS:POS+4]) == "out(":
                    posahead = POS + 4
                    found = False

                    while posahead < len(LCHAR):
                        if LCHAR[posahead] == ")":
                            found = True
                            break
                        posahead += 1
                    
                    if found:
                        end = (', end="")')
                        LCHAR[posahead] = end
                        del LCHAR[POS:POS+4]
                        LCHAR[POS:POS] = "print("
                        POS = posahead + len(end) + 1

                #do_nothing --> pass
                elif "".join(LCHAR[POS:POS+10]) == "do nothing" or "".join(LCHAR[POS:POS+10]) == "do_nothing":
                    del LCHAR[POS:POS+10]
                    LCHAR.insert(POS, "pass")

                # null, NaN, nil, and nothing
                elif "".join(LCHAR[POS:POS+3]) == "NaN" or "".join(LCHAR[POS:POS+3]) == "nil":
                    del LCHAR[POS:POS+3]

                elif "".join(LCHAR[POS:POS+4]) == "Null":
                    del LCHAR[POS:POS+4]

                elif "".join(LCHAR[POS:POS+7]) == "nothing":
                    del LCHAR[POS:POS+7]

                    LCHAR.insert(POS, "None")

                #Lowercase booleans: true and false
                elif "".join(LCHAR[POS:POS+4]) == "true":
                    del LCHAR[POS:POS+4]
                    LCHAR.insert(POS, "True")

                elif "".join(LCHAR[POS:POS+5]) == "false":
                    del LCHAR[POS:POS+5]
                    LCHAR.insert(POS, "False")       

                # name_is_main
                elif "".join(LCHAR[POS:POS+12]) == "name_is_main":
                    del LCHAR[POS:POS+12]
                    LCHAR.insert(POS, '__name__ == "__main__"')

                #printf()
                elif "".join(LCHAR[POS:POS+6]) == "printf(":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, 'print(f')

                #delete --> del
                elif "".join(LCHAR[POS:POS+6]) == "delete":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "del")

                # intput( --> int(input(  
                #Easier to code than out(), but still a pain ;-;
                elif "".join(LCHAR[POS:POS+7]) == "intput(":

                    iPOS = POS + 1
                    ifound = False
                    for i in LCHAR:
                        if i == ")" and ifound == False:
                            LCHAR.insert(iPOS, ")" )
                            ifound = True
                        iPOS += 1

                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "int(input(")

                # floatput( --> float(input(  
                elif "".join(LCHAR[POS:POS+8]) == "floatput(":

                    iPOS = POS + 1
                    ifound = False
                    for i in LCHAR:
                        if i == ")" and ifound == False:
                            LCHAR.insert(iPOS, ")" )
                            ifound = True
                        iPOS += 1

                    del LCHAR[POS:POS+8]
                    LCHAR.insert(POS, "float(input(")

                #until --> while not
                elif "".join(LCHAR[POS:POS+6]) == "untill":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "while not")

                #debug
                elif "".join(LCHAR[POS:POS+5]) == "debug":
                    del LCHAR[POS:POS+5]
                    LCHAR.insert(POS, 'print(f"DEBUG LAYER CONSOLE: {locals()}")')

                #do (number): loop
                elif "".join(LCHAR[POS:POS+2]) == "do":

                    iPOS = POS + 1
                    ifound = False
                    for i in LCHAR:
                        if i == ":" and ifound == False:
                            LCHAR.insert(iPOS-1, ")" )
                            ifound = True
                        iPOS += 1

                    del LCHAR[POS:POS+3]
                    LCHAR.insert(POS, "for i in range(")

                #forever loop --> While True:
                elif "".join(LCHAR[POS:POS+7]) == "forever":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "While True")

                #fn/func/function --> def
                elif "".join(LCHAR[POS:POS+2]) == "fn":
                    del LCHAR[POS:POS+2]

                elif "".join(LCHAR[POS:POS+4]) == "func":
                    del LCHAR[POS:POS+4]

                elif "".join(LCHAR[POS:POS+8]) == "function":
                    del LCHAR[POS:POS+8]

                    LCHAR.insert(POS, "def")

                #printlist. prints a list
                elif "".join(LCHAR[POS:POS+10]) == "printlist(":

                    iPOS = POS + 1
                    ifound = False
                    for i in LCHAR[iPOS:len(LCHAR)]:
                        if i == ")" and ifound == False:
                            LCHAR.insert(iPOS, ")" )
                            ifound = True
                        iPOS += 1

                    del LCHAR[POS:POS+10]
                    LCHAR.insert(POS, 'print("".join(')

                #delay --> time.sleep if time is imported
                elif "".join(LCHAR[POS:POS+5]) == "wait(":
                    if "time" in LIBS:
                        del LCHAR[POS:POS+5]
                        LCHAR.insert(POS, "time.sleep(")

                    elif not "time" in LIBS:
                        print()
                        print("Opal1 Error:")
                        print("Missing Library: 'time'")
                        print(f"\033[31m{line}", end = "")
                        print("~" * len(line))
                        print("\033[0m")
                        return
            
                #stop --> sys.exit() halts the executing script entirely
                elif "".join(LCHAR[POS:POS+4]) == "stop":
                    if "sys" in LIBS:
                        del LCHAR[POS:POS+4]
                        LCHAR.insert(POS, "sys.exit()")

                    elif not "sys" in LIBS:
                        print()
                        print("Opal1 Error:")
                        print("Missing Library: 'sys'")
                        print(f"\033[31m{line}", end = "")
                        print("~" * len(line))
                        print("\033[0m")
                        return
                    
                #clear --> os.system('cls') clear terminal on windows
                elif "".join(LCHAR[POS:POS+5]) == "clear":
                    if "sys" in LIBS:
                        if os.name == "nt":
                            del LCHAR[POS:POS+5]
                            LCHAR.insert(POS, "os.system('cls')")

                        elif os.name == "posix":
                            del LCHAR[POS:POS+5]
                            LCHAR.insert(POS, "os.system('clear')")

                        else:
                            print()
                            print("Opal1 Error:")
                            print("Platform Does not support clear()")
                            print("Your Device does not appear to be Unix or Windows")
                            print(f"\033[31m{line}")
                            print("~" * len(line))
                            print("\033[0m")
                            return

                    elif not "sys" in LIBS:
                        print()
                        print("Opal1 Error:")
                        print("Missing Library: 'sys'")
                        print(f"\033[31m{line} ")
                        print("~" * len(line))
                        print("\033[0m")
                        return
                    
                #is_even --> % 2 == 0
                elif "".join(LCHAR[POS:POS+7]) == "is_even":
                    del LCHAR[POS:POS+7]
                    LCHAR.insert(POS, "% 2 == 0")

                #is_odd --> % 2 == 0
                elif "".join(LCHAR[POS:POS+6]) == "is_odd":
                    del LCHAR[POS:POS+6]
                    LCHAR.insert(POS, "% 2 != 0")

                #.uppercase() --> .upper()
                elif "".join(LCHAR[POS:POS+11]) == ".uppercase(":
                    del LCHAR[POS:POS+11]
                    LCHAR.insert(POS, ".upper()")

                #.lowercase() --> .lower()
                elif "".join(LCHAR[POS:POS+11]) == ".lowercase(":
                    del LCHAR[POS:POS+11]
                    LCHAR.insert(POS, ".lower()")

                #uppercase --> .upper()
                elif "".join(LCHAR[POS:POS+13]) == " uppercase ":
                    del LCHAR[POS:POS+13]
                    LCHAR.insert(POS, ".upper() ")

                #lowercase --> .lower()
                elif "".join(LCHAR[POS:POS+13]) == " lowercase ":
                    del LCHAR[POS:POS+13]
                    LCHAR.insert(POS, ".lower() ")

                #reversed --> [::-1] 
                elif "".join(LCHAR[POS:POS+9]) == " reversed":
                    del LCHAR[POS:POS+9]
                    LCHAR.insert(POS, "[::-1]")

                #resetvar -->  = ""
                elif "".join(LCHAR[POS:POS+8]) == "resetvar":
                    del LCHAR[POS:POS+8]
                    LCHAR.insert(POS, ' = "" ')

                #resetlist -->  = []
                elif "".join(LCHAR[POS:POS+9]) == "resetlist":
                    del LCHAR[POS:POS+9]
                    LCHAR.insert(POS, ' = [] ')
                    
            POS += 1
        LNUM += 1
        if (DubSTRIN or SinSTRIN) and not MLS:
            print()
            print(f"\033[31mOpal1 Eror: Unclosed String on line {LNUM}\033[0m")
            print("".join(LCHAR))
            print(len(LCHAR) * "\033[31m^\033[0m")
            print()
            return

        GRID.append("".join(LCHAR))
    output = "".join(GRID)

    #Running the file
    if not Export:
        exec(output, globals())

    elif Export:
        Opath = Path(__file__).parent / "output.opal1"
        with open(Opath, "w") as otpt:
            otpt.write(output)
        subprocess.run(["python", Opath])