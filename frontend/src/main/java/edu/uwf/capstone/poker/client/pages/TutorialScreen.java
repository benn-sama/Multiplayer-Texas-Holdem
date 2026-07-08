package edu.uwf.capstone.poker.client.pages;

import org.json.JSONArray;
import org.json.JSONObject;

import edu.uwf.capstone.poker.client.utils.Styles;
import edu.uwf.capstone.poker.client.utils.TutorialManager;
import edu.uwf.capstone.poker.client.utils.TutorialManager.TutorialStep;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Cursor;
import javafx.scene.Node;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.ScrollPane;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Stage;

public class TutorialScreen {

    private static TutorialManager tutorial;
    private static VBox contentArea;
    private static Label stepLabel;
    private static Label sectionLabel;
    private static Button backBtn;
    private static Button nextBtn;
    private static Label promptBar;

    public static Scene createScene(Stage stage) {
        tutorial = new TutorialManager();

        stepLabel = new Label("Step 1 of " + tutorial.getTotalSteps());
        stepLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
        stepLabel.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));

        sectionLabel = new Label("Learn the basics");
        sectionLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        sectionLabel.setTextFill(Color.web(Styles.COLOR_GOLD));
        sectionLabel.setStyle("-fx-background-color: rgba(255,215,0,0.2); -fx-padding: 4 12; -fx-background-radius: 6;");

        Button exitBtn = new Button("EXIT TUTORIAL");
        exitBtn.setStyle(Styles.BUTTON_PRIMARY);
        exitBtn.setCursor(Cursor.HAND);
        exitBtn.setOnAction(e -> stage.setScene(HomeScreen.createScene(stage)));

        HBox header = new HBox(20, stepLabel, sectionLabel, exitBtn);
        header.setAlignment(Pos.CENTER);
        header.setPadding(new Insets(12, 20, 8, 20));

        contentArea = new VBox(15);
        contentArea.setAlignment(Pos.CENTER);
        contentArea.setPadding(new Insets(10, 30, 10, 30));

        ScrollPane scrollPane = new ScrollPane(contentArea);
        scrollPane.setFitToWidth(true);
        scrollPane.setStyle("-fx-background: transparent; -fx-background-color: transparent;");

        promptBar = new Label("");
        promptBar.setWrapText(true);
        promptBar.setMaxWidth(700);
        promptBar.setFont(Font.font("Georgia", FontWeight.NORMAL, 14));
        promptBar.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        promptBar.setStyle("-fx-background-color: rgba(0,0,0,0.4); -fx-padding: 12; -fx-background-radius: 8;");

        backBtn = new Button("BACK");
        backBtn.setStyle(Styles.BUTTON_PRIMARY);
        backBtn.setCursor(Cursor.HAND);

        nextBtn = new Button("NEXT");
        nextBtn.setStyle(Styles.BUTTON_PRIMARY);
        nextBtn.setCursor(Cursor.HAND);

        backBtn.setOnAction(e -> {
            tutorial.prevStep();
            loadStep();
        });

        nextBtn.setOnAction(e -> {
            if (tutorial.isComplete()) {
                stage.setScene(HomeScreen.createScene(stage));
                return;
            }
            tutorial.nextStep();
            loadStep();
        });

        HBox nav = new HBox(10, backBtn, nextBtn);
        nav.setAlignment(Pos.CENTER);

        VBox bottomBox = new VBox(10, promptBar, nav);
        bottomBox.setAlignment(Pos.CENTER);
        bottomBox.setPadding(new Insets(10, 20, 15, 20));

        BorderPane root = new BorderPane();
        root.setTop(header);
        root.setCenter(scrollPane);
        root.setBottom(bottomBox);
        root.setStyle(Styles.ROOT_BACKGROUND);

        root.widthProperty().addListener((obs, o, n) -> updateResponsive(root));
        root.heightProperty().addListener((obs, o, n) -> updateResponsive(root));

        loadStep();

        return new Scene(root, 900, 650);
    }

    private static double clamp(double value, double min, double max) {
        return Math.max(min, Math.min(max, value));
    }

    private static void updateResponsive(BorderPane root) {
        double w = root.getWidth();
        double h = root.getHeight();
        if (w == 0 || h == 0) return;

            double ref = Math.min(w, h);

        // Header
        stepLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, clamp(ref * 0.025, 8, 14)));
        sectionLabel.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.02, 7, 12)));

        // Prompt bar
        promptBar.setFont(Font.font("Georgia", FontWeight.NORMAL, clamp(ref * 0.028, 9, 16)));
        promptBar.setMaxWidth(w * 0.85);

        // Navigation buttons
        double btnFont = clamp(ref * 0.024, 8, 14);
        double btnW = clamp(w * 0.1, 60, 140);
        double btnH = clamp(h * 0.05, 28, 42);
        backBtn.setFont(Font.font("Georgia", FontWeight.BOLD, btnFont));
        nextBtn.setFont(Font.font("Georgia", FontWeight.BOLD, btnFont));
        backBtn.setPrefWidth(btnW);
        backBtn.setPrefHeight(btnH);
        nextBtn.setPrefWidth(btnW);
        nextBtn.setPrefHeight(btnH);

        // Content area padding
        contentArea.setPadding(new Insets(
            clamp(ref * 0.01, 3, 10),
            clamp(ref * 0.03, 8, 30),
            clamp(ref * 0.01, 3, 10),
            clamp(ref * 0.03, 8, 30)
        ));
        contentArea.setSpacing(clamp(ref * 0.015, 4, 15));
    }

    private static void buildCardsStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());

        HBox suits = new HBox(10);
        suits.setAlignment(Pos.CENTER);
        suits.getChildren().addAll(
            miniCard("A", "\u2665", true),
            miniCard("A", "\u2666", true),
            miniCard("A", "\u2663", false),
            miniCard("A", "\u2660", false)
        );
        Label suitNames = subtextLabel("Hearts    Diamonds    Clubs    Spades");

        HBox ranks = new HBox(5);
        ranks.setAlignment(Pos.CENTER);
        String[] rankNames = {"2","3","4","5","6","7","8","9","10","J","Q","K","A"};
        for (String r : rankNames) {
            ranks.getChildren().add(miniCard(r, "\u2660", false));
        }
        Label rankDesc = subtextLabel("2 (lowest) through Ace (highest)");

        contentArea.getChildren().addAll(title, suits, suitNames, ranks, rankDesc);
    }

    private static void buildRankingsStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());
        contentArea.getChildren().add(title);

        String[][] rankings = {
            {"1", "Royal flush", "A\u2665", "K\u2665", "Q\u2665", "J\u2665", "10\u2665"},
            {"2", "Straight flush", "9\u2663", "8\u2663", "7\u2663", "6\u2663", "5\u2663"},
            {"3", "Four of a kind", "K\u2660", "K\u2665", "K\u2666", "K\u2663", "2\u2665"},
            {"4", "Full house", "J\u2660", "J\u2665", "J\u2666", "8\u2663", "8\u2660"},
            {"5", "Flush", "A\u2666", "10\u2666", "7\u2666", "4\u2666", "2\u2666"},
            {"6", "Straight", "10\u2660", "9\u2665", "8\u2663", "7\u2666", "6\u2660"},
            {"7", "Three of a kind", "Q\u2660", "Q\u2665", "Q\u2663", "9\u2666", "4\u2660"},
            {"8", "Two pair", "A\u2660", "A\u2665", "5\u2663", "5\u2666", "K\u2660"},
            {"9", "One pair", "10\u2665", "10\u2660", "8\u2663", "6\u2666", "3\u2660"},
            {"10", "High card", "A\u2660", "J\u2665", "8\u2666", "5\u2663", "2\u2660"},
        };

        for (String[] row : rankings) {
            HBox rankRow = new HBox(10);
            rankRow.setAlignment(Pos.CENTER_LEFT);
            rankRow.setPadding(new Insets(2, 0, 2, 80));

            Label num = new Label(row[0] + ".");
            num.setFont(Font.font("Georgia", FontWeight.BOLD, 13));
            num.setTextFill(Color.web(Styles.COLOR_GOLD));
            num.setMinWidth(28);

            Label name = new Label(row[1]);
            name.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
            name.setTextFill(Color.WHITE);
            name.setMinWidth(110);

            HBox cards = new HBox(3);
            cards.setAlignment(Pos.CENTER);
            for (int i = 2; i < row.length; i++) {
                String card = row[i];
                String rank = card.substring(0, card.length() - 1);
                String suit = card.substring(card.length() - 1);
                boolean red = suit.equals("\u2665") || suit.equals("\u2666");
                cards.getChildren().add(miniCard(rank, suit, red));
            }

            rankRow.getChildren().addAll(num, name, cards);
            contentArea.getChildren().add(rankRow);
        }
    }

    private static void buildTableLayoutStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());

        HBox opponents = new HBox(30);
        opponents.setAlignment(Pos.CENTER);
        opponents.getChildren().addAll(
            labeledSection("Opponent 1", cardBackPair()),
            labeledSection("Opponent 2", cardBackPair()),
            labeledSection("Opponent 3", cardBackPair())
        );
        Label oppLabel = arrowLabel("↑ Opponents (cards face-down, you can't see these)");

        Label pot = new Label("Pot: 0");
        pot.setFont(Font.font("Georgia", FontWeight.BOLD, 18));
        pot.setTextFill(Color.web(Styles.COLOR_GOLD));
        Label potDesc = arrowLabel("↑ The pot (total chips bet this hand)");

        HBox comm = new HBox(6);
        comm.setAlignment(Pos.CENTER);
        for (int i = 0; i < 5; i++) {
            comm.getChildren().add(createCardBack());
        }
        Label commLabel = arrowLabel("↑ Community cards (shared by all players)");

        HBox yourHand = new HBox(8);
        yourHand.setAlignment(Pos.CENTER);
        yourHand.getChildren().addAll(
            cardFace("A", "♠", false, true),
            cardFace("K", "♠", false, true)
        );
        Label yourLabel = arrowLabel("↑ Your hand (only you can see these)");

        HBox actions = new HBox(8);
        actions.setAlignment(Pos.CENTER);
        actions.getChildren().addAll(
            dimButton("FOLD"),
            dimButton("CALL"),
            dimButton("RAISE")
        );
        Label actLabel = arrowLabel("↑ Action buttons (active on your turn)");

        contentArea.getChildren().addAll(
            title, opponents, oppLabel, pot, potDesc, comm, commLabel, yourHand, yourLabel, actions, actLabel
        );
    }

    private static void buildBlindsStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());

        HBox roles = new HBox(40);
        roles.setAlignment(Pos.CENTER);
        roles.getChildren().addAll(
            roleBox("Dealer [D]", "Deals the cards"),
            roleBox("Small Blind [SB]", "Posts 1 chip"),
            roleBox("Big Blind [BB]", "Posts 2 chips")
        );

        Label potStart = new Label("Pot starts at: 3 chips");
        potStart.setFont(Font.font("Georgia", FontWeight.BOLD, 16));
        potStart.setTextFill(Color.web(Styles.COLOR_GOLD));

        contentArea.getChildren().addAll(title, roles, potStart);
    }

    private static void buildActionsStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());
        contentArea.getChildren().add(title);

        String[][] acts = {
            {"FOLD", "Give up. You lose chips already bet but risk nothing more."},
            {"CHECK", "Pass without betting. Only if no one bet before you."},
            {"CALL", "Match the current bet to stay in the hand."},
            {"RAISE", "Increase the bet. Others must match or fold."},
            {"ALL IN", "Bet everything. Use when confident or short-stacked."},
        };

        for (String[] act : acts) {
            HBox row = new HBox(12);
            row.setAlignment(Pos.CENTER_LEFT);
            row.setPadding(new Insets(4, 60, 4, 60));

            Label btn = new Label(act[0]);
            btn.setFont(Font.font("Georgia", FontWeight.BOLD, 13));
            btn.setTextFill(Color.WHITE);
            btn.setMinWidth(80);
            btn.setStyle(
                "-fx-background-color: #2d8a4e; " +
                "-fx-padding: 6 14; " +
                "-fx-background-radius: 6; " +
                "-fx-border-color: #FFD700; " +
                "-fx-border-radius: 6; " +
                "-fx-border-width: 1.5;"
            );

            Label desc = new Label(act[1]);
            desc.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
            desc.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
            desc.setWrapText(true);

            row.getChildren().addAll(btn, desc);
            contentArea.getChildren().add(row);
        }
    }

    private static void buildRoundsStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());
        contentArea.getChildren().add(title);

        addRoundRow("PreFlop", "Only your 2 hole cards. First bet.", cardBackPair());

        HBox flopCards = new HBox(3);
        flopCards.setAlignment(Pos.CENTER);
        flopCards.getChildren().addAll(
            miniCard("10", "♠", false),
            miniCard("J", "♥", true),
            miniCard("3", "♦", true)
        );
        addRoundRow("Flop", "3 community cards revealed.", flopCards);

        HBox turnCards = new HBox(3);
        turnCards.setAlignment(Pos.CENTER);
        turnCards.getChildren().addAll(
            miniCard("10", "♠", false),
            miniCard("J", "♥", true),
            miniCard("3", "♦", true),
            miniCard("Q", "♣", false)
        );
        addRoundRow("Turn", "4th community card.", turnCards);

        HBox riverCards = new HBox(3);
        riverCards.setAlignment(Pos.CENTER);
        riverCards.getChildren().addAll(
            miniCard("10", "♠", false),
            miniCard("J", "♥", true),
            miniCard("3", "♦", true),
            miniCard("Q", "♣", false),
            miniCard("5", "♥", true)
        );
        addRoundRow("River", "Final card. Last bet.", riverCards);
    }

    private static void addRoundRow(String name, String desc, Node cards) {
        HBox row = new HBox(14);
        row.setAlignment(Pos.CENTER_LEFT);
        row.setPadding(new Insets(6, 60, 6, 60));

        Label nameLabel = new Label(name);
        nameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        nameLabel.setTextFill(Color.web(Styles.COLOR_GOLD));
        nameLabel.setMinWidth(70);

        Label descLabel = new Label(desc);
        descLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
        descLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        descLabel.setMinWidth(180);

        row.getChildren().addAll(nameLabel, cards, descLabel);
        contentArea.getChildren().add(row);
    }

    private static void loadStep() {
        TutorialStep step = tutorial.getCurrentStep();
        if (step == null) return;

        stepLabel.setText("Step " + tutorial.getStepNumber() + " of " + tutorial.getTotalSteps());
        sectionLabel.setText(step.getSection().equals("basics") ? "Learn the basics" : "Practice hand");
        promptBar.setText(step.getPrompt());
        backBtn.setDisable(!tutorial.hasPrev());
        backBtn.setOpacity(tutorial.hasPrev() ? 1.0 : 0.4);
        nextBtn.setText(tutorial.isComplete() ? "FINISH" : "NEXT");

        contentArea.getChildren().clear();

        switch (step.getContentType()) {
            case "what_is_poker":
            case "showdown_explain":
                buildTextStep(step);
                break;
            case "cards":
                buildCardsStep(step);
                break;
            case "rankings":
                buildRankingsStep(step);
                break;
            case "table_layout":
                buildTableLayoutStep(step);
                break;
            case "blinds":
                buildBlindsStep(step);
                break;
            case "actions":
                buildActionsStep(step);
                break;
            case "rounds":
                buildRoundsStep(step);
                break;
            case "practice":
                buildPracticeStep(step);
                break;
            default:
                buildTextStep(step);
                break;
        }
    }

    private static void buildTextStep(TutorialStep step) {
        Label title = titleLabel(step.getTitle());

        Label body = new Label(step.getPrompt());
        body.setWrapText(true);
        body.setMaxWidth(700);
        body.setFont(Font.font("Georgia", FontWeight.NORMAL, 15));
        body.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        body.setStyle("-fx-background-color: rgba(0,0,0,0.25); -fx-padding: 18; -fx-background-radius: 8;");

        contentArea.getChildren().addAll(title, body);
    }

    private static Label titleLabel(String text) {
        Label label = new Label(text);
        label.setFont(Font.font("Georgia", FontWeight.BOLD, 22));
        label.setTextFill(Color.web(Styles.COLOR_GOLD));
        return label;
    }

    //Helper methods:
    private static Label subtextLabel(String text) {
        Label label = new Label(text);
        label.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
        label.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
        return label;
    }

    private static Label arrowLabel(String text) {
        Label label = new Label(text);
        label.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        label.setTextFill(Color.web(Styles.COLOR_GOLD));
        return label;
    }

    private static VBox labeledSection(String name, Node content) {
        Label label = new Label(name);
        label.setFont(Font.font("Georgia", FontWeight.BOLD, 13));
        label.setTextFill(Color.WHITE);
        VBox box = new VBox(4, label, content);
        box.setAlignment(Pos.CENTER);
        return box;
    }

    private static VBox roleBox(String role, String desc) {
        Label roleLabel = new Label(role);
        roleLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        roleLabel.setTextFill(Color.WHITE);

        Label descLabel = new Label(desc);
        descLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, 12));
        descLabel.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));

        VBox box = new VBox(4, roleLabel, descLabel);
        box.setAlignment(Pos.CENTER);
        return box;
    }

    private static Label dimButton(String text) {
        Label btn = new Label(text);
        btn.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        btn.setTextFill(Color.WHITE);
        btn.setOpacity(0.4);
        btn.setStyle("-fx-background-color: #1a5c2a; -fx-padding: 6 16; -fx-background-radius: 6; " +
            "-fx-border-color: #FFD700; -fx-border-radius: 6; -fx-border-width: 1.5;");
        return btn;
    }

    private static VBox miniCard(String rank, String suit, boolean red) {
        Label r = new Label(rank);
        r.setFont(Font.font("Georgia", FontWeight.BOLD, 11));
        r.setTextFill(red ? Color.web("#c0392b") : Color.web("#222"));
        Label s = new Label(suit);
        s.setFont(Font.font(12));
        s.setTextFill(red ? Color.web("#c0392b") : Color.web("#222"));
        VBox card = new VBox(r, s);
        card.setAlignment(Pos.CENTER);
        card.setPrefSize(34, 48);
        card.setMaxSize(34, 48);
        card.setStyle("-fx-background-color: white; -fx-background-radius: 4; -fx-border-color: #ddd; -fx-border-radius: 4;");
        return card;
    }

    private static VBox cardFace(String rank, String suit, boolean red, boolean gold) {
        Label r = new Label(rank);
        r.setFont(Font.font("Georgia", FontWeight.BOLD, 15));
        r.setTextFill(red ? Color.web("#c0392b") : Color.web("#222"));
        Label s = new Label(suit);
        s.setFont(Font.font(17));
        s.setTextFill(red ? Color.web("#c0392b") : Color.web("#222"));
        VBox card = new VBox(r, s);
        card.setAlignment(Pos.CENTER);
        card.setPrefSize(60, 85);
        card.setMaxSize(60, 85);
        String border = gold ? "#FFD700" : "#ddd";
        card.setStyle("-fx-background-color: white; -fx-background-radius: 6; -fx-border-color: " + border +
            "; -fx-border-radius: 6; -fx-border-width: " + (gold ? "2" : "1") + ";");
        return card;
    }

    private static HBox cardBackPair() {
        HBox pair = new HBox(3);
        pair.setAlignment(Pos.CENTER);
        pair.getChildren().addAll(createSmallCardBack(), createSmallCardBack());
        return pair;
    }

    private static VBox createSmallCardBack() {
        VBox card = new VBox();
        card.setPrefSize(42, 62);
        card.setMaxSize(42, 62);
        card.setStyle("-fx-background-color: linear-gradient(to bottom right, #c0392b, #8e2420); " +
            "-fx-background-radius: 5; -fx-border-color: white; -fx-border-radius: 5; -fx-border-width: 1.5;");
        return card;
    }

    private static javafx.scene.image.ImageView createCardBack() {
        String path = "/images/Cards/Card_Back.png";
        java.net.URL url = TutorialScreen.class.getResource(path);
        if (url == null) return new javafx.scene.image.ImageView();
        javafx.scene.image.ImageView iv = new javafx.scene.image.ImageView(new javafx.scene.image.Image(url.toExternalForm()));
        iv.setFitWidth(60);
        iv.setFitHeight(90);
        iv.setPreserveRatio(true);
        return iv;
    }

    private static javafx.scene.image.ImageView createCardFromString(String cardStr) {
        try {
            String[] parts = cardStr.split(" of ");
            if (parts.length != 2) return createCardBack();

            String rankName = parts[0].trim();
            String suit = parts[1].trim();

            int rank = rankNameToNumber(rankName);
            if (rank == -1) return createCardBack();

            String path = "/images/Cards/" + suit + "/" + rank + ".png";
            java.net.URL url = TutorialScreen.class.getResource(path);
            if (url == null) return createCardBack();

            javafx.scene.image.ImageView iv =
                new javafx.scene.image.ImageView(new javafx.scene.image.Image(url.toExternalForm()));
            iv.setFitWidth(60);
            iv.setFitHeight(90);
            iv.setPreserveRatio(true);
            return iv;
        } catch (Exception e) {
            return createCardBack();
        }
    }

    private static int rankNameToNumber(String name) {
        switch (name.toLowerCase()) {
            case "two": return 2;
            case "three": return 3;
            case "four": return 4;
            case "five": return 5;
            case "six": return 6;
            case "seven": return 7;
            case "eight": return 8;
            case "nine": return 9;
            case "ten": return 10;
            case "jack": return 11;
            case "queen": return 12;
            case "king": return 13;
            case "ace": return 14;
            default: return -1;
        }
    }

    private static void buildPracticeStep(TutorialStep step) {
        JSONObject state = step.getGameState();
        if (state == null) return;

        // Opponents
        JSONArray players = state.optJSONArray("players");
        HBox opponents = new HBox(30);
        opponents.setAlignment(Pos.CENTER);

        int currentTurn = state.optInt("current_turn", -1);

        if (players != null) {
            for (int i = 1; i < players.length(); i++) {
                JSONObject p = players.getJSONObject(i);

                String name = p.optString("username", "Player");
                int chips = p.optInt("chips", 0);
                String status = p.optString("status", "active");
                boolean active = p.getInt("id") == currentTurn;

                VBox opp = new VBox(4);
                opp.setAlignment(Pos.CENTER);

                if (active) {
                    opp.setStyle("-fx-border-color: #FFD700; -fx-border-width: 2; -fx-border-radius: 8; -fx-padding: 6;");
                } else {
                    opp.setStyle("-fx-padding: 8;");
                }

                Label nameLabel = new Label(name + " - " + chips);
                nameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
                nameLabel.setTextFill(Color.WHITE);

                if (status.equals("folded")) {
                    Label foldLabel = new Label("FOLDED");
                    foldLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
                    foldLabel.setTextFill(Color.web(Styles.COLOR_ERROR));
                    opp.getChildren().addAll(nameLabel, foldLabel);
                } else {
                    String type = state.optString("type", "");
                    JSONObject holeCards = state.optJSONObject("hole_cards");
                    String pid = String.valueOf(p.getInt("id"));

                    if (type.equals("showdown_result") && holeCards != null && holeCards.has(pid)) {
                        JSONArray cards = holeCards.getJSONArray(pid);

                        HBox revealed = new HBox(4);
                        revealed.setAlignment(Pos.CENTER);

                        revealed.getChildren().addAll(
                            createCardFromString(cards.getString(0)),
                            createCardFromString(cards.getString(1))
                        );

                        opp.getChildren().addAll(nameLabel, revealed);
                    } else {
                        opp.getChildren().addAll(nameLabel, cardBackPair());
                    }
                }

                opponents.getChildren().add(opp);
            }
        }

        // Pot
        JSONArray pots = state.optJSONArray("pots");
        int totalPot = 0;

        if (pots != null) {
            for (int i = 0; i < pots.length(); i++) {
                totalPot += pots.getJSONObject(i).optInt("amount", 0);
            }
        }

        Label pot = new Label("Pot: " + totalPot);
        pot.setFont(Font.font("Georgia", FontWeight.BOLD, 20));
        pot.setTextFill(Color.web(Styles.COLOR_GOLD));

        // Community cards
        JSONArray commCards = state.optJSONArray("community_cards");
        HBox comm = new HBox(8);
        comm.setAlignment(Pos.CENTER);

        int dealt = commCards != null ? commCards.length() : 0;

        for (int i = 0; i < dealt; i++) {
            comm.getChildren().add(createCardFromString(commCards.getString(i)));
        }

        for (int i = dealt; i < 5; i++) {
            comm.getChildren().add(createCardBack());
        }

        // Phase
        Label phase = new Label("Phase: " + state.optString("phase", ""));
        phase.setFont(Font.font("Georgia", FontWeight.BOLD, 13));
        phase.setTextFill(Color.web(Styles.COLOR_GOLD));

        // Your hand
        Label yourLabel = new Label("Your hand");
        yourLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 15));
        yourLabel.setTextFill(Color.web(Styles.COLOR_GOLD));

        HBox yourHand = new HBox(8);
        yourHand.setAlignment(Pos.CENTER);

        if (tutorial.getStepNumber() > 9) {
            String[] hole = tutorial.getHoleCards();
            yourHand.getChildren().addAll(
                createCardFromString(hole[0]),
                createCardFromString(hole[1])
            );
        } else {
            yourHand.getChildren().addAll(createCardBack(), createCardBack());
        }

        // Chips
        int myChips = 1000;
        if (players != null && players.length() > 0) {
            myChips = players.getJSONObject(0).optInt("chips", 1000);
        }

        Label chips = new Label("Chips: " + myChips);
        chips.setFont(Font.font("Georgia", FontWeight.NORMAL, 12));
        chips.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));

        // Winner
        String type = state.optString("type", "");
        if (type.equals("showdown_result")) {
            JSONArray winners = state.optJSONArray("winners");
            if (winners != null && winners.length() > 0) {
                JSONObject w = winners.getJSONObject(0);

                Label winLabel = new Label("You won " + w.optInt("chips_won", 0) + " chips!");
                winLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 18));
                winLabel.setTextFill(Color.web(Styles.COLOR_GOLD));

                contentArea.getChildren().add(winLabel);
            }
        }

        contentArea.getChildren().addAll(opponents, pot, comm, phase, yourLabel, yourHand, chips);
    }

}