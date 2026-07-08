package edu.uwf.capstone.poker.client.pages;

import org.json.JSONObject;

import edu.uwf.capstone.poker.client.utils.SocketService;
import edu.uwf.capstone.poker.client.utils.Styles;
import javafx.application.Platform;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Cursor;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.effect.DropShadow;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Stage;

public class WaitingRoomScreen {
    public static Scene createScene(Stage stage) {
        Label title = new Label("RANDOM MATCHMAKING");
        title.setFont(Font.font("Georgia", FontWeight.BOLD, 26));
        title.setTextFill(Color.web(Styles.COLOR_GOLD));
        title.setEffect(new DropShadow(10, Color.BLACK));

        Label subtitle = new Label("Joining queue for a 3-player game");
        subtitle.setFont(Font.font("Georgia", FontWeight.NORMAL, 16));
        subtitle.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        Label status = new Label("Connecting to server...");
        status.setFont(Font.font("Georgia", FontWeight.NORMAL, 18));
        status.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        Label playerCount = new Label("Waiting for players...");
        playerCount.setStyle(Styles.LABEL_STATUS);

        Button cancelButton = new Button("CANCEL");
        cancelButton.setStyle(Styles.BUTTON_PRIMARY);
        cancelButton.setCursor(Cursor.HAND);

        SocketService ss = SocketService.getInstance();

        SocketService.GameEventListener listener = new SocketService.GameEventListener() {
            @Override
            public void onConnected() {
                Platform.runLater(() -> {
                    status.setText("Connected. Joining matchmaking queue...");
                    ss.joinRoom();
                });
            }

            @Override
            public void onRoomJoined(String roomId, JSONObject gameState) {
                Platform.runLater(() -> {
                    ss.removeListener(this);
                    status.setText("Match found! Starting game...");
                    playerCount.setText("Joining table " + roomId);
                    stage.setScene(PokerTableScreen.createScene(stage));
                });
            }

            @Override
            public void onQueueUpdate(int position, int queueSize, int needed) {
                Platform.runLater(() -> {
                    status.setText("Queue position: " + position);
                    int remaining = needed - queueSize;
                    if (remaining > 0) {
                        playerCount.setText(queueSize + " / " + needed + " players in queue");
                    } else {
                        playerCount.setText("All players found. Starting game...");
                    }
                });
            }

            @Override
            public void onDisconnected() {
                Platform.runLater(() -> {
                    status.setText("Disconnected from server.");
                    playerCount.setText("Please go back and try again.");
                });
            }

            @Override
            public void onError(String message) {
                Platform.runLater(() -> {
                    status.setText("Error: " + message);
                    playerCount.setText("Unable to join matchmaking.");
                });
            }
        };

        cancelButton.setOnAction(e -> {
            ss.removeListener(listener);
            ss.disconnect();
            stage.setScene(HomeScreen.createScene(stage));
        });

        ss.addListener(listener);
        ss.connect();

        VBox centerBox = new VBox(20);
        centerBox.setAlignment(Pos.CENTER);
        centerBox.getChildren().addAll(title, subtitle, status, playerCount, cancelButton);

        BorderPane root = new BorderPane();
        root.setCenter(centerBox);
        root.setPadding(new Insets(20));
        root.setStyle(Styles.ROOT_BACKGROUND);

        return new Scene(root);
    }
}