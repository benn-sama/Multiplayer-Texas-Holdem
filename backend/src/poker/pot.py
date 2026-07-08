from dataclasses import dataclass, field


@dataclass
class Pot:
    amount: int = 0
    eligible_players: set[int] = field(default_factory=set)

    def add_bet(self, player_id: int, amount: int):
        self.amount += amount
        self.eligible_players.add(player_id)
