package edu.uwf.capstone.poker.client.pages;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.json.JSONArray;
import org.json.JSONObject;

import edu.uwf.capstone.poker.client.utils.SocketService;
import edu.uwf.capstone.poker.client.utils.Styles;
import javafx.animation.KeyFrame;
import javafx.animation.Timeline;
import javafx.application.Platform;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Cursor;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.TextField;
import javafx.scene.image.Image;
import javafx.scene.image.ImageView;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.Priority;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Stage;
import javafx.util.Duration;


public class PokerTableScreen {

    private static int currentBet = 0;
    private static boolean isMyTurn = false;
    private static int myChipCount = 1000;
    private static Timeline turnCountdown;
    private static int secondsLeft = 0;

    private static javafx.scene.control.ScrollPane actionScrollPane;
    private static javafx.scene.control.ScrollPane chatScrollPane;

    // UI elements that need updating
    private static Label potLabel;
    private static HBox communityCards;
    private static HBox yourCards;
    private static Label yourChips;
    private static Label yourHandLabel;
    private static Label turnIndicator;
    private static Button fold;
    private static Button call;
    private static Button raise;
    private static Button newHandButton;

    private static final Map<Integer, Label> opponentLabels = new HashMap<>();
    private static final Map<Integer, HBox> opponentCards = new HashMap<>();
    private static final Map<Integer, VBox> opponentBoxes = new HashMap<>();
    private static final String SEAT_ACTIVE =
        "-fx-border-color: #FFD700; -fx-border-width: 2; -fx-border-radius: 8; -fx-padding: 8;";
    private static final String SEAT_NORMAL =
        "-fx-border-color: transparent; -fx-border-width: 2; -fx-border-radius: 8; -fx-padding: 8;";

    private static List<VBox> opponentSeats = new ArrayList<>();

    private static HBox topRow;
    private static VBox leftSide;
    private static VBox rightSide;
    private static VBox actionLogBox;
    private static VBox sidebar;       // For future use (e.g. player list, chat)
    private static HBox middleRow;
    private static VBox tableArea;
    private static BorderPane rootPane;
    private static VBox chatBox;

    private static double currentSmallCardW = 60;
    private static double currentSmallCardH = 90;
    private static double currentLargeCardW = 80;
    private static double currentLargeCardH = 110;

    private static int currentOpponentCount = 0;

    public static Scene createScene(Stage stage) {
        return createScene(stage, null);
    }

    public static Scene createScene(Stage stage, JSONObject initialGameState) {
        opponentLabels.clear();
        opponentCards.clear();
        opponentBoxes.clear();
        opponentSeats.clear();
        currentOpponentCount = 0;

        SocketService ss = SocketService.getInstance();

        potLabel = new Label("Pot: 0");
        potLabel.setTextFill(Color.web(Styles.COLOR_GOLD));

        communityCards = new HBox(10);
        communityCards.setAlignment(Pos.CENTER);
        for (int i = 0; i < 5; i++) {
            communityCards.getChildren().add(createCardBack());
        }

        turnIndicator = new Label("");
        turnIndicator.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        VBox centerBox = new VBox(10, potLabel, communityCards, turnIndicator);
        centerBox.setAlignment(Pos.CENTER);

        topRow = new HBox();
        topRow.setAlignment(Pos.CENTER);
        topRow.setPadding(new Insets(10, 0, 0, 0));

        leftSide = new VBox();
        leftSide.setAlignment(Pos.CENTER);
        leftSide.setPadding(new Insets(0, 10, 0, 10));

        rightSide = new VBox();
        rightSide.setAlignment(Pos.CENTER);
        rightSide.setPadding(new Insets(0, 10, 0, 10));

        middleRow = new HBox(20, leftSide, centerBox, rightSide);
        middleRow.setAlignment(Pos.CENTER);
        HBox.setHgrow(centerBox, Priority.ALWAYS);

        tableArea = new VBox(10, topRow, middleRow);
        tableArea.setAlignment(Pos.CENTER);
        VBox.setVgrow(middleRow, Priority.ALWAYS);

        yourHandLabel = new Label("Your Hand");
        yourHandLabel.setTextFill(Color.web(Styles.COLOR_GOLD));

        yourCards = new HBox(10);
        yourCards.setAlignment(Pos.CENTER);
        yourCards.getChildren().addAll(createCardBack(), createCardBack());

        yourChips = new Label("Chips: 1000");
        yourChips.setStyle(Styles.LABEL_STATUS);

        fold  = new Button("FOLD");
        call  = new Button("CALL");
        raise = new Button("RAISE");

        fold.setStyle(Styles.BUTTON_PRIMARY);
        call.setStyle(Styles.BUTTON_PRIMARY);
        raise.setStyle(Styles.BUTTON_PRIMARY);

        fold.setCursor(Cursor.HAND);
        call.setCursor(Cursor.HAND);
        raise.setCursor(Cursor.HAND);

        setActionsEnabled(false);

        fold.setOnAction(e -> { 
            ss.sendFold(); 
            setActionsEnabled(false); 
        });

        call.setOnAction(e -> { 
            ss.sendCall(); 
            setActionsEnabled(false); 
        });

        raise.setOnAction(e -> {
            if (!isMyTurn) return;

            int minRaise = currentBet + 2;
            int maxRaise = myChipCount;

            if (minRaise > maxRaise) {
                turnIndicator.setText("Not enough chips to raise.");
                return;
            }

            Stage popup = new Stage();
            VBox box = new VBox(10);
            box.setAlignment(Pos.CENTER);
            box.setPadding(new Insets(15));

            Label instructionLabel = new Label("Enter raise amount:");
            Label rangeLabel = new Label("Minimum raise to: " + minRaise + "  Maximum raise to: " + maxRaise);

            TextField raiseInput = new TextField();
            raiseInput.setPromptText("Raise amount");
            raiseInput.setMaxWidth(180);

            Label errorLabel = new Label("");
            errorLabel.setTextFill(Color.web(Styles.COLOR_ERROR));

            Button confirm = new Button("CONFIRM");
            confirm.setOnAction(ev -> {
                try{ 
                    int raiseAmount = Integer.parseInt(raiseInput.getText().trim());

                    if (raiseAmount < minRaise || raiseAmount > maxRaise) {
                        errorLabel.setText("Amount must be between " + minRaise + " and " + maxRaise + ".");
                        return;
                    }

                    ss.sendRaise(raiseAmount);
                    setActionsEnabled(false);
                    popup.close();

                } catch (NumberFormatException ex) {
                    errorLabel.setText("Please enter a valid number.");
                }
            });

            box.getChildren().addAll(instructionLabel, rangeLabel, raiseInput, errorLabel, confirm);
            popup.setScene(new Scene(box, 300, 200));
            popup.show();
        });

        Button leaveButton = new Button("LEAVE");
        leaveButton.setStyle(Styles.BUTTON_PRIMARY);
        leaveButton.setCursor(Cursor.HAND);
        leaveButton.setOnAction(e -> {
            ss.removeListener(listener);
            ss.disconnect();
            stage.setScene(HomeScreen.createScene(stage));
        });

        HBox actions = new HBox(10, fold, call, raise, leaveButton);
        actions.setAlignment(Pos.CENTER);

        VBox bottomBox = new VBox(10, yourHandLabel, yourCards, yourChips, actions);
        bottomBox.setAlignment(Pos.CENTER);
        bottomBox.setPadding(new Insets(15));

        ss.addListener(listener);

        if (initialGameState != null) {
            updateGameState(initialGameState);
        } else if (ss.getLatestGameState() != null) {
            updateGameState(ss.getLatestGameState());
        }

        if (ss.getLatestCard1() != null && ss.getLatestCard2() != null) {
            yourCards.getChildren().clear();
            yourCards.getChildren().addAll(
                createCardFromString(ss.getLatestCard1()),
                createCardFromString(ss.getLatestCard2())
            );
        }

        if (ss.getLatestTurnPlayerId() != null) {
            int turnPlayerId = ss.getLatestTurnPlayerId();
            int savedBet = ss.getLatestTurnCurrentBet() != null ? ss.getLatestTurnCurrentBet() : 0;
            int savedTimeout = ss.getLatestTurnTimeout() != null ? ss.getLatestTurnTimeout() : 20;

            if (turnPlayerId == ss.getUserId()) {
                PokerTableScreen.currentBet = savedBet;
                isMyTurn = true;
                setActionsEnabled(true);
                secondsLeft = savedTimeout;
                turnIndicator.setText("Your turn! (" + secondsLeft + "s)");
                turnIndicator.setTextFill(Color.web(Styles.COLOR_GOLD));
            } else {
                setActionsEnabled(false);
            }
        }

        // Sidebar with game feed and chat (chat is placeholder for now)
        Label feedTitle = new Label("GAME FEED");
        feedTitle.setTextFill(Color.web(Styles.COLOR_GOLD));
        feedTitle.setFont(Font.font("Georgia", FontWeight.BOLD, 18));

        actionLogBox = new VBox(8);
        actionLogBox.setPadding(new Insets(10));

        actionScrollPane = new javafx.scene.control.ScrollPane(actionLogBox);
        actionScrollPane.setFitToWidth(true);
        actionScrollPane.setPrefWidth(260);
        actionScrollPane.setPrefHeight(400);
        actionScrollPane.setStyle("-fx-background: transparent; -fx-background-color: transparent;");

        Label chatTitle = new Label("CHAT");
        chatTitle.setTextFill(Color.web(Styles.COLOR_GOLD));
        chatTitle.setFont(Font.font("Georgia", FontWeight.BOLD, 18));

        chatBox = new VBox(6);
        chatBox.setPadding(new Insets(8));

        chatScrollPane = new javafx.scene.control.ScrollPane(chatBox);
        chatScrollPane.setFitToWidth(true);
        chatScrollPane.setPrefHeight(180);
        chatScrollPane.setStyle("-fx-background: transparent; -fx-background-color: transparent;");

        TextField chatInput = new TextField();
        chatInput.setPromptText("Type message...");
        chatInput.setStyle(Styles.INPUT_FIELD);

        Button sendChatButton = new Button("SEND");
        sendChatButton.setStyle(Styles.BUTTON_PRIMARY);

        sendChatButton.setOnAction(e -> {
            String message = chatInput.getText().trim();
            if (message.isEmpty()) return;

            SocketService.getInstance().sendGameChatMessage(message);
            chatInput.clear();
        });

        HBox chatInputRow = new HBox(6, chatInput, sendChatButton);
        chatInputRow.setAlignment(Pos.CENTER);

        sidebar = new VBox(15, feedTitle, actionScrollPane, chatTitle, chatScrollPane, chatInputRow);
        sidebar.setPadding(new Insets(15));
        sidebar.setPrefWidth(280);
        sidebar.setStyle(
            "-fx-background-color: rgba(20,20,20,0.92);" +
            "-fx-border-color: #444;" +
            "-fx-border-width: 0 0 0 2;"
        );

        addActionMessage("Game feed ready.");
        addActionMessage("Actions will appear here.");

        rootPane = new BorderPane();
        rootPane.setCenter(tableArea);
        rootPane.setBottom(bottomBox);
        rootPane.setRight(sidebar);
        rootPane.setStyle(Styles.ROOT_BACKGROUND);

        Scene scene = new Scene(rootPane, 900, 650);
        rootPane.widthProperty().addListener((obs, o, n) -> updateResponsive(rootPane,
            potLabel, turnIndicator, yourHandLabel, yourChips,
            fold, call, raise, leaveButton, communityCards, yourCards));
        rootPane.heightProperty().addListener((obs, o, n) -> updateResponsive(rootPane,
            potLabel, turnIndicator, yourHandLabel, yourChips,
            fold, call, raise, leaveButton, communityCards, yourCards));

        return scene;
    }

    private static void rebuildOpponentLayout(int opponentCount) {
        opponentCount = Math.max(2, Math.min(opponentCount, 4));

        if (opponentCount == currentOpponentCount && opponentSeats.size() == opponentCount) {
            return;
        }

        opponentSeats.clear();
        for (int i = 0; i < opponentCount; i++) {
            opponentSeats.add(createOpponentBox("Waiting...", 0));
        }

        topRow.getChildren().clear();
        leftSide.getChildren().clear();
        rightSide.getChildren().clear();

        switch (opponentCount) {
            case 2:
                leftSide.getChildren().add(opponentSeats.get(0));
                rightSide.getChildren().add(opponentSeats.get(1));
                break;
            case 3:
                topRow.getChildren().add(opponentSeats.get(0));
                leftSide.getChildren().add(opponentSeats.get(1));
                rightSide.getChildren().add(opponentSeats.get(2));
                break;
            case 4:
                HBox topPair = new HBox(30, opponentSeats.get(0), opponentSeats.get(1));
                topPair.setAlignment(Pos.CENTER);
                topRow.getChildren().add(topPair);
                leftSide.getChildren().add(opponentSeats.get(2));
                rightSide.getChildren().add(opponentSeats.get(3));
                break;
        }

        currentOpponentCount = opponentCount;
    }

    private static void updateResponsive(BorderPane root,
            Label potLbl, Label turnLbl, Label handLbl, Label chipsLbl,
            Button foldBtn, Button callBtn, Button raiseBtn, Button leaveBtn,
            HBox commCards, HBox yrCards) {

        double w = root.getWidth();
        double h = root.getHeight();
        if (w == 0 || h == 0) return;

        double ref = Math.min(w, h);

        potLbl.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.04, 14, 24)));
        turnLbl.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.028, 10, 16)));
        handLbl.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.035, 13, 20)));
        chipsLbl.setFont(Font.font("Georgia", FontWeight.NORMAL, clamp(ref * 0.025, 10, 14)));

        double btnW = clamp(w * 0.12, 70, 160);
        double btnH = clamp(h * 0.055, 28, 44);
        double btnFont = clamp(ref * 0.024, 10, 16);
        for (Button btn : new Button[]{foldBtn, callBtn, raiseBtn, leaveBtn}) {
            btn.setPrefWidth(btnW);
            btn.setPrefHeight(btnH);
            btn.setFont(Font.font("Georgia", FontWeight.BOLD, btnFont));
        }

        double smallW = clamp(ref * 0.09, 35, 70);
        double smallH = smallW * 1.5;
        double largeW = clamp(ref * 0.12, 50, 95);
        double largeH = largeW * 1.375;

        currentSmallCardW = smallW;
        currentSmallCardH = smallH;
        currentLargeCardW = largeW;
        currentLargeCardH = largeH;

        for (var node : commCards.getChildren()) {
            if (node instanceof ImageView) {
                ImageView iv = (ImageView) node;
                iv.setFitWidth(largeW);
                iv.setFitHeight(largeH);
            }
        }

        for (var node : yrCards.getChildren()) {
            if (node instanceof ImageView) {
                ImageView iv = (ImageView) node;
                iv.setFitWidth(largeW);
                iv.setFitHeight(largeH);
            }
        }

        for (VBox seat : opponentSeats) {
            if (seat != null && seat.getChildren().size() > 1
                    && seat.getChildren().get(1) instanceof HBox) {
                HBox cardBox = (HBox) seat.getChildren().get(1);
                for (var child : cardBox.getChildren()) {
                    if (child instanceof ImageView) {
                        ImageView iv = (ImageView) child;
                        iv.setFitWidth(smallW);
                        iv.setFitHeight(smallH);
                    }
                }
            }

            if (seat != null && seat.getChildren().size() > 0
                    && seat.getChildren().get(0) instanceof Label) {
                Label lbl = (Label) seat.getChildren().get(0);
                lbl.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.028, 10, 18)));
            }

            if (seat != null && seat.getChildren().size() > 2
                    && seat.getChildren().get(2) instanceof Label) {
                Label actionLbl = (Label) seat.getChildren().get(2);
                actionLbl.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.022, 9, 14)));
            }
        }
    }

    private static double clamp(double value, double min, double max) {
        return Math.max(min, Math.min(max, value));
    }

    private static final SocketService.GameEventListener listener = new SocketService.GameEventListener() {

        @Override
        public void onGameStateUpdate(JSONObject state) {
            Platform.runLater(() -> updateGameState(state));
        }

        @Override
        public void onHoleCardsDealt(String card1, String card2) {
            System.out.println("HOLE CARDS RECEIVED: " + card1 + ", " + card2);
            Platform.runLater(() -> {
                yourCards.getChildren().clear();
                yourCards.getChildren().addAll(
                    createCardFromString(card1),
                    createCardFromString(card2)
                );
            });
        }

        @Override
        public void onYourTurn(int playerId, int currentBet, int timeout) {
            PokerTableScreen.currentBet = currentBet;
            isMyTurn = (playerId == SocketService.getInstance().getUserId());

            Platform.runLater(() -> {
                if (turnCountdown != null) turnCountdown.stop();

                int myId = SocketService.getInstance().getUserId();

                if (playerId == myId) {
                    setActionsEnabled(true);
                    secondsLeft = timeout;
                    turnIndicator.setText("Your turn! (" + secondsLeft + "s)");
                    turnIndicator.setTextFill(Color.web(Styles.COLOR_GOLD));

                    turnCountdown = new Timeline(
                        new KeyFrame(Duration.seconds(1), ev -> {
                            secondsLeft--;
                            if (secondsLeft >= 0) {
                                turnIndicator.setText("Your turn! (" + secondsLeft + "s)");
                            }
                            if (secondsLeft <= 0 && turnCountdown != null) {
                                turnCountdown.stop();
                            }
                        })
                    );
                    turnCountdown.setCycleCount(timeout);
                    turnCountdown.play();
                } else {
                    setActionsEnabled(false);
                    turnIndicator.setText("Waiting for player " + playerId + "...");
                    turnIndicator.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
                }
            });
        }

        @Override
        public void onPlayerTimeout(int playerId) {
            Platform.runLater(() -> {
                if (turnCountdown != null) turnCountdown.stop();

                int myId = SocketService.getInstance().getUserId();
                if (playerId == myId) {
                    isMyTurn = false;
                    turnIndicator.setText("You timed out — auto-folded!");
                    setActionsEnabled(false);
                } else {
                    turnIndicator.setText("Player " + playerId + " timed out");
                }
            });
        }

        @Override
        public void onError(String message) {
            Platform.runLater(() -> {
                turnIndicator.setText("Error: " + message);
                turnIndicator.setTextFill(Color.web(Styles.COLOR_ERROR));
            });
        }

        @Override
        public void onActionLog(String message) {
            Platform.runLater(() -> addActionMessage(message));
        }

        @Override
        public void onGameChatMessage(String username, String message) {
            Platform.runLater(() -> addChatMessage(username, message));
        }

    };

    private static void updateGameState(JSONObject state) {
        int myId = SocketService.getInstance().getUserId();

        PokerTableScreen.currentBet = state.optInt("current_bet", PokerTableScreen.currentBet);

        JSONArray pots = state.optJSONArray("pots");
        int totalPot = 0;
        if (pots != null) {
            for (int i = 0; i < pots.length(); i++) {
                totalPot += pots.getJSONObject(i).optInt("amount", 0);
            }
        }
        potLabel.setText("Pot: " + totalPot);

        JSONArray cards = state.optJSONArray("community_cards");
        if (cards != null) {
            communityCards.getChildren().clear();
            for (int i = 0; i < cards.length(); i++) {
                communityCards.getChildren().add(createCardFromString(cards.getString(i)));
            }
            for (int i = cards.length(); i < 5; i++) {
                communityCards.getChildren().add(createCardBack());
            }
        }

        JSONArray players = state.optJSONArray("players");
        if (players != null) {
            // Count how many opponents (non-self players) there are
            int opponentCount = 0;
            for (int i = 0; i < players.length(); i++) {
                JSONObject p = players.getJSONObject(i);
                if (p.getInt("id") != myId) {
                    opponentCount++;
                }
            }

            rebuildOpponentLayout(opponentCount);

            int opponentIndex = 0;
            for (int i = 0; i < players.length(); i++) {
                JSONObject p = players.getJSONObject(i);
                int pid = p.getInt("id");
                String name = p.optString("username", "Player " + pid);
                int chips = p.optInt("chips", 0);
                String status = p.optString("status", "active");

                boolean isDealer = p.optBoolean("is_dealer", false);
                boolean isSB = p.optBoolean("is_small_blind", false);
                boolean isBB = p.optBoolean("is_big_blind", false);
                String roleTag = isDealer ? " [D]" : isSB ? " [SB]" : isBB ? " [BB]" : "";

                if (pid == myId) {
                    yourChips.setText("Chips: " + chips);
                    myChipCount = chips;
                    String handText = status.equals("folded") ? "You folded" : "Your Hand";
                    yourHandLabel.setText(handText + roleTag);
                } else if (opponentIndex < opponentSeats.size()) {
                    int bet = p.optInt("current_bet", 0);
                    updateOpponentSeat(opponentSeats.get(opponentIndex), name + roleTag, chips, status, bet);

                    int currentTurn = state.optInt("current_turn", -1);
                    opponentSeats.get(opponentIndex).setStyle(pid == currentTurn ? SEAT_ACTIVE : SEAT_NORMAL);
                    opponentIndex++;
                }
            }
        }

        String type = state.optString("type", "");
        if (type.equals("hand_started")) {
            resetOpponentCards();
            for (VBox seat : opponentSeats) {
                if (seat.getChildren().size() > 2 && seat.getChildren().get(2) instanceof Label) {
                    ((Label) seat.getChildren().get(2)).setText("");
                }
                seat.setStyle(SEAT_NORMAL);
            }
        }
        if (type.equals("hand_over")) {
            turnIndicator.setText("Hand over!");
            setActionsEnabled(false);
            showNewHandButton();
        } else if (type.equals("showdown_result")) {
            setActionsEnabled(false);
            handleShowdown(state);
            showNewHandButton();
        } else if (type.equals("game_over")) {
            turnIndicator.setText("Game over!");
            setActionsEnabled(false);
        }
    }

    private static void updateOpponentSeat(VBox seat, String name, int chips, String status, int currentBet) {
        if (seat.getChildren().size() > 0 && seat.getChildren().get(0) instanceof Label) {
            String statusText = status.equals("folded") ? " (folded)" : "";
            Label label = (Label) seat.getChildren().get(0);
            label.setText(name + " - " + chips + statusText);
        }
        if (seat.getChildren().size() > 2 && seat.getChildren().get(2) instanceof Label) {
            Label actionLabel = (Label) seat.getChildren().get(2);
            if (status.equals("folded")) {
                actionLabel.setText("FOLDED");
                actionLabel.setTextFill(Color.web(Styles.COLOR_ERROR));
            } else if (status.equals("all_in")) {
                actionLabel.setText("ALL IN");
                actionLabel.setTextFill(Color.web(Styles.COLOR_GOLD));
            } else if (currentBet > 0) {
                actionLabel.setText("Bet: " + currentBet);
                actionLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
            } else {
                actionLabel.setText("");
            }
        }
    }

    private static void handleShowdown(JSONObject state) {
        JSONArray winners = state.optJSONArray("winners");
        if (winners != null && winners.length() > 0) {
            StringBuilder sb = new StringBuilder(winners.length() > 1 ? "Winners: " : "Winner: ");
            for (int i = 0; i < winners.length(); i++) {
                JSONObject w = winners.getJSONObject(i);
                String name = w.optString("username", "Player");
                int chipsWon = w.optInt("chips_won", 0);
                if (i > 0) sb.append(", ");
                sb.append(name).append(" (+").append(chipsWon).append(")");
            }
            String winnerMessage = sb.toString();
            turnIndicator.setText(sb.toString());
            turnIndicator.setTextFill(Color.web(Styles.COLOR_GOLD));
            addActionMessage(winnerMessage);
        }

        JSONObject holeCards = state.optJSONObject("hole_cards");
        if (holeCards == null) return;

        int myId = SocketService.getInstance().getUserId();
        int opponentIndex = 0;

        JSONArray players = state.optJSONArray("players");
        if (players == null) return;

        for (int i = 0; i < players.length(); i++) {
            JSONObject p = players.getJSONObject(i);
            int pid = p.getInt("id");

            if (pid == myId || opponentIndex >= opponentSeats.size()) continue;

            VBox seat = opponentSeats.get(opponentIndex);
            opponentIndex++;

            String pidStr = String.valueOf(pid);
            if (!holeCards.has(pidStr)) continue;

            JSONArray cards = holeCards.getJSONArray(pidStr);
            if (cards.length() < 2) continue;

            if (seat.getChildren().size() > 1 && seat.getChildren().get(1) instanceof HBox) {
                HBox cardBox = (HBox) seat.getChildren().get(1);
                cardBox.getChildren().clear();
                cardBox.getChildren().addAll(
                    createCardFromString(cards.getString(0)),
                    createCardFromString(cards.getString(1))
                );
            }
        }
    }

    private static void showNewHandButton() {
        Platform.runLater(() -> {
            HBox actions = (HBox) fold.getParent();
            if (actions == null) return;
            
            if (newHandButton != null) {
                actions.getChildren().remove(newHandButton);
            }

            newHandButton = new Button("NEW HAND");
            newHandButton.setStyle(Styles.BUTTON_PRIMARY);
            newHandButton.setCursor(Cursor.HAND);
            newHandButton.setOnAction(e -> {
                SocketService.getInstance().requestNewHand();
                actions.getChildren().remove(newHandButton);
                newHandButton = null;
            });
            actions.getChildren().add(newHandButton);
        });
    }

    private static void setActionsEnabled(boolean enabled) {
        fold.setDisable(!enabled);
        call.setDisable(!enabled);
        raise.setDisable(!enabled);
        fold.setOpacity(enabled ? 1.0 : 0.5);
        call.setOpacity(enabled ? 1.0 : 0.5);
        raise.setOpacity(enabled ? 1.0 : 0.5);
    }

    private static void resetOpponentCards() {
        for (VBox seat : opponentSeats) {
            if (seat.getChildren().size() > 1 && seat.getChildren().get(1) instanceof HBox) {
                HBox cardBox = (HBox) seat.getChildren().get(1);
                cardBox.getChildren().clear();
                cardBox.getChildren().addAll(createCardBack(), createCardBack());
            }
        }
    }

    private static ImageView createCardFromString(String cardStr) {
        try {
            String[] parts = cardStr.split(" of ");
            if (parts.length != 2) return createCardBack();
            String rankName = parts[0].trim();
            String suit = parts[1].trim();
            int rank = rankNameToNumber(rankName);
            if (rank == -1) return createCardBack();
            return createCardImage(suit, rank);
        } catch (Exception e) {
            return createCardBack();
        }
    }

    static int rankNameToNumber(String name) {
        switch (name.toLowerCase()) {
            case "two":   return 2;
            case "three": return 3;
            case "four":  return 4;
            case "five":  return 5;
            case "six":   return 6;
            case "seven": return 7;
            case "eight": return 8;
            case "nine":  return 9;
            case "ten":   return 10;
            case "jack":  return 11;
            case "queen": return 12;
            case "king":  return 13;
            case "ace":   return 14;
            default:      return -1;
        }
    }

    private static VBox createOpponentBox(String name, int chips) {
        Label nameLabel = new Label(name + " - " + chips);
        nameLabel.setTextFill(Color.WHITE);
        nameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 16));

        HBox backCards = new HBox(5, createCardBack(), createCardBack());
        backCards.setAlignment(Pos.CENTER);

        Label actionLabel = new Label("");
        actionLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        actionLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        VBox box = new VBox(8, nameLabel, backCards, actionLabel);
        box.setAlignment(Pos.CENTER);
        box.setStyle(SEAT_NORMAL);

        return box;
    }

    private static ImageView createCardBack() {
        String path = "/images/Cards/Card_Back.png";
        java.net.URL imageUrl = PokerTableScreen.class.getResource(path);

        if (imageUrl == null) return new ImageView();

        Image image = new Image(imageUrl.toExternalForm());
        ImageView imageView = new ImageView(image);
        imageView.setFitWidth(currentSmallCardW);
        imageView.setFitHeight(currentSmallCardH);
        imageView.setPreserveRatio(true);
        return imageView;
    }

    private static ImageView createCardImage(String suit, int rank) {
        String path = "/images/Cards/" + suit + "/" + rank + ".png";
        java.net.URL imageUrl = PokerTableScreen.class.getResource(path);

        if (imageUrl == null) return createCardBack();

        Image image = new Image(imageUrl.toExternalForm());
        ImageView imageView = new ImageView(image);
        imageView.setFitWidth(currentLargeCardW);
        imageView.setFitHeight(currentLargeCardH);
        imageView.setPreserveRatio(true);
        return imageView;
    }

    private static void addActionMessage(String message) {
        if (actionLogBox == null) return;

        Label msg = new Label(message);
        msg.setWrapText(true);
        msg.setTextFill(Color.WHITE);
        msg.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
        msg.setMaxWidth(230);

        actionLogBox.getChildren().add(msg);

        Platform.runLater(() -> {
            if (actionScrollPane != null) {
                actionScrollPane.setVvalue(1.0);
            }
        });
    }

    private static void addChatMessage(String username, String message) {
        if (chatBox == null) return;

        Label msg = new Label(username + ": " + message);
        msg.setWrapText(true);
        msg.setTextFill(Color.WHITE);
        msg.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
        msg.setMaxWidth(230);

        chatBox.getChildren().add(msg);

        Platform.runLater(() -> {
            if (chatScrollPane != null) {
                chatScrollPane.setVvalue(1.0);
            }
        });
    }
}