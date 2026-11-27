"""Calculadora de orçamento de potência (link budget) para redes FTTH/GPON.

Calcula a perda total de um enlace óptico entre a OLT e a ONT e verifica se a
potência que chega na ONT fica dentro da faixa de operação do equipamento.

Uso:
    python link_budget.py --distancia 12 --splitters 1:8 1:8 --conectores 4 --emendas 6
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field

# Atenuação típica da fibra monomodo (dB/km) por comprimento de onda.
ATENUACAO_FIBRA = {
    1310: 0.35,  # upstream (ONT -> OLT)
    1490: 0.25,  # downstream (OLT -> ONT)
    1550: 0.22,  # vídeo / RF overlay
}

# Perda típica de splitters PLC balanceados (dB), pela razão de divisão.
PERDA_SPLITTER = {
    2: 3.7,
    4: 7.3,
    8: 10.5,
    16: 13.7,
    32: 17.1,
    64: 20.5,
}

PERDA_CONECTOR = 0.5  # dB por conector (SC/APC)
PERDA_EMENDA = 0.1  # dB por emenda por fusão


@dataclass
class ClasseGPON:
    """Limites de potência de uma classe de óptica GPON."""

    nome: str
    tx_min: float  # potência mínima de transmissão da OLT (dBm)
    tx_max: float  # potência máxima de transmissão da OLT (dBm)
    sensibilidade_rx: float  # menor potência que a ONT consegue ler (dBm)
    sobrecarga_rx: float  # maior potência que a ONT aguenta (dBm)


CLASSES = {
    "B+": ClasseGPON("B+", tx_min=1.5, tx_max=5.0, sensibilidade_rx=-27.0, sobrecarga_rx=-8.0),
    "C+": ClasseGPON("C+", tx_min=3.0, tx_max=7.0, sensibilidade_rx=-30.0, sobrecarga_rx=-8.0),
}


@dataclass
class Enlace:
    """Descrição física de um enlace OLT -> ONT."""

    distancia_km: float
    splitters: list[int] = field(default_factory=list)
    conectores: int = 2
    emendas: int = 0
    comprimento_onda: int = 1490
    margem_seguranca: float = 3.0

    def __post_init__(self) -> None:
        if self.distancia_km < 0:
            raise ValueError("A distância não pode ser negativa.")
        if self.conectores < 0 or self.emendas < 0:
            raise ValueError("Conectores e emendas não podem ser negativos.")
        if self.comprimento_onda not in ATENUACAO_FIBRA:
            raise ValueError(f"Comprimento de onda não suportado: {self.comprimento_onda} nm.")
        for razao in self.splitters:
            if razao not in PERDA_SPLITTER:
                raise ValueError(f"Splitter 1:{razao} não suportado.")

    def perdas(self) -> dict[str, float]:
        """Retorna a perda de cada parte do enlace, em dB."""
        return {
            "fibra": round(self.distancia_km * ATENUACAO_FIBRA[self.comprimento_onda], 2),
            "splitters": round(sum(PERDA_SPLITTER[r] for r in self.splitters), 2),
            "conectores": round(self.conectores * PERDA_CONECTOR, 2),
            "emendas": round(self.emendas * PERDA_EMENDA, 2),
            "margem": round(self.margem_seguranca, 2),
        }

    def perda_total(self) -> float:
        return round(sum(self.perdas().values()), 2)


@dataclass
class Resultado:
    perda_total: float
    rx_pior_caso: float
    rx_melhor_caso: float
    folga: float
    status: str


def avaliar(enlace: Enlace, classe: ClasseGPON) -> Resultado:
    """Calcula a potência na ONT e diz se o enlace funciona."""
    perda = enlace.perda_total()
    rx_pior = round(classe.tx_min - perda, 2)
    rx_melhor = round(classe.tx_max - perda, 2)
    folga = round(rx_pior - classe.sensibilidade_rx, 2)

    if rx_pior < classe.sensibilidade_rx:
        status = "REPROVADO: sinal fraco demais na ONT"
    elif rx_melhor > classe.sobrecarga_rx:
        status = "REPROVADO: sinal forte demais (use atenuador)"
    else:
        status = "APROVADO"
    return Resultado(perda, rx_pior, rx_melhor, folga, status)


def _ler_splitter(texto: str) -> int:
    """Converte '1:8' ou '8' em 8."""
    return int(texto.split(":")[-1])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Orçamento de potência de enlace GPON.")
    parser.add_argument("--distancia", type=float, required=True, help="Distância OLT -> ONT em km")
    parser.add_argument("--splitters", nargs="*", default=[], help="Ex.: 1:8 1:8")
    parser.add_argument("--conectores", type=int, default=2)
    parser.add_argument("--emendas", type=int, default=0)
    parser.add_argument("--lambda", dest="comprimento_onda", type=int, default=1490)
    parser.add_argument("--classe", choices=CLASSES.keys(), default="B+")
    parser.add_argument("--margem", type=float, default=3.0, help="Margem de segurança em dB")
    args = parser.parse_args(argv)

    enlace = Enlace(
        distancia_km=args.distancia,
        splitters=[_ler_splitter(s) for s in args.splitters],
        conectores=args.conectores,
        emendas=args.emendas,
        comprimento_onda=args.comprimento_onda,
        margem_seguranca=args.margem,
    )
    classe = CLASSES[args.classe]
    resultado = avaliar(enlace, classe)

    print(f"Enlace GPON classe {classe.nome} em {enlace.comprimento_onda} nm")
    for parte, valor in enlace.perdas().items():
        print(f"  Perda {parte:<10} {valor:6.2f} dB")
    print(f"  Perda total      {resultado.perda_total:6.2f} dB")
    print(f"Potência na ONT: {resultado.rx_pior_caso} a {resultado.rx_melhor_caso} dBm")
    print(f"Folga sobre a sensibilidade: {resultado.folga} dB")
    print(resultado.status)
    return 0 if resultado.status == "APROVADO" else 1


if __name__ == "__main__":
    raise SystemExit(main())
