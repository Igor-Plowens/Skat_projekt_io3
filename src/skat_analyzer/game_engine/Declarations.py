from enum import IntEnum


class Declarations(IntEnum):
    NoAdditional = 0
    Schneider = 3
    Schwarz = 5
    Ouvert = 6


class DeclarationsNull(IntEnum):
    NoAdditional = 0
    Ouvert = 1
