package edu.uwf.capstone.poker.client.pages;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import edu.uwf.capstone.poker.client.utils.ServerConfig;
import edu.uwf.capstone.poker.client.utils.Styles;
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

public class SignUpScreen {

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

        Label subtitle = new Label("Create Your Account");
        subtitle.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));

        Label usernameLabel = new Label("Username");
        usernameLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        usernameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));

        TextField usernameField = new TextField();
        usernameField.setPromptText("Choose a username (max 12 characters)");
        usernameField.setMaxWidth(Double.MAX_VALUE);
        usernameField.setPrefHeight(38);
        usernameField.setStyle(Styles.INPUT_FIELD);

        Label passwordLabel = new Label("Password");
        passwordLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        passwordLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));

        PasswordField passwordField = new PasswordField();
        passwordField.setPromptText("Choose a password (min 6 characters)");
        passwordField.setMaxWidth(Double.MAX_VALUE);
        passwordField.setPrefHeight(38);
        passwordField.setStyle(Styles.INPUT_FIELD);

        Label confirmLabel = new Label("Confirm Password");
        confirmLabel.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        confirmLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));

        PasswordField confirmField = new PasswordField();
        confirmField.setPromptText("Re-enter your password");
        confirmField.setMaxWidth(Double.MAX_VALUE);
        confirmField.setPrefHeight(38);
        confirmField.setStyle(Styles.INPUT_FIELD);

        Label errorLabel = new Label();
        errorLabel.setStyle(Styles.LABEL_ERROR);
        errorLabel.setVisible(false);

        Label successLabel = new Label();
        successLabel.setTextFill(Color.web("#22c55e"));
        successLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        successLabel.setVisible(false);

        Button signUpButton = new Button("SIGN UP");
        signUpButton.setMaxWidth(Double.MAX_VALUE);
        signUpButton.setPrefHeight(40);
        signUpButton.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        signUpButton.setStyle(Styles.BUTTON_SUBMIT);
        signUpButton.setEffect(new DropShadow(5, Color.rgb(0, 0, 0, 0.3)));

        signUpButton.setOnMouseEntered(e -> signUpButton.setStyle(Styles.BUTTON_SUBMIT_HOVER));
        signUpButton.setOnMouseExited(e -> signUpButton.setStyle(Styles.BUTTON_SUBMIT));

        signUpButton.setOnAction(e -> {
            String username = usernameField.getText().trim();
            String password = passwordField.getText().trim();
            String confirm = confirmField.getText().trim();

            errorLabel.setVisible(false);
            successLabel.setVisible(false);

            if (username.isEmpty() || password.isEmpty() || confirm.isEmpty()) {
                errorLabel.setText("Please fill in all fields.");
                errorLabel.setVisible(true);
                return;
            }

            if (username.length() > 12) {
                errorLabel.setText("Username must be 12 characters or less.");
                errorLabel.setVisible(true);
                return;
            }

            if (password.length() < 6) {
                errorLabel.setText("Password must be at least 6 characters.");
                errorLabel.setVisible(true);
                return;
            }

            if (!password.equals(confirm)) {
                errorLabel.setText("Passwords do not match.");
                errorLabel.setVisible(true);
                return;
            }

            signUpButton.setDisable(true);
            signUpButton.setText("Creating account...");

            String json = "{\"username\":\"" + username.replace("\"", "\\\"")
                + "\",\"password\":\"" + password.replace("\"", "\\\"") + "\"}";

            HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(ServerConfig.BASE_URL + "/create-user/register"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(json, StandardCharsets.UTF_8))
                .build();

            HttpClient client = HttpClient.newBuilder()
                .version(HttpClient.Version.HTTP_1_1)
                .build();

            client.sendAsync(request, HttpResponse.BodyHandlers.ofString())
                .thenAccept(response -> {
                    Platform.runLater(() -> {
                        signUpButton.setDisable(false);
                        signUpButton.setText("SIGN UP");

                        if (response.statusCode() == 200) {
                            successLabel.setText("Account created! Redirecting to login...");
                            successLabel.setVisible(true);

                            new Thread(() -> {
                                try { Thread.sleep(1500); } catch (InterruptedException ignored) {}
                                Platform.runLater(() -> stage.setScene(LoginScreen.createScene(stage)));
                            }).start();
                        } else {
                            try {
                                ObjectMapper mapper = new ObjectMapper();
                                JsonNode node = mapper.readTree(response.body());
                                String detail = node.has("detail") ? node.get("detail").asText() : "Registration failed.";
                                errorLabel.setText(detail);
                            } catch (Exception ex) {
                                errorLabel.setText("Registration failed. Please try again.");
                            }
                            errorLabel.setVisible(true);
                        }
                    });
                })
                .exceptionally(ex -> {
                    Platform.runLater(() -> {
                        signUpButton.setDisable(false);
                        signUpButton.setText("SIGN UP");
                        errorLabel.setText("Could not connect to server.");
                        errorLabel.setVisible(true);
                    });
                    return null;
                });
        });

        Label hasAccountLabel = new Label("Already have an account?");
        hasAccountLabel.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
        hasAccountLabel.setFont(Font.font("Georgia", 12));

        Hyperlink loginLink = new Hyperlink("Log In");
        loginLink.setTextFill(Color.web(Styles.COLOR_GOLD));
        loginLink.setFont(Font.font("Georgia", FontWeight.BOLD, 12));
        loginLink.setStyle("-fx-border-color: transparent;");
        loginLink.setOnAction(e -> stage.setScene(LoginScreen.createScene(stage)));

        VBox formBox = new VBox(6,
            title, subtitle,
            new Label("") {{ setPrefHeight(8); }},
            usernameLabel, usernameField,
            passwordLabel, passwordField,
            confirmLabel, confirmField,
            errorLabel, successLabel,
            new Label("") {{ setPrefHeight(3); }},
            signUpButton,
            new Label("") {{ setPrefHeight(2); }},
            hasAccountLabel, loginLink
        );
        formBox.setAlignment(Pos.CENTER);
        formBox.setPadding(new Insets(25, 40, 25, 40));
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

        return new Scene(root, 600, 550);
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
            java.net.URL imageUrl = SignUpScreen.class.getResource(imagePath);
            if (imageUrl == null) return card;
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