package edu.uwf.capstone.poker.client.pages;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonMappingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import edu.uwf.capstone.poker.client.Session;
import edu.uwf.capstone.poker.client.utils.ServerConfig;
import edu.uwf.capstone.poker.client.utils.SocketService;
import edu.uwf.capstone.poker.client.utils.Styles;
import javafx.application.Application;
import javafx.application.Platform;
import javafx.beans.binding.Bindings;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Hyperlink;
import javafx.scene.control.Label;
import javafx.scene.control.PasswordField;
import javafx.scene.control.TextField;
import javafx.scene.effect.DropShadow;
import javafx.scene.image.Image;
import javafx.scene.image.ImageView;
import javafx.scene.layout.StackPane;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Stage;

public class LoginScreen extends Application {
    @Override
    public void start(Stage stage) {
        stage.setTitle("Texas Hold'em - Login");
        stage.setMinWidth(400);
        stage.setMinHeight(450);
        stage.setScene(createScene(stage));
        stage.show();
    }

    public static Scene createScene(Stage stage) {
        StackPane root = new StackPane();
        root.setStyle(Styles.ROOT_BACKGROUND);

        ImageView topLeft     = createCornerCard("/images/Cards/Spades/14.png");
        ImageView topRight    = createCornerCard("/images/Cards/Hearts/14.png");
        ImageView bottomLeft  = createCornerCard("/images/Cards/Diamonds/14.png");
        ImageView bottomRight = createCornerCard("/images/Cards/Clubs/14.png");

        bindCardSize(topLeft, root);
        bindCardSize(topRight, root);
        bindCardSize(bottomLeft, root);
        bindCardSize(bottomRight, root);

        topLeft.setRotate(-15);
        topRight.setRotate(15);
        bottomLeft.setRotate(15);
        bottomRight.setRotate(-15);

        StackPane.setAlignment(topLeft, Pos.TOP_LEFT);
        StackPane.setAlignment(topRight, Pos.TOP_RIGHT);
        StackPane.setAlignment(bottomLeft, Pos.BOTTOM_LEFT);
        StackPane.setAlignment(bottomRight, Pos.BOTTOM_RIGHT);

        StackPane.setMargin(topLeft, new Insets(15));
        StackPane.setMargin(topRight, new Insets(15));
        StackPane.setMargin(bottomLeft, new Insets(15));
        StackPane.setMargin(bottomRight, new Insets(15));

        Label title = new Label("TEXAS HOLD'EM");
        title.setTextFill(Color.web(Styles.COLOR_GOLD));
        title.setEffect(new DropShadow(10, Color.BLACK));

        Label subtitle = new Label("Welcome to the Table");
        subtitle.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        Label usernameLabel = new Label("Username");
        usernameLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        usernameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));

        TextField usernameField = new TextField();
        usernameField.setPromptText("Enter your username");
        usernameField.setMaxWidth(Double.MAX_VALUE);
        usernameField.setPrefHeight(38);
        usernameField.setStyle(Styles.INPUT_FIELD);

        Label passwordLabel = new Label("Password");
        passwordLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        passwordLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));

        PasswordField passwordField = new PasswordField();
        passwordField.setPromptText("Enter your password");
        passwordField.setMaxWidth(Double.MAX_VALUE);
        passwordField.setPrefHeight(38);
        passwordField.setStyle(Styles.INPUT_FIELD);

        Label errorLabel = new Label();
        errorLabel.setStyle(Styles.LABEL_ERROR);
        errorLabel.setVisible(false);

        Button loginButton = new Button("LOG IN");
        loginButton.setMaxWidth(Double.MAX_VALUE);
        loginButton.setPrefHeight(40);
        loginButton.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        loginButton.setStyle(Styles.BUTTON_SUBMIT);
        loginButton.setEffect(new DropShadow(5, Color.rgb(0, 0, 0, 0.3)));

        loginButton.setOnMouseEntered(e -> loginButton.setStyle(Styles.BUTTON_SUBMIT_HOVER));
        loginButton.setOnMouseExited(e -> loginButton.setStyle(Styles.BUTTON_SUBMIT));

        loginButton.setOnAction(e -> {
            String username = usernameField.getText().trim();
            String password = passwordField.getText().trim();

            if (username.isEmpty() || password.isEmpty()) {
                errorLabel.setText("Please fill in all fields.");
                errorLabel.setVisible(true);
                return;
            }

            errorLabel.setVisible(false);
            loginButton.setDisable(true);
            loginButton.setText("Logging in...");

            String formBody =
                "grant_type=password" +
                "&username=" + URLEncoder.encode(username, StandardCharsets.UTF_8) +
                "&password=" + URLEncoder.encode(password, StandardCharsets.UTF_8);

            HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(ServerConfig.BASE_URL + "/auth/login"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .POST(HttpRequest.BodyPublishers.ofString(formBody, StandardCharsets.UTF_8))
                .build();

            HttpClient client = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .build();

            client.sendAsync(request, HttpResponse.BodyHandlers.ofString())
                .thenAccept(response -> {
                    Platform.runLater(() -> {
                        loginButton.setDisable(false);
                        loginButton.setText("LOG IN");

                        switch (response.statusCode()) {
                            case 200:
                                try {
                                    ObjectMapper mapper = new ObjectMapper();
                                    JsonNode jsonNode = mapper.readTree(response.body());
                                    String token = jsonNode.get("access_token").asText();

                                    Session.login(token);
                                    String payload = new String(java.util.Base64.getUrlDecoder().decode(token.split("\\.")[1]));
                                    int userId = mapper.readTree(payload).get("sub").asInt();
                                    SocketService ss = SocketService.getInstance();
                                    ss.setPlayer(userId, username);

                                    stage.setTitle("Online Texas Hold'em");
                                    stage.setScene(HomeScreen.createScene(stage));
                                    stage.setResizable(true);
                                } catch (JsonMappingException e1) {
                                    e1.printStackTrace();
                                } catch (JsonProcessingException e1) {
                                    e1.printStackTrace();
                                }
                                break;

                            case 401:
                                errorLabel.setText("Incorrect username or password.");
                                errorLabel.setVisible(true);
                                break;

                            default:
                                errorLabel.setText("Server error. Please try again.");
                                errorLabel.setVisible(true);
                                break;
                        }
                    });
                })
                .exceptionally(ex -> {
                    Platform.runLater(() -> {
                        loginButton.setDisable(false);
                        loginButton.setText("LOG IN");
                        errorLabel.setText("Could not connect to server.");
                        errorLabel.setVisible(true);
                    });
                    return null;
                });
        });

        Label noAccountLabel = new Label("Don't have an account?");
        noAccountLabel.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
        noAccountLabel.setFont(Font.font("Georgia", 12));

        Hyperlink signUpLink = new Hyperlink("Sign Up");
        signUpLink.setTextFill(Color.web(Styles.COLOR_GOLD));
        signUpLink.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        signUpLink.setStyle("-fx-border-color: transparent;");
        signUpLink.setOnAction(e -> stage.setScene(SignUpScreen.createScene(stage)));

        VBox formBox = new VBox(6,
            title, subtitle,
            new Label("") {{ setPrefHeight(10); }},
            usernameLabel, usernameField,
            passwordLabel, passwordField,
            errorLabel,
            new Label("") {{ setPrefHeight(5); }},
            loginButton,
            new Label("") {{ setPrefHeight(2); }},
            noAccountLabel, signUpLink
        );
        formBox.setAlignment(Pos.CENTER);
        formBox.setPadding(new Insets(30, 40, 30, 40));
        formBox.setStyle(Styles.FORM_BOX);
        formBox.setEffect(new DropShadow(20, Color.rgb(0, 0, 0, 0.5)));

        formBox.maxWidthProperty().bind(Bindings.createDoubleBinding(() -> {
            double w = root.getWidth() * 0.55;
            return Math.max(300, Math.min(420, w));
        }, root.widthProperty()));

        root.widthProperty().addListener((obs, o, n) -> updateFonts(root, title, subtitle));
        root.heightProperty().addListener((obs, o, n) -> updateFonts(root, title, subtitle));

        root.getChildren().addAll(
            topLeft, topRight, bottomLeft, bottomRight,
            formBox
        );
        StackPane.setAlignment(formBox, Pos.CENTER);

        return new Scene(root, 600, 500);
    }

    private static void updateFonts(StackPane root, Label title, Label subtitle) {
        double ref = Math.min(root.getWidth(), root.getHeight());
        double titleSize = clamp(ref * 0.055, 20, 34);
        double subSize   = clamp(ref * 0.03, 11, 16);
        title.setFont(Font.font("Georgia", FontWeight.BOLD, titleSize));
        subtitle.setFont(Font.font("Georgia", FontWeight.NORMAL, subSize));
    }

    private static void bindCardSize(ImageView card, StackPane root) {
        card.fitWidthProperty().bind(Bindings.createDoubleBinding(() -> {
            double ref = Math.min(root.getWidth(), root.getHeight());
            return clamp(ref * 0.13, 40, 90);
        }, root.widthProperty(), root.heightProperty()));
        card.setPreserveRatio(true);
    }

    private static double clamp(double value, double min, double max) {
        return Math.max(min, Math.min(max, value));
    }

    private static ImageView createCornerCard(String imagePath) {
        ImageView card = new ImageView();
        try {
            java.net.URL imageUrl = LoginScreen.class.getResource(imagePath);
            if (imageUrl == null) {
                System.err.println("Could not load card image: " + imagePath);
                return card;
            }
            card.setImage(new Image(imageUrl.toExternalForm()));
        } catch (Exception e) {
            System.err.println("Could not load card image: " + imagePath);
        }
        card.setFitWidth(70);
        card.setPreserveRatio(true);
        card.setOpacity(0.5);
        card.setEffect(new DropShadow(5, Color.rgb(0, 0, 0, 0.4)));
        return card;
    }
}