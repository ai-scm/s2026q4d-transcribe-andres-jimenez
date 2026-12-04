from dataclasses import dataclass


@dataclass(frozen=True)
class SubtitleSegment:

    start: float    #Inicio del tiempo 
    end: float      #Fin del tiempo
    text: str       #Texto traducido