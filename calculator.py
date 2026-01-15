import math
from math import sin, cos, tan, asin, acos, atan, pi, e, pow, fmod
from unittest import TestCase as test
from cisc108 import assert_equal

"""TODO:
    implement parsing all operators in a string with no parentheses - done
    implement parsing parentheses - done
        func to replace eq between parens with result - done
        func to replace func(exp) with result - done
    func to iterate through eq until single exp - done
    implement unary minus - done
    make sure that floats completely work (e+/- form) - done
    do tests - done
    add user interface code - done
        add intro - done
        add help screen (with syntax rules (must put * between coefficients and variables), functions, and stored variables) - done
        add functions to store or clear a variable, as well as to clear all variables - done
        add a function to show all variables - done
        implement loop - done
            catch errors in user input and give descriptive reasons why - done
            allow use of up/down keys to autocomplete previous lines, if possible
            store answer in varDict['ans'] - done
    test user interface - done
    make log(a,b) work? (which order to use?)
    add factorials? (and other fun functions)
"""


def log(x: int | float, base: int | float = None) -> float:
    if base == 10 or not base:
        return math.log10(x)
    elif base == 2:
        return math.log2(x)
    else:
        return math.log(x, base)


def ln(num: int | float) -> float:
    return math.log(num)


opDict = {
    '+': lambda num1, num2: num1 + num2,
    '-': lambda num1, num2: num1 - num2,
    '*': lambda num1, num2: num1 * num2,
    '/': lambda num1, num2: num1 / num2,
    '%': lambda num1, num2: (
        num1 % num2 if type(num1) is int and type(num2) is int else fmod(num1, num2)
    ),
    '^': lambda num1, num2: (
        num1 ** num2 if type(num1) is int and type(num2) is int else pow(num1, num2)
    ),
}

funcDict = {
    "sin": sin,
    "cos": cos,
    "tan": tan,
    "asin": asin,
    "acos": acos,
    "atan": atan,
    "log": log,
    "ln": ln,
}

varDict = {"ans": 0, "pi": pi, "e": e, "inf": float('inf')}


def isNameChar(char: str) -> bool:
    """Checks if a character can be in a variable name.

    Args:
        char (str): character to check

    Returns:
        bool: whether character can be in a variable name
    """
    return char.isalpha() or char == '_'


def isNumChar(char: str) -> bool:
    """Checks if a character can be in a number.

    Args:
        char (str): character to check

    Returns:
        bool: whether character can be in a number
    """
    return char.isdigit() or char == '.'  # or char == '-' #minus?


def isNumStr(num: str) -> bool:
    """Checks if a string is a number

    Args:
        num (str): number to check

    Returns:
        bool: whether character can be in a number
    """
    pointNotReached = True
    eNotReached = True
    for i in range(len(num)):
        char = num[i]
        if not char.isdigit():
            if char == '.' and pointNotReached and eNotReached:
                pointNotReached = False
            elif char == '-' and i == 0:
                pass
            elif (
                char == 'e'
                and eNotReached
                and i < len(num) - 1
                and (num[i + 1] == '-' or num[i + 1] == '+')
            ):
                eNotReached = False
            elif (char == '-' or char == '+') and i > 1 and num[i - 1] == 'e':
                pass
            else:
                return False
    return True if num else False


def isReservedVarName(name: str) -> bool:
    """Checks if a variable name is reserved

    Args:
        name (str): variable name

    Returns:
        bool: whether variable name is reserved
    """
    return name in funcDict or name in [
        "ans",
        "pi",
        "e",
        "inf",
        "intro",
        "help",
        "store",
        "clear",
        "list",
    ]


def isValidVarName(name: str) -> bool:
    """Checks if a variable name is valid

    Args:
        name (str): variable name

    Returns:
        bool: whether variable name is valid
    """
    for char in name:
        if not isNameChar(char):
            return False
    return True if name else False


def isUnaryMinus(eq: str, index: int) -> bool:
    """Checks if a minus sign at a given index is a unary minus.

    Args:
        eq (str): equation string
        index (int): index of the minus

    Returns:
        bool: whether minus sign is unary
    """
    return (
        True if not index or eq[index - 1] in opDict or eq[index - 1] in '()' else False
    )


def isFloatSign(eq: str, index: int) -> bool:
    """Checks if a plus or minus sign at a given index is a floating point exponent sign.

    Args:
        eq (str): equation string
        index (int): index of the plus or minus

    Returns:
        bool: whether plus or minus sign is a floating point exponent sign
    """
    return (
        True
        if index > 1
        and index < len(eq) - 1
        and eq[index - 2].isdigit()
        and eq[index - 1] == 'e'
        and eq[index + 1].isdigit()
        else False
    )


def isFloatExponent(eq: str, index: int) -> bool:
    """Checks if an e at a given index is a floating point exponent.

    Args:
        eq (str): equation string
        index (int): index of the e

    Returns:
        bool: whether e is a floating point exponent
    """
    return (
        True
        if index > 0
        and index < len(eq) - 2
        and eq[index - 1].isdigit()
        and (eq[index + 1] == '-' or eq[index + 1] == '+')
        and eq[index + 2].isdigit()
        else False
    )


def cleanUpUnaries(eq: str) -> str:
    """Cleans up unaries in an equation string

    Args:
        eq (str): equation string

    Returns:
        str: equation string with cleaned unaries
    """
    retEq = ""
    start = 0
    i = 0
    while i < len(eq):
        if eq[i] == '-' or eq[i] == '+':
            minCount = 0
            for j in range(i, len(eq)):
                if eq[j] == '-':
                    minCount += 1
                elif eq[j] != '+':
                    break
            if j - i > 1:
                retEq += eq[start:i]
                if minCount % 2 == 1:
                    retEq += '-'
                elif i and (isNameChar(eq[i - 1]) or isNumChar(eq[i - 1])):
                    retEq += '+'
                i = j
                start = j
        i += 1
    retEq += eq[start:]
    return retEq


def toNum(num: str) -> int | float:
    """Convert a string that is a number or variable to an int or float.

    Args:
        num (str): number or variable string

    Raises:
        KeyError: the variable is not defined

    Returns:
        int | float: value of the string
    """
    if isNumStr(num):
        return float(num) if '.' in num or 'e' in num else int(num)
    elif num in varDict:
        return varDict[num]
    else:
        raise KeyError(f"{num} is not a defined variable")


def storeVar(name: str, eq: str) -> str:
    """Stores a variable.

    Args:
        name (str): name of the variable
        eq (str): equation string to store in the variable

    Raises:
        KeyError: name is a reserved name
        SyntaxError: name is not a valid variable name

    Returns:
        str: success message
    """
    if isReservedVarName(name):
        raise KeyError(f"{name} is reserved")
    elif isValidVarName(name):
        storeStr = evaluate(eq)
        varDict[name] = toNum(storeStr)
        return str(storeStr) + " stored as " + name
    else:
        raise SyntaxError(f"{name} is not a valid variable name")


def clearVar(name: str = None) -> str:
    """Clears a variable or all user-set variables.

    Args:
        name (str, optional): variable to clear. Defaults to None, in which case it clears everything.

    Raises:
        KeyError: variable can't be cleared
        KeyError: variable isn't defined

    Returns:
        str: success message
    """
    if name:
        if name in ["ans", "pi", "e", "inf"]:
            raise KeyError(f"You can't clear {name}")
        elif name in varDict:
            return "Cleared " + name + " = " + str(varDict.pop(name))
        else:
            raise KeyError(f"{name} is not a defined variable")
    else:
        retStr = ""
        for key in list(varDict.keys()):
            if key not in ["ans", "pi", "e", "inf"]:
                retStr += "Cleared " + key + " = " + str(varDict.pop(key)) + "\n"
        return retStr[:-1]


def containsOps(eq: str) -> bool:
    """Checks if a string contains any operations.

    Args:
        eq (str): equation string

    Returns:
        bool: whether any ops are in the string
    """
    for i in range(len(eq)):
        char = eq[i]
        if char in opDict:
            if not (
                (char == '-' and isUnaryMinus(eq, i))
                or ((char == '-' or char == '+') and isFloatSign(eq, i))
            ):
                return True
    return False


def getParenList(eq: str) -> list[tuple]:
    """Given a string, finds the indices of all corresponding pairs of open and close parentheses.

    Args:
        eq (str): equation string

    Raises:
        SyntaxError: Unmatched ')'
        SyntaxError: Unmatched '('

    Returns:
        list[tuple]: list of tuples of the form (x,y), where x and y are the indices of the open and close parens, respectively. Returns [] if the string doesn't contain any parens.
    """
    stack = []
    pairs = []
    for i in range(len(eq)):
        char = eq[i]
        if char == '(':
            stack.append(i)
        elif char == ')':
            if stack:
                open_i = stack.pop()
                pairs.append((open_i, i))
            else:
                raise SyntaxError(f"Unmatched ')' at index {i}")
    if stack:
        if len(stack) == 1:
            raise SyntaxError(f"Unmatched '(' at index {stack[0]}")
        else:
            raise SyntaxError(f"Unmatched '(' at indices {stack}")
    # pairs.sort(key=lambda pair: pair[0])
    return pairs


def getOpIndexDict(eq: str) -> dict[str, list[int]]:
    """Given a string, finds the indices of all operator symbols.

    Args:
        eq (str): equation string

    Returns:
        dict[str, list[int]]: dict with keys corresponding to the operator symbols ('+', '-', '*', '/', '%', '^') and values corresponding to the indices of each of the symbols; unary minuses are in '~'.
    """
    retDict = {'+': [], '-': [], '*': [], '/': [], '%': [], '^': [], '~': []}
    for i in range(len(eq)):
        char = eq[i]
        if char == '-' and isUnaryMinus(eq, i):
            char = '~'
        elif (char == '-' or char == '+') and isFloatSign(eq, i):
            char = '&'
        if char in retDict:
            retDict[char].append(i)
    return retDict


def getFirstOp(ops: dict[str, list[int]]) -> tuple[str, int] | None:
    """Given a dictionary of the indices of operator symbols for an equation string with no parens, finds the index and type of the first operator to be evaluated (using PEMDAS)

    Args:
        ops (dict[str, list[int]]): dictionary of the indices of operator symbols

    Returns:
        tuple[str,int] | None: operator symbol and its index
    """
    retTup = None
    if ops['^']:
        if len(ops['^']) > 1:
            opList = []
            for value in ops.values():
                if value:
                    for item in value:
                        opList.append(item)
            opList.sort()
            if opList == ops['^']:
                retTup = '^', ops['^'][-1]
            else:
                for i in range(len(opList)):
                    if opList[i] in ops['^']:
                        if i == len(opList) - 1 or opList[i + 1] not in ops['^']:
                            retTup = '^', opList[i]
                            break
        else:
            retTup = '^', ops['^'][0]
    elif ops['*'] or ops['/'] or ops['%']:
        if ops['*']:
            retTup = '*', ops['*'][0]
        if ops['/'] and (not retTup or ops['/'][0] < retTup[1]):
            retTup = '/', ops['/'][0]
        if ops['%'] and (not retTup or ops['%'][0] < retTup[1]):
            retTup = '%', ops['%'][0]
    elif ops['+'] or ops['-']:
        if ops['+']:
            retTup = '+', ops['+'][0]
        if ops['-'] and (not retTup or ops['-'][0] < retTup[1]):
            retTup = '-', ops['-'][0]
    return retTup


def getStartBefore(eq: str, index: int) -> int:
    """Gets the index to start slicing at before the index of a character.

    Args:
        eq (str): equation string
        index (int): index of the character

    Raises:
        KeyError: the variable is not defined
        SyntaxError: the number is not valid
        SyntaxError: the character just before the index is an operator.
        SyntaxError: the character just before the index is not valid for numbers or variables.

    Returns:
        int: the index to start slicing at
    """
    if index == 0:
        raise SyntaxError("the operator is at the start of the string")
    if isNameChar(eq[index - 1]):
        retNum = None
        for i in range(index - 1, -1, -1):
            if not isNameChar(eq[i]):
                retNum = i + 1
                break
        if not retNum:
            retNum = 0
        if eq[retNum:index] not in varDict and eq[retNum:index] not in funcDict:
            raise KeyError(f"{eq[retNum:index]} is not a defined variable")
        return retNum
    elif isNumChar(eq[index - 1]):
        retNum = None
        for i in range(index - 1, -1, -1):
            if not isNumChar(eq[i]):
                if not (
                    (eq[i] == '-' and isUnaryMinus(eq, i))
                    or (eq[i] == 'e' and isFloatExponent(eq, i))
                    or ((eq[i] == '-' or eq[i] == '+') and isFloatSign(eq, i))
                ):
                    retNum = i + 1
                    break
        if not retNum:
            retNum = 0
        if not isNumStr(eq[retNum:index]):
            raise SyntaxError(f"{eq[retNum:index]} is not a valid number")
        return retNum
    elif eq[index - 1] == '(' or eq[index - 1] == ')':
        return index
    elif eq[index - 1] in opDict:
        raise SyntaxError(f"{eq[index - 1]} cannot be just before {eq[index]}")
    else:
        raise SyntaxError(f"{eq[index - 1]} is not a valid character for either a number or a variable") # fmt: skip


def getEndAfter(eq: str, index: int) -> int:
    """Gets the index to end slicing at after the index of a character.

    Args:
        eq (str): equation string
        index (int): index of the character

    Raises:
        KeyError: the variable is not defined
        SyntaxError: the number is not valid
        SyntaxError: the character just after the index is an operator.
        SyntaxError: the character just after the index is not valid for numbers or variables.

    Returns:
        int: the index to end slicing at
    """
    if index == len(eq) - 1:
        raise SyntaxError("the operator is at the end of the string")
    if isNameChar(eq[index + 1]):
        retNum = None
        for i in range(index + 1, len(eq) - 1):
            if not isNameChar(eq[i]):
                retNum = i
                break
        if not retNum:
            retNum = len(eq)
        if (
            eq[index + 1 : retNum] not in varDict
            and eq[index + 1 : retNum] not in funcDict
        ):
            raise KeyError(f"{eq[index+1:retNum]} is not a defined variable")
        return retNum
    elif isNumChar(eq[index + 1]) or (
        eq[index + 1] == '-' and isUnaryMinus(eq, index + 1)
    ):
        retNum = None
        for i in range(index + 1, len(eq) - 1):
            if not isNumChar(eq[i]):
                if not (
                    (eq[i] == '-' and isUnaryMinus(eq, i))
                    or (eq[i] == 'e' and isFloatExponent(eq, i))
                    or ((eq[i] == '-' or eq[i] == '+') and isFloatSign(eq, i))
                ):
                    retNum = i
                    break
        if not retNum:
            retNum = len(eq)
        if not isNumStr(eq[index + 1 : retNum]):
            raise SyntaxError(f"{eq[index+1:retNum]} is not a valid number")
        return retNum
    elif eq[index + 1] == '(' or eq[index + 1] == ')':
        return index + 1
    elif eq[index + 1] in opDict:
        raise SyntaxError(f"{eq[index + 1]} cannot be just after {eq[index]}")
    else:
        raise SyntaxError(
            f"{eq[index +1]} is not a valid character for either a number or a variable"
        )


def fixNegativeBases(eq: str, ops: dict[str, list[int]]) -> str:
    """Fix negative bases for exponents in the equation

    Args:
        eq (str): equation string
        ops (dict[str, list[int]]): op list

    Returns:
        str: equation string with fixed bases
    """
    retEq = ""
    start = 0
    i = 0
    powList = ops['^']

    for i in powList:
        if isNumChar(eq[i - 1]) or isNameChar(eq[i - 1]):
            startIndex = getStartBefore(eq, i)
            if eq[startIndex] == '-' and isUnaryMinus(eq, startIndex):
                retEq += eq[start : startIndex + 1] + "1*"
                start = startIndex + 1
    retEq += eq[start:]
    return retEq


def fixNegativeVars(eq: str, ops: dict[str, list[int]]) -> str:
    """Fix negative variables in the equation

    Args:
        eq (str): equation string
        ops (dict[str, list[int]]): op list

    Returns:
        str: equation string with fixed variables
    """
    retEq = ""
    start = 0
    i = 0
    negList = ops['~']
    for i in negList:
        if isNameChar(eq[i + 1]):
            retEq += eq[start : i + 1] + "1*"
            start = i + 1
    retEq += eq[start:]
    return retEq


def evalOpsNoParens(eq: str) -> str:
    """Evaluates an equation string that doesn't contain any parentheses.

    Args:
        eq (str): equation string

    Returns:
        str: evaluation of the equation string
    """
    retEq = eq
    opIndexDict = getOpIndexDict(retEq)
    firstOp = getFirstOp(opIndexDict)
    while firstOp:  # while there are still operators in the string
        firstOpKind = firstOp[0]
        firstOpIndex = firstOp[1]
        num1Start = getStartBefore(retEq, firstOpIndex)
        num2End = getEndAfter(retEq, firstOpIndex)
        num1Str = retEq[num1Start:firstOpIndex]
        num2Str = retEq[firstOpIndex + 1 : num2End]
        num1 = toNum(num1Str)
        num2 = toNum(num2Str)
        result = str(opDict[firstOpKind](num1, num2))
        # if result == "inf":
        #     raise
        retEq = cleanUpUnaries(retEq[:num1Start] + result + retEq[num2End:])
        opIndexDict = getOpIndexDict(retEq)
        firstOp = getFirstOp(opIndexDict)
    if not isNumStr(retEq):
        retEq = str(toNum(retEq))
    return retEq


def replaceSectionNoParens(eq: str, parenTup: tuple[int]) -> str:
    """Replace a section between parens with its evaluation while keeping correct syntax.

    Args:
        eq (str): equation string
        parenTup (tuple[int]): tuple with the indices of the parens

    Returns:
        str: equation string with the section replaced with its evaluation
    """
    startChar = eq[parenTup[0] - 1] if parenTup[0] else None
    endChar = eq[parenTup[1] + 1] if parenTup[1] < len(eq) - 1 else None
    retEq = eq[: parenTup[0]]
    eval = evalOpsNoParens(eq[parenTup[0] + 1 : parenTup[1]])
    if (startChar in opDict or startChar == '(' or not startChar) and (
        endChar in opDict or endChar == ')' or not endChar
    ):
        # if both ends of the section are next to operators, parens, or the ends of the string, then just insert the value
        retEq += eval
    elif (
        startChar
        and startChar not in opDict
        and eq[getStartBefore(eq, parenTup[0]) : parenTup[0]] in funcDict
    ):
        # if there is a function just before the section
        retEq += '(' + eval + ')'
    else:
        if startChar not in opDict and startChar:
            retEq += "*"
        retEq += eval
        if endChar not in opDict and endChar:
            retEq += "*"
    retEq += eq[parenTup[1] + 1 :]
    return cleanUpUnaries(retEq)


def replaceExpParens(eq: str, parenTup: tuple[int]) -> str:
    """Replace an expression between parens that may have a function before it with its evaluation while keeping correct syntax.

    Args:
        eq (str): equation string
        parenTup (tuple[int]): tuple with the indices of the parens

    Returns:
        str: equation string with the expression (and function, if applicable) replaced with its evaluation
    """
    startChar = eq[parenTup[0] - 1] if parenTup[0] else None
    endChar = eq[parenTup[1] + 1] if parenTup[1] < len(eq) - 1 else None
    retEq = None
    eval = None
    if (
        startChar
        and startChar not in opDict
        and eq[getStartBefore(eq, parenTup[0]) : parenTup[0]] in funcDict
    ):
        funcStart = getStartBefore(eq, parenTup[0])
        funcStr = eq[funcStart : parenTup[0]]
        startChar = eq[funcStart - 1] if funcStart else None
        retEq = eq[:funcStart]
        eval = str(funcDict[funcStr](toNum(eq[parenTup[0] + 1 : parenTup[1]])))
    else:
        retEq = eq[: parenTup[0]]
        eval = eq[parenTup[0] + 1 : parenTup[1]]
    if (startChar in opDict or startChar == '(' or not startChar) and (
        endChar in opDict or endChar == ')' or not endChar
    ):
        # if both ends of the section are next to operators, parens, or the ends of the string, then just insert the value
        retEq += eval
    else:
        if startChar not in opDict and startChar:
            retEq += "*"
        retEq += eval
        if endChar not in opDict and endChar:
            retEq += "*"
    retEq += eq[parenTup[1] + 1 :]
    return cleanUpUnaries(retEq)


def cleanInput(eq: str) -> str:
    """Clean up input equation string.

    Args:
        eq (str): equation string

    Returns:
        str: cleaned equation string
    """
    retEq = cleanUpUnaries(eq.replace(" ", ""))
    retEq = fixNegativeBases(retEq, getOpIndexDict(retEq))
    retEq = fixNegativeVars(retEq, getOpIndexDict(retEq))
    return retEq


def evaluate(eq: str) -> str:
    retEq = cleanInput(eq)
    while '(' in retEq or ')' in retEq:
        parenList = getParenList(retEq)
        parenTup = parenList[0]
        if not containsOps(retEq[parenTup[0] + 1 : parenTup[1]]):
            retEq = replaceExpParens(retEq, parenTup)
        else:
            retEq = replaceSectionNoParens(retEq, parenTup)
    return evalOpsNoParens(retEq)


def testEvals() -> None:
    # eval tests
    assert_equal(evaluate("1/2((3+4)*(5+6)/7*8)(9+10)11"), "9196.0")
    assert_equal(evaluate("2*-3+4"), "-2")
    assert_equal(evaluate("10-4/2"), "8.0")
    assert_equal(evaluate("(10-4)/2"), "3.0")
    assert_equal(evaluate("2 * 3 ^ 2"), "18")
    assert_equal(evaluate("10 % 3 + 5"), "6")
    assert_equal(evaluate("sin(0)"), "0.0")
    assert_equal(evaluate("cos(pi)"), "-1.0")
    assert_equal(evaluate("tan(pi/4)"), "0.9999999999999999")
    assert_equal(evaluate("log(100)"), "2.0")
    assert_equal(evaluate("ln(e)"), "1.0")
    assert_equal(evaluate("asin(1) * 2"), str(pi))
    assert_equal(evaluate("asin(2^0.5/2)"), "0.7853981633974484")
    assert_equal(evaluate("atan(1)"), "0.7853981633974483")
    assert_equal(evaluate("16^0.5"), "4.0")
    assert_equal(evaluate("16^-0.5"), "0.25")
    assert_equal(evaluate("sin(cos(0))"), "0.8414709848078965")
    assert_equal(evaluate("3 + 4 * 2 / (1 - 5) ^ 2"), "3.5")
    assert_equal(evaluate("2 ^ 3 ^ 2"), "512")
    assert_equal(evaluate("6+2 ^ 3 ^ 2+4"), "522")
    assert_equal(evaluate("sin(0.5) ^ 2 + cos(0.5) ^ 2"), "1.0")
    assert_equal(evaluate("log(1000) * 2 - 5"), "1.0")
    assert_equal(evaluate("2 * sin(30 * 3.14159 / 180)"), "0.9999992339745114")
    assert_equal(evaluate("(ln(10) * 2) % 3"), "1.6051701859880918")
    assert_equal(evaluate("-5 ^ 2"), "-25")
    assert_equal(evaluate("2--3"), "5")
    assert_equal(evaluate("2+-3"), "-1")
    assert_equal(evaluate("sin(-pi/2)"), "-1.0")
    assert_equal(evaluate("10 / 2 / 5"), "1.0")
    assert_equal(evaluate("2^3+3^2"), "17")
    assert_equal(evaluate("sin(2*-pi)"), "2.4492935982947064e-16")
    assert_equal(evaluate("sin(2*-pi)+1"), "1.0000000000000002")
    assert_equal(evaluate("2e+3 + 3e+2"), "2300.0")
    assert_equal(evaluate("1.5e+2 * 2e-1"), "30.0")
    assert_equal(evaluate("(2e+3) / (4e+2)"), "5.0")
    assert_equal(evaluate("sin(1e-6)"), "9.999999999998333e-07")
    assert_equal(evaluate("log(1e+3)"), "3.0")
    assert_equal(evaluate("2.5e+1 ^ 2"), "625.0")
    assert_equal(evaluate("1e+0 + 2e-1 + 3e-2"), "1.23")
    # Division by zero
    assert_equal(parse("1/0"), "ZeroDivisionError: division by zero")
    # Modulo with floats
    assert_equal(evaluate("5.5 % 2"), "1.5")
    assert_equal(evaluate("2 % 0.5"), "0.0")
    # Exponentiation edge cases
    assert_equal(evaluate("0 ^ 0"), "1")
    assert_equal(evaluate("0 ^ 5"), "0")
    assert_equal(evaluate("5 ^ 0"), "1")
    assert_equal(evaluate("(-2) ^ 2"), "4")
    assert_equal(evaluate("(-2) ^ 3"), "-8")
    assert_equal(parse("1e+308 * 2"), "= inf")
    assert_equal(evaluate("1e-308 / 1e+308"), "0.0")
    # Nested parentheses
    assert_equal(evaluate("(((1 + 2)))"), "3")
    assert_equal(evaluate("((1 + 2) * (3 + 4))"), "21")
    assert_equal(evaluate("(1 + (2 * (3 + (4 * 5))))"), "47")
    # Empty parentheses
    assert_equal(parse("()"), "Name Error:  is not a defined variable")
    assert_equal(parse("sin()"), "Name Error:  is not a defined variable")
    # Unbalanced parentheses
    assert_equal(parse("(1 + 2"), "Syntax Error: Unmatched '(' at index 0")
    assert_equal(parse("1 + 2)"), "Syntax Error: Unmatched ')' at index 3")
    assert_equal(parse("asin(2)"), "ValueError: math domain error")
    assert_equal(parse("acos(2)"), "ValueError: math domain error")
    assert_equal(parse("log(0)"), "ValueError: math domain error")
    assert_equal(parse("log(-1)"), "ValueError: math domain error")
    assert_equal(parse("ln(0)"), "ValueError: math domain error")
    assert_equal(parse("ln(-1)"), "ValueError: math domain error")
    assert_equal(evaluate("sin(cos(tan(0)))"), "0.8414709848078965")
    assert_equal(evaluate("log(sin(pi/2))"), "0.0")
    # Implicit multiplication
    assert_equal(parse("2x"), "Name Error: 2x is not a defined variable")
    assert_equal(evaluate("2(3+4)"), "14")
    assert_equal(evaluate("(3+4)2"), "14")
    assert_equal(evaluate("sin(pi)cos(0)"), "1.2246467991473532e-16")
    # Invalid expressions
    assert_equal(evaluate("1 + + 2"), "3")
    assert_equal(parse("1 * * 2"), "Syntax Error: * cannot be just after *")
    assert_equal(parse("sin 2"), "Name Error: sin2 is not a defined variable")
    assert_equal(parse("1 + "), "Syntax Error: the operator is at the end of the string") # fmt: skip
    assert_equal(parse("+ 1"), "Syntax Error: the operator is at the start of the string") # fmt: skip
    # Invalid characters
    assert_equal(parse("1 @ 2"), "Name Error: 1@2 is not a defined variable")
    assert_equal(parse("1 & 2"), "Name Error: 1&2 is not a defined variable")
    # Variable assignment and usage
    assert_equal(parse("store(x, 5)"), "5 stored as x")
    assert_equal(parse("x + 3"), "= 8")
    assert_equal(parse("store(y, x * 2)"), "10 stored as y")
    assert_equal(parse("y"), "= 10")
    # Reserved variable names
    assert_equal(parse("store(sin, 5)"), "Name Error: sin is reserved")
    assert_equal(parse("store(ans, 5)"), "Name Error: ans is reserved")
    assert_equal(parse("store(123, 5)"), "Syntax Error: 123 is not a valid variable name") # fmt: skip
    assert_equal(parse("store(x-y, 5)"), "Syntax Error: x-y is not a valid variable name") # fmt: skip
    # Store command variations
    assert_equal(parse("store()"), "Syntax Error:  is not a valid variable name")
    assert_equal(parse("store(x,)"), "Name Error:  is not a defined variable")
    assert_equal(parse("store(,5)"), "Syntax Error:  is not a valid variable name")
    # Clear command
    assert_equal(parse("clear(x)"), "Cleared x = 5")
    assert_equal(parse("clear(pi)"), "Name Error: You can't clear pi")
    assert_equal(parse("clear(nonexistent)"), "Name Error: nonexistent is not a defined variable") # fmt: skip
    # List command
    assert_equal(parse("list"), "ans = 10\ny = 10")

def introStr() -> str:
    return "Welcome to Max's Calculator Program! Type \"help\" for more information or \"intro\" to reprint this."


def helpStr(helpPage: str | None = None) -> str:
    funcNames = ["functions", "function", "funcs", "func", "f"]
    opNames = ["operators", "operator", "ops", "op", "o"]
    varNames = ["variables", "variable", "vars", "var", "v"]
    retStr = ""
    if helpPage not in opNames and helpPage not in varNames:
        retStr += "This calculator supports the following functions: sin, cos, tan, asin, acos, atan, log, and ln;\nthe input of a function must be enclosed in parentheses. log is the base-10 logarithm.\n"
    if helpPage not in funcNames and helpPage not in varNames:
        retStr += "This calculator supports the following operators: +, -, *, /, %, and ^.\nA * must be put between coefficients and variables.\n"
    if helpPage not in funcNames and helpPage not in opNames:
        retStr += "This calculator starts with the following variables: ans, pi, and e.\nans automatically stores the result of the last line.\nType \"store(variable)\" to store the last line in a variable,\nor \"store(variable,x)\" to store x in a variable.\nType \"clear(variable)\" to clear a variable or \"clear()\" to clear all variables.\nType \"list\" to list all variables.\nVariable names must consist of only alphabetic characters and underscores\nand cannot be function names, commands, ans, pi, or e.\n"
    return retStr[:-1]


def allVariablesStr() -> str:
    retStr = ""
    for name in varDict:
        if name not in ["pi", "e", "inf"]:
            retStr += name + " = " + str(varDict[name]) + "\n"
    return retStr[:-1]


def parse(userIn: str) -> str:
    """Parse user input.

    Args:
        userIn (str): user input

    Raises:
        SyntaxError: invalid argument for store
        SyntaxError: invalid argument for clear

    Returns:
        str: result or success message
    """
    try:
        if userIn == "intro":
            return introStr()
        elif userIn[:4] == "help":
            return helpStr(
                userIn[4:].replace(" ", "").replace("(", "").replace(")", "")
            )
        elif userIn[:6] == "store(":
            storeStr = userIn[5:].replace(" ", "")
            if storeStr and storeStr[-1] == ')':
                if storeStr.count(',') == 0:
                    return storeVar(storeStr[1:-1], str(varDict["ans"]))
                else:
                    storeList = storeStr[1:-1].split(",")
                    return storeVar(storeList[0], storeList[1])
            else:
                raise SyntaxError(f"{storeStr} is not a valid argument for store()")
        elif userIn[:5] == "clear":
            clearStr = userIn[5:].replace(" ", "")
            if not clearStr or clearStr == "()":
                return clearVar()
            elif (
                clearStr
                and clearStr[-1] == ')'
                and clearStr.count('(') == 1
                and clearStr.count(')') == 1
            ):
                return clearVar(clearStr[1:-1])
            else:
                raise SyntaxError(f"{clearStr} is not a valid argument for clear()")
        elif userIn == "list":
            return allVariablesStr()
        else:
            result = evaluate(userIn)
            varDict["ans"] = toNum(result)
            return "= " + result
    except KeyError as err:
        return "Name Error: " + str(err)[1:-1]
    except SyntaxError as err:
        return "Syntax Error: " + str(err)
    except ZeroDivisionError as err:
        return "ZeroDivisionError: " + str(err)
    except ValueError as err:
        return "ValueError: " + str(err)


def main() -> None:
    print(introStr())
    while True:
        userIn = input()
        print(parse(userIn))


testEvals()
# main()
