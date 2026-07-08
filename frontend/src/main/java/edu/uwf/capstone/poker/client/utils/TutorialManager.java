package edu.uwf.capstone.poker.client.utils;

import java.util.ArrayList;
import java.util.List;

import org.json.JSONArray;
import org.json.JSONObject;

public class TutorialManager {

    private final List<TutorialStep> steps = new ArrayList<>();
    private int currentIndex = 0;

    public TutorialManager() {
        buildBasicsSteps();
        buildPracticeSteps();
    }

    public TutorialStep getCurrentStep() {
        return currentIndex < steps.size() ? steps.get(currentIndex) : null;
    }

    public TutorialStep nextStep() {
        if (currentIndex < steps.size() - 1) { currentIndex++; return getCurrentStep(); }
        return null;
    }

    public TutorialStep prevStep() {
        if (currentIndex > 0) { currentIndex--; return getCurrentStep(); }
        return null;
    }

    public boolean hasNext() { return currentIndex < steps.size() - 1; }
    public boolean hasPrev() { return currentIndex > 0; }
    public boolean isComplete() { return currentIndex >= steps.size() - 1; }
    public int getStepNumber() { return currentIndex + 1; }
    public int getTotalSteps() { return steps.size(); }
    public void reset() { currentIndex = 0; }

    // ================================
    // Section 1: Learn the Basics
    // ================================

    private void buildBasicsSteps() {
        steps.add(new TutorialStep("basics", "what_is_poker", "What is Texas Hold'em?",
            "Texas Hold'em is a poker game where you compete against other players — not the house.\n\n" +
            "Each player gets 2 private cards, and 5 community cards are shared on the table.\n\n" +
            "Your goal: make the best 5-card hand using any combination of your 2 cards and the 5 community cards.\n\n" +
            "The player with the best hand wins the pot — all the chips bet during the round.",
            null));

        steps.add(new TutorialStep("basics", "cards", "The cards",
            "A standard deck has 52 cards: 4 suits with 13 ranks each.\n\n" +
            "The four suits are Hearts, Diamonds, Clubs, and Spades. In Hold'em, all suits are equal.\n\n" +
            "Ranks go from 2 (lowest) up to Ace (highest):\n" +
            "2, 3, 4, 5, 6, 7, 8, 9, 10, Jack, Queen, King, Ace",
            null));

        steps.add(new TutorialStep("basics", "rankings", "Hand rankings",
            "Here are all 10 poker hands from best to worst.\nThe player with the highest-ranked hand wins!",
            null));

        steps.add(new TutorialStep("basics", "table_layout", "The table",
            "Let's look at the poker table layout.\n\n" +
            "Top/sides: Your opponents with their cards face-down.\n" +
            "Center: 5 community card slots and the pot (total chips bet).\n" +
            "Bottom: Your hand (only you see these), your chip count, and action buttons.",
            null));

        steps.add(new TutorialStep("basics", "blinds", "Blinds and dealing",
            "Before cards are dealt, two players make forced bets called blinds.\n\n" +
            "Small Blind (SB): Posts half the minimum bet (1 chip).\n" +
            "Big Blind (BB): Posts the full minimum bet (2 chips).\n\n" +
            "The Dealer (D) button rotates each hand. Blinds ensure there are always chips to play for.\n\n" +
            "Then each player is dealt 2 private cards called hole cards that only they can see.",
            null));

        steps.add(new TutorialStep("basics", "actions", "Your actions",
            "On your turn, you have 5 possible actions:\n\n" +
            "FOLD — Give up your hand. You lose chips already bet, but risk nothing more.\n\n" +
            "CHECK — Pass without betting. Only available when no one has bet before you.\n\n" +
            "CALL — Match the current bet to stay in the hand.\n\n" +
            "RAISE — Increase the bet. Everyone else must match your raise or fold.\n\n" +
            "ALL IN — Bet all your remaining chips. Use when very confident or short-stacked.",
            null));

        steps.add(new TutorialStep("basics", "rounds", "The four rounds",
            "Each hand has 4 betting rounds. After each round, new community cards appear:\n\n" +
            "1. PreFlop — You see only your 2 hole cards. First betting round.\n\n" +
            "2. Flop — 3 community cards are dealt face-up. Second betting round.\n\n" +
            "3. Turn — 1 more community card is dealt. Third betting round.\n\n" +
            "4. River — The final community card. Last betting round.\n\n" +
            "After the river, remaining players go to showdown.",
            null));

        steps.add(new TutorialStep("basics", "showdown_explain", "Showdown",
            "After the final betting round, all remaining players reveal their cards.\n\n" +
            "The player with the best 5-card hand wins the pot!\n\n" +
            "If two players have the same hand ranking, the pot is split equally.\n\n" +
            "If everyone except one player folds, that player wins automatically — no showdown needed.\n\n" +
            "Now let's play a practice hand!",
            null));
    }

    // ================================
    // Section 2: Play a Practice Hand
    // ================================

    private void buildPracticeSteps() {
        // Step 1: Blinds posted
        steps.add(new TutorialStep("practice", "practice", "Blinds posted",
            "The hand begins! Small blind posts 1 chip, big blind posts 2 chips. " +
            "The pot starts at 3. You haven't acted yet.",
            buildState("hand_started", "PreFlop", new String[]{}, 3, 2, -1,
                new int[]{1000, 999, 998, 1000},
                new String[]{"active", "active", "active", "active"},
                new int[]{0, 1, 2, 0})));

        // Step 2: Your hole cards dealt
        steps.add(new TutorialStep("practice", "practice", "Your cards are dealt",
            "You've been dealt Ace-King of Spades — this is a very strong starting hand! " +
            "In this situation, the usual options would be to fold, call 2, or raise. " +
            "In this example, we will raise to show an aggressive play with a strong starting hand." ,
            buildState("your_turn", "PreFlop", new String[]{}, 3, 2, 0,
                new int[]{1000, 999, 998, 1000},
                new String[]{"active", "active", "active", "active"},
                new int[]{0, 1, 2, 0})));

        // Step 3: You raised
        steps.add(new TutorialStep("practice", "practice", "You raised to 6!",
            "In this example, you raise to 6 to show strength before the flop. " +
            "The other players respond by calling, so the hand continues to the flop.",
            buildState("phase_change", "PreFlop", new String[]{}, 24, 6, -1,
                new int[]{994, 993, 992, 994},
                new String[]{"active", "active", "active", "active"},
                new int[]{6, 6, 6, 6})));

        // Step 4: Flop dealt
        steps.add(new TutorialStep("practice", "practice", "The flop!",
            "Three community cards are revealed: 10 of Spades, Jack of Hearts, 3 of Diamonds. " +
            "With your Ace-King, you have a straight draw — if a Queen comes, you'll have " +
            "10-J-Q-K-A, which is an Ace-high straight! That's a very strong hand.",
            buildState("phase_change", "Flop",
                new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds"},
                24, 0, -1,
                new int[]{994, 993, 992, 994},
                new String[]{"active", "active", "active", "active"},
                new int[]{0, 0, 0, 0})));

        // Step 5: Your turn on flop
        steps.add(new TutorialStep("practice", "practice", "Your turn on the flop",
            "It's your turn. Since no one has bet yet, the standard options here are to check or bet. " +
            "In this walkthrough, you bet to apply pressure and start building the pot with a strong draw.",
            buildState("your_turn", "Flop",
                new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds"},
                24, 0, 0,
                new int[]{994, 993, 992, 994},
                new String[]{"active", "active", "active", "active"},
                new int[]{0, 0, 0, 0})));

        // Step 6: Turn dealt - you hit the straight!
        steps.add(new TutorialStep("practice", "practice", "The turn — you hit your straight!",
            "You bet 10, Alice and Bob called, Charlie folded. The turn card is Queen of Clubs! " +
            "You now have a straight: 10-J-Q-K-A. This is the best possible straight (called the 'nut straight'). " +
            "You're in a great position!",
            buildState("phase_change", "Turn",
                new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds", "Queen of Clubs"},
                54, 0, -1,
                new int[]{984, 983, 992, 984},
                new String[]{"active", "active", "folded", "active"},
                new int[]{0, 0, 0, 0})));

        // Step 7: Your turn on turn
        steps.add(new TutorialStep("practice", "practice", "Bet big with a strong hand",
            "It's your turn again, and you have the nut straight — the best possible hand right now. " +
            "In this example, you bet big to build the pot and get maximum value from your strong hand.",
            buildState("your_turn", "Turn",
                new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds", "Queen of Clubs"},
                54, 0, 0,
                new int[]{984, 983, 992, 984},
                new String[]{"active", "active", "folded", "active"},
                new int[]{0, 0, 0, 0})));

        // Step 8: River dealt
        steps.add(new TutorialStep("practice", "practice", "The river — final card!",
            "You bet 20, both opponents called. The river is 5 of Hearts — it doesn't change anything. " +
            "Your straight is still the best possible hand! One more round of betting before showdown.",
            buildState("phase_change", "River",
                new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds", "Queen of Clubs", "Five of Hearts"},
                114, 0, -1,
                new int[]{964, 963, 992, 964},
                new String[]{"active", "active", "folded", "active"},
                new int[]{0, 0, 0, 0})));

        // Step 9: Final bet
        steps.add(new TutorialStep("practice", "practice", "Last chance to bet!",
            "It's the final betting round. Your straight is still very strong on this board. " +
            "In this walkthrough, you make one more strong bet to get maximum value before showdown.",
            buildState("your_turn", "River",
                new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds", "Queen of Clubs", "Five of Hearts"},
                114, 0, 0,
                new int[]{964, 963, 992, 964},
                new String[]{"active", "active", "folded", "active"},
                new int[]{0, 0, 0, 0})));

        // Step 10: Showdown
        JSONObject showdown = buildState("showdown_result", "Showdown",
            new String[]{"Ten of Spades", "Jack of Hearts", "Three of Diamonds", "Queen of Clubs", "Five of Hearts"},
            0, 0, -1,
            new int[]{1138, 933, 992, 934},
            new String[]{"active", "active", "folded", "active"},
            new int[]{0, 0, 0, 0});

        JSONArray winners = new JSONArray();
        JSONObject winner = new JSONObject();
        winner.put("id", 0); winner.put("username", "You");
        winner.put("chips_won", 174); winner.put("chips", 1138);
        winners.put(winner);
        showdown.put("winners", winners);

        JSONObject holeCards = new JSONObject();
        holeCards.put("0", new JSONArray(new String[]{"Ace of Spades", "King of Spades"}));
        holeCards.put("1", new JSONArray(new String[]{"Nine of Hearts", "Eight of Hearts"}));
        holeCards.put("3", new JSONArray(new String[]{"King of Diamonds", "Queen of Hearts"}));
        showdown.put("hole_cards", holeCards);

        steps.add(new TutorialStep("practice", "practice", "Showdown — you win!",
            "All players reveal their cards. Alice had 9-8 of Hearts (a pair of nothing). " +
            "Bob had K-Q (a pair of Queens). But your Ace-high straight beats everything! " +
            "You won 174 chips! Congratulations — you've completed the tutorial!",
            showdown));
    }

    // ================================
    // Helpers
    // ================================

    public String[] getHoleCards() {
        return new String[]{"Ace of Spades", "King of Spades"};
    }

    private JSONObject buildState(String type, String phase, String[] communityCards,
                                   int potAmount, int currentBet, int currentTurn,
                                   int[] chips, String[] statuses, int[] bets) {
        JSONObject state = new JSONObject();
        state.put("type", type);
        state.put("phase", phase);
        state.put("current_bet", currentBet);
        state.put("current_turn", currentTurn);
        state.put("hand_in_progress", true);
        state.put("game_over", false);

        JSONArray cc = new JSONArray();
        for (String c : communityCards) cc.put(c);
        state.put("community_cards", cc);

        JSONArray potsArr = new JSONArray();
        JSONObject pot = new JSONObject();
        pot.put("amount", potAmount);
        pot.put("eligible_players", new JSONArray(new int[]{0, 1, 2, 3}));
        potsArr.put(pot);
        state.put("pots", potsArr);

        String[] names = {"You", "Alice", "Bob", "Charlie"};
        JSONArray players = new JSONArray();
        for (int i = 0; i < 4; i++) {
            JSONObject p = new JSONObject();
            p.put("id", i);
            p.put("username", names[i]);
            p.put("chips", chips[i]);
            p.put("status", statuses[i]);
            p.put("current_bet", bets[i]);
            players.put(p);
        }
        state.put("players", players);
        return state;
    }

    // ================================
    // Step data class
    // ================================

    public static class TutorialStep {
        private final String section;
        private final String contentType;
        private final String title;
        private final String prompt;
        private final JSONObject gameState;

        public TutorialStep(String section, String contentType, String title, String prompt, JSONObject gameState) {
            this.section = section;
            this.contentType = contentType;
            this.title = title;
            this.prompt = prompt;
            this.gameState = gameState;
        }

        public String getSection() { return section; }
        public String getContentType() { return contentType; }
        public String getTitle() { return title; }
        public String getPrompt() { return prompt; }
        public JSONObject getGameState() { return gameState; }
    }
}