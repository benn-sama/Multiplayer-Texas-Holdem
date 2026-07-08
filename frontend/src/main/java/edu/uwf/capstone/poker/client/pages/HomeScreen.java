package edu.uwf.capstone.poker.client.pages;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.Base64;

import com.fasterxml.jackson.databind.ObjectMapper;

import edu.uwf.capstone.poker.client.Session;
import edu.uwf.capstone.poker.client.models.User;
import edu.uwf.capstone.poker.client.utils.ServerConfig;
import edu.uwf.capstone.poker.client.utils.Styles;
import javafx.application.Application;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Cursor;
import javafx.scene.Scene;
import javafx.scene.control.Alert;
import javafx.scene.control.Button;
import javafx.scene.control.ButtonType;
import javafx.scene.control.Label;
import javafx.scene.control.TextField;
import javafx.scene.effect.DropShadow;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.StackPane;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Stage;

public class HomeScreen extends Application {
    @Override
    public void start(Stage stage) {
        stage.setTitle("Online Texas Hold'em");
        stage.setScene(createScene(stage));
        stage.show();
    }

    public static Scene createScene(Stage stage) {
        String username = fetchUsername(Session.getToken());

        Label greeting = new Label("Hello " + username + "!");
        greeting.setTextFill(Color.web(Styles.COLOR_GOLD));
        greeting.setEffect(new DropShadow(10, Color.BLACK));

        Label title = new Label("LET'S PLAY POKER");
        title.setTextFill(Color.web(Styles.COLOR_GOLD));

        Label subtitle = new Label("Welcome, " + username + "!");
        subtitle.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        Button randomButton   = primaryButton("PLAY NOW");
        Button tutorialButton = primaryButton("TUTORIAL");
        Button aboutButton    = smallButton("?");
        Button logoutButton   = smallButton("➜]");
        Button friendsButton = smallButton("Friends");


        randomButton.setOnAction(e -> stage.setScene(WaitingRoomScreen.createScene(stage)));
        tutorialButton.setOnAction(e -> stage.setScene(TutorialScreen.createScene(stage)));
        aboutButton.setOnAction(e -> AboutScreen.show(stage, username));


        logoutButton.setOnAction(e -> {
            Alert confirm = new Alert(Alert.AlertType.CONFIRMATION);
            confirm.setTitle("Logout");
            confirm.setHeaderText("Are you sure you want to log out?");
            confirm.setContentText("Your session will be ended.");
            confirm.showAndWait().ifPresent(response -> {
                if (response == ButtonType.OK) {
                    Session.logout();
                    stage.setScene(LoginScreen.createScene(stage));
                }
            });
        });

        VBox menu = new VBox(18);
        menu.setAlignment(Pos.CENTER);
        menu.getChildren().addAll(greeting, title, subtitle, randomButton, tutorialButton);

        HBox rightControls = new HBox(8, logoutButton, friendsButton);
        rightControls.setAlignment(Pos.CENTER_RIGHT);

        BorderPane topBar = new BorderPane();
        topBar.setLeft(aboutButton);
        topBar.setRight(rightControls);
        BorderPane.setMargin(aboutButton, new Insets(10));
        BorderPane.setMargin(rightControls, new Insets(10));

        StackPane root = new StackPane();
        BorderPane mainLayout = new BorderPane();
        mainLayout.setTop(topBar);
        mainLayout.setCenter(menu);
        mainLayout.setStyle(Styles.ROOT_BACKGROUND);

        root.getChildren().add(mainLayout);

        VBox friendsPanel = new VBox(12);
        friendsPanel.setPrefWidth(260);
        friendsPanel.setMaxWidth(260);
        friendsPanel.setMinWidth(260);
        friendsPanel.setPadding(new Insets(15));
        friendsPanel.setStyle(
            "-fx-background-color: #1e1e1e;" +
            "-fx-border-color: #444;" +
            "-fx-border-width: 0 0 0 2;"
        );
        friendsPanel.setVisible(false);
        friendsPanel.setManaged(false);

        Label friendsTitle = new Label("Friends");
        friendsTitle.setTextFill(Color.WHITE);
        friendsTitle.setFont(Font.font("Georgia", FontWeight.BOLD, 18));

        Button closeFriendsButton = smallButton("X");
        closeFriendsButton.setOnAction(e -> {
            friendsPanel.setVisible(false);
            friendsPanel.setManaged(false);
        });

        HBox friendsHeader = new HBox();
        friendsHeader.setAlignment(Pos.CENTER_LEFT);
        friendsHeader.setSpacing(10);
        friendsHeader.getChildren().addAll(friendsTitle, closeFriendsButton);

        Button addFriendButton = primaryButton("ADD FRIEND");

        TextField friendUsernameField = new TextField();
        friendUsernameField.setPromptText("Enter username");
        friendUsernameField.setVisible(false);
        friendUsernameField.setManaged(false);

        Button sendFriendRequestButton = primaryButton("SEND");
        sendFriendRequestButton.setVisible(false);
        sendFriendRequestButton.setManaged(false);

        Label friendStatusLabel = new Label("");
        friendStatusLabel.setTextFill(Color.LIGHTGRAY);

        addFriendButton.setOnAction(e -> {
            friendUsernameField.setVisible(true);
            friendUsernameField.setManaged(true);
            sendFriendRequestButton.setVisible(true);
            sendFriendRequestButton.setManaged(true);
        });

        sendFriendRequestButton.setOnAction(e -> {
            String friendUsername = friendUsernameField.getText().trim();

            if (friendUsername.isEmpty()) {
                friendStatusLabel.setText("Enter a username.");
                return;
            }

            friendStatusLabel.setText("Friend request feature coming next for: " + friendUsername);

            // later this is where you call backend
            // ex: send friend request API/socket call

            friendUsernameField.clear();
        });

        friendsPanel.getChildren().addAll(
            friendsHeader,
            addFriendButton,
            friendUsernameField,
            sendFriendRequestButton,
            friendStatusLabel
        );

        root.getChildren().add(friendsPanel);
        StackPane.setAlignment(friendsPanel, Pos.CENTER_RIGHT);

        friendsButton.setOnAction(e -> {
            double w = stage.getWidth();
            double h = stage.getHeight();
            stage.setScene(FriendsScreen.createScene(stage));
            stage.setWidth(w);
            stage.setHeight(h);
        });

        Scene scene = new Scene(root);

        root.widthProperty().addListener((obs, o, n) -> updateResponsive(root, greeting, title, subtitle,
                randomButton, tutorialButton));
        root.heightProperty().addListener((obs, o, n) -> updateResponsive(root, greeting, title, subtitle,
                randomButton, tutorialButton));

        root.layoutBoundsProperty().addListener((obs, o, n) -> updateResponsive(root, greeting, title, subtitle,
                randomButton, tutorialButton));

        return scene;
    }

    private static void updateResponsive(StackPane root, Label greeting, Label title, Label subtitle,
            Button random, Button tutorial) {
        double w = root.getWidth();
        double h = root.getHeight();
        if (w == 0 || h == 0) return;

        double ref = Math.min(w, h);

        greeting.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.055, 18, 32)));
        title.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.045, 16, 26)));
        subtitle.setFont(Font.font("Georgia", FontWeight.NORMAL, clamp(ref * 0.028, 11, 16)));

        double btnWidth = clamp(w * 0.35, 160, 280);
        double btnHeight = clamp(h * 0.065, 32, 48);
        double btnFont = clamp(ref * 0.028, 11, 16);

        for (Button btn : new Button[]{random, tutorial}) {
            btn.setPrefWidth(btnWidth);
            btn.setPrefHeight(btnHeight);
            btn.setFont(Font.font("Georgia", FontWeight.BOLD, btnFont));
        }
    }

    private static double clamp(double value, double min, double max) {
        return Math.max(min, Math.min(max, value));
    }

    private static String fetchUsername(String token) {
        try {
            String payload = new String(Base64.getUrlDecoder().decode(token.split("\\.")[1]));
            ObjectMapper mapper = new ObjectMapper();
            int userId = mapper.readTree(payload).get("sub").asInt();

            HttpClient client = HttpClient.newHttpClient();
            HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(ServerConfig.BASE_URL + "/users/" + userId))
                .header("Authorization", "Bearer " + token)
                .GET()
                .build();

            HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
            User user = mapper.readValue(response.body(), User.class);
            return user.getUsername();
        } catch (Exception e) {
            e.printStackTrace();
            return "Player";
        }
    }

    private static Button primaryButton(String text) {
        Button btn = new Button(text);
        btn.setStyle(Styles.BUTTON_PRIMARY);
        btn.setCursor(Cursor.HAND);
        return btn;
    }

    private static Button smallButton(String text) {
        Button btn = new Button(text);
        btn.setStyle(Styles.BUTTON_ICON);
        btn.setCursor(Cursor.HAND);
        return btn;
    }

    public static void main(String[] args) {
        launch(args);
    }
}