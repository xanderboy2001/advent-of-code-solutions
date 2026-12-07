EXPECTED_1 = [(10185, 13797)]


def locate(name: str, lines: list[str]) -> tuple[int, int]:
    for line in lines:
        tokens = line.split()

        # Three possible line shapes:
        #   "X is at 123,456"       -> 4 tokens
        #   "Y is -2,+8 from X"     -> 5 tokens
        #   "Z is between X and Y"  -> 6 tokens
        #
        # tokens[0]: item name (the thing being defined)
        # tokens[1]: "is"
        # tokens[2]: "at"       -> absolute rule
        #            "between"  -> midpoint rule
        #            "-2,+8"    -> offset coords ("from" rule)
        # tokens[3]: "at"       -> coords, e.g. "123,456"
        #            "between"  -> first point name
        #            "from"     -> the literal word "from"
        # tokens[4]: "at"       -> (doesn't exist)
        #            "between"  -> the literal word "and"
        #            "from"     -> reference point name
        # tokens[5]: "between"  -> second point name
        #            "others"   -> (doesn't exist)
