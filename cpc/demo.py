"""A runnable, conceptual sketch of one card-driven CPC multiplication."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Mapping

DEMO_OUTPUT_QUANTUM = Decimal("0.01")


@dataclass(frozen=True)
class Card:
    card_id: str
    control_code: str
    fields: Mapping[str, str]


@dataclass(frozen=True)
class ProgramPickup:
    level: int
    exit: str


@dataclass(frozen=True)
class ControlPanel:
    selectors: Mapping[str, ProgramPickup]
    wiring: Mapping[tuple[int, str], str]

    def select_program(self, control_code: str) -> ProgramPickup:
        try:
            return self.selectors[control_code]
        except KeyError as exc:
            raise ValueError(f"Unknown card control code: {control_code}") from exc

    def action_for(self, pickup: ProgramPickup) -> str:
        try:
            return self.wiring[(pickup.level, pickup.exit)]
        except KeyError as exc:
            raise ValueError(
                f"No panel action wired to level {pickup.level}, exit {pickup.exit}"
            ) from exc


class CardUnit412:
    """Expose the demo's abstract control-read and factor-read stages."""

    def read_controls(self, card: Card) -> str:
        return card.control_code

    def read_factors(self, card: Card) -> dict[str, Decimal]:
        factors: dict[str, Decimal] = {}
        for name in ("A", "B"):
            try:
                raw_value = card.fields[name]
            except KeyError as exc:
                raise ValueError(
                    f"Card {card.card_id} is missing factor {name}"
                ) from exc
            try:
                value = Decimal(raw_value)
            except InvalidOperation as exc:
                raise ValueError(
                    f"Card {card.card_id} has invalid factor {name}: {raw_value!r}"
                ) from exc
            if not value.is_finite():
                raise ValueError(
                    f"Card {card.card_id} has non-finite factor {name}: {raw_value!r}"
                )
            factors[name] = value
        return factors


@dataclass
class Calculator605:
    factor_storage: dict[str, Decimal] = field(default_factory=dict)
    counter: Decimal = Decimal("0.00")

    def load_factors(self, factors: Mapping[str, Decimal]) -> None:
        self.factor_storage.update(factors)

    def multiply(self) -> Decimal:
        try:
            product = self.factor_storage["A"] * self.factor_storage["B"]
        except KeyError as exc:
            raise ValueError(f"Factor {exc.args[0]} has not been loaded") from exc
        if not product.is_finite():
            raise ValueError("Multiplication produced a non-finite result")
        self.counter = product.quantize(
            DEMO_OUTPUT_QUANTUM, rounding=ROUND_HALF_UP
        )
        return self.counter

    def read_out_counter(self) -> Decimal:
        return self.counter


@dataclass(frozen=True)
class DemoResult:
    card_id: str
    value: Decimal
    trace: tuple[str, ...]


DEMO_CARD = Card(
    card_id="17",
    control_code="MULTIPLY",
    fields={"A": "12.50", "B": "4.00"},
)

DEMO_PANEL = ControlPanel(
    selectors={"MULTIPLY": ProgramPickup(level=2, exit="A")},
    wiring={(2, "A"): "multiply"},
)


def run_demo(
    card: Card = DEMO_CARD,
    panel: ControlPanel = DEMO_PANEL,
) -> DemoResult:
    """Run the one-card sketch and return its result plus an inspectable trace."""
    reader = CardUnit412()
    calculator = Calculator605()
    trace: list[str] = []

    control_code = reader.read_controls(card)
    pickup = panel.select_program(control_code)
    trace.append(
        f"card={card.card_id} stage=READ_CONTROLS code={control_code} "
        f"-> level={pickup.level} exit={pickup.exit}"
    )

    factors = reader.read_factors(card)
    calculator.load_factors(factors)
    trace.append(
        f"card={card.card_id} stage=READ_FACTORS "
        f"A={factors['A']:.2f} B={factors['B']:.2f} -> 605.factor_storage"
    )

    action = panel.action_for(pickup)
    if action != "multiply":
        raise ValueError(f"Unsupported demo panel action: {action}")
    result = calculator.multiply()
    trace.append(
        f"card={card.card_id} level={pickup.level} exit={pickup.exit} "
        f"op=MULTIPLY counter={result:.2f}"
    )

    output = calculator.read_out_counter()
    trace.append(f"card={card.card_id} stage=READOUT result={output:.2f}")
    return DemoResult(card_id=card.card_id, value=output, trace=tuple(trace))


def main() -> None:
    result = run_demo()
    print("CPC conceptual demo: one card, one multiplication")
    for event in result.trace:
        print(event)
    print(f"OUTPUT card={result.card_id} value={result.value:.2f}")


if __name__ == "__main__":
    main()
