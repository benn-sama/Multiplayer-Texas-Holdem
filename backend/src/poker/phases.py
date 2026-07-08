from __future__ import annotations
from typing import TYPE_CHECKING

from poker.card import Card

from .poker_game import PokerPhase
from .poker_player import PlayerStatus, PokerPlayer
from .hand_ranker import get_best_hand, HandResult

if TYPE_CHECKING:
    from .poker_game import PokerGame


####################################
####### Pre Flop Phase  ############
class PreFlop(PokerPhase):
    def start(self) -> None:
        game: PokerGame = self.poker_game
        players: list[PokerPlayer] = game.players
        num: int = len(players)
        sb: PokerPlayer = players[(game.dealer_index + 1) % num]
        bb: PokerPlayer = players[(game.dealer_index + 2) % num]

        sb.bet(min(game.small_blind, sb.chips))
        bb.bet(min(game.big_blind, bb.chips))
        game.current_bet = bb.current_bet

        for player in game.players:
            player.hole_cards = [game.deck.draw(), game.deck.draw()]
        
        game.start_betting_round((game.dealer_index + 3) % num)
        #Added a winner check
        if game.check_for_winner():
            return
        game.transition_to(Flop())

####################################

####################################
########### Flop Phase  ############


class Flop(PokerPhase):
    def start(self) -> None:
        game: PokerGame = self.poker_game
        # Card that is burned initally
        game.deck.draw()
        for _ in range(3):
            game.community_cards.append(game.deck.draw())
        game.start_betting_round()
        if game.check_for_winner():
            return
        game.transition_to(Turn())


####################################

####################################
########### Turn Phase  ############


class Turn(PokerPhase):
    def start(self) -> None:
        game: PokerGame = self.poker_game
        # Burn card
        game.deck.draw()
        game.community_cards.append(game.deck.draw())
        game.start_betting_round()
        if game.check_for_winner():
            return
        game.transition_to(River())


####################################

####################################
########### River Phase  ###########


class River(PokerPhase):
    def start(self) -> None:
        game: PokerGame = self.poker_game
        game.deck.draw()
        game.community_cards.append(game.deck.draw())
        game.start_betting_round()
        #Added a check:
        if game.check_for_winner():
            return
        game.transition_to(Showdown())


####################################

####################################
######### Showdown Phase  ##########


class Showdown(PokerPhase):
    def start(self) -> None:
        game: PokerGame = self.poker_game

        active_players: list[PokerPlayer] = [
            p for p in game.players if p.status != PlayerStatus.FOLDED
        ]

        # Should this be in all of the phases?
        if len(active_players) == 1:
            for pot in game.pots:
                active_players[0].chips += pot.amount
                pot.amount = 0
            return

        # Evaluate each of the hands of the players remaning
        player_hands: list[tuple[PokerPlayer, HandResult]] = []
        for player in active_players:
            seven_cards: list[Card] = player.hole_cards + game.community_cards
            best_hand: HandResult = get_best_hand(seven_cards)
            player_hands.append((player, best_hand))

        # Award each pot separately to its eligible players
        for pot in game.pots:
            # Filter to only players eligible for this pot
            eligible_hands: list[tuple[PokerPlayer, HandResult]] = [
                (p, h) for p, h in player_hands
                if p.id in pot.eligible_players
            ]

            # If no eligible players tracked, fall back to all active players
            if not eligible_hands:
                eligible_hands = player_hands

            # Determine the best hand among eligible players
            best_player, best_hand = max(
                eligible_hands,
                key=lambda ph: (
                    ph[1].rank.value,
                    tuple(sorted(ph[1].tiebreakers, reverse=True)),
                ),
            )
            best_key = (
                best_hand.rank.value,
                tuple(sorted(best_hand.tiebreakers, reverse=True)),
            )

            # Find players that tied for best hand in this pot
            winners: list[PokerPlayer] = [
                p
                for p, h in eligible_hands
                if (h.rank.value, tuple(sorted(h.tiebreakers, reverse=True)))
                == best_key
            ]

            # Split this pot among winners
            split_amount: int = pot.amount // len(winners)
            remainder: int = pot.amount % len(winners)

            for winner in winners:
                winner.chips += split_amount

            # Give leftover chips to the first winner
            if remainder:
                winners[0].chips += remainder

            pot.amount = 0
####################################
