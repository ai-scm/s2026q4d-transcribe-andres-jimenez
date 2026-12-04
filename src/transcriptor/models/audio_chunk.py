from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AudioChunk:

    index: int      #Numero de segmento a procesar
    start: float    #Inicio en el audio original
    end: float      #Fin en el audio original
    path: Path      #Direccion del wav temporal

    @property
    def duration(self) -> float:
        return self.end - self.start