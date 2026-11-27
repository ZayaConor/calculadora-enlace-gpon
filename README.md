# Calculadora de enlace GPON (link budget)

Ferramenta de linha de comando em Python que calcula o **orçamento de potência** de um enlace de fibra óptica FTTH/GPON, da OLT até a ONT do cliente, e diz se o sinal vai chegar dentro da faixa de operação do equipamento.

Nasceu da rotina de campo como técnico de fibra: antes de ativar um cliente, vale saber se a soma de distância, splitters, conectores e emendas ainda deixa folga de sinal.

## O que ela calcula

| Item | Valor usado |
|---|---|
| Fibra monomodo | 0,35 dB/km (1310 nm) · 0,25 dB/km (1490 nm) · 0,22 dB/km (1550 nm) |
| Splitter PLC | 1:2 = 3,7 dB · 1:4 = 7,3 · 1:8 = 10,5 · 1:16 = 13,7 · 1:32 = 17,1 · 1:64 = 20,5 |
| Conector SC/APC | 0,5 dB cada |
| Emenda por fusão | 0,1 dB cada |
| Margem de segurança | 3 dB (ajustável) |

Depois compara a potência que chega na ONT com os limites da classe de óptica:

| Classe | Tx da OLT | Sensibilidade da ONT | Sobrecarga |
|---|---|---|---|
| B+ | +1,5 a +5 dBm | −27 dBm | −8 dBm |
| C+ | +3 a +7 dBm | −30 dBm | −8 dBm |

## Como usar

Precisa só do Python 3.10 ou mais novo, sem bibliotecas extras.

```bash
python link_budget.py --distancia 5 --splitters 1:16 --conectores 4
```

```
Enlace GPON classe B+ em 1490 nm
  Perda fibra        1.25 dB
  Perda splitters   13.70 dB
  Perda conectores   2.00 dB
  Perda emendas      0.00 dB
  Perda margem       3.00 dB
  Perda total       19.95 dB
Potência na ONT: -18.45 a -14.95 dBm
Folga sobre a sensibilidade: 8.55 dB
APROVADO
```

Um enlace de 12 km com dois splitters 1:8 em cascata é reprovado na classe B+ (folga de −1,1 dB). Com `--classe C+`, passa.

Opções: `--distancia` (km), `--splitters` (ex.: `1:8 1:8`), `--conectores`, `--emendas`, `--lambda` (1310, 1490 ou 1550), `--classe` (B+ ou C+) e `--margem` (dB).

## Testes

```bash
python -m unittest -v
```

## O que pratiquei

- Conceitos de redes ópticas passivas (GPON, splitters em cascata, classes de óptica)
- Python com `dataclasses`, validação de entrada e `argparse`
- Testes automatizados com `unittest`

Os valores de perda são típicos de mercado. Na prática, confira sempre com o power meter e o OTDR.
