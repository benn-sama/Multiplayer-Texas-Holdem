package edu.uwf.capstone.poker.client.pages;

import edu.uwf.capstone.poker.client.utils.Styles;
import javafx.beans.binding.Bindings;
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

public class AboutScreen {
    public static void show(Stage stage, String username) {

        Label title = new Label("ABOUT ONLINE TEXAS HOLD'EM");
        title.setTextFill(Color.web(Styles.COLOR_GOLD));
        title.setEffect(new DropShadow(10, Color.BLACK));

        Label description = new Label(
            "Online Texas Hold'em is a multiplayer poker application designed to let " +
            "users play Texas Hold'em in a real-time online environment.\n\n" +
            "Players will be able to play poker, use random matchmaking, " +
            "interact with friends, and complete a guided tutorial.\n\n" +
            "The purpose of this app is to create an accessible and " +
            "interactive poker platform as part of our capstone project."
        );
        description.setTextFill(Color.web(Styles.COLOR_TEXT_LIGHT));
        description.setWrapText(true);

        Button backButton = new Button("BACK");
        backButton.setCursor(Cursor.HAND);
        backButton.setStyle(Styles.BUTTON_PRIMARY);
        backButton.setOnAction(e -> {
            double width  = stage.getWidth();
            double height = stage.getHeight();
            stage.setScene(HomeScreen.createScene(stage));
            stage.setWidth(width);
            stage.setHeight(height);
        });

        VBox content = new VBox(20, title, description, backButton);
        content.setAlignment(Pos.CENTER);
        content.setPadding(new Insets(30));

        BorderPane root = new BorderPane();
        root.setCenter(content);
        root.setStyle(Styles.ROOT_BACKGROUND);

        description.maxWidthProperty().bind(Bindings.createDoubleBinding(() ->
            clamp(root.getWidth() * 0.65, 280, 500),
            root.widthProperty()
        ));

        root.widthProperty().addListener((obs, o, n) -> updateFonts(root, title, description, backButton));
        root.heightProperty().addListener((obs, o, n) -> updateFonts(root, title, description, backButton));

        double currentWidth = stage.getWidth();
        double currentHeight = stage.getHeight();

        stage.setScene(new Scene(root));
        stage.setWidth(currentWidth);
        stage.setHeight(currentHeight);
    }

    private static void updateFonts(BorderPane root, Label title, Label description, Button back) {
        double w = root.getWidth();
        double h = root.getHeight();
        if (w == 0 || h == 0) return;

        double ref = Math.min(w, h);
        title.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.05, 16, 28)));
        description.setFont(Font.font("Georgia", FontWeight.NORMAL, clamp(ref * 0.03, 11, 16)));
        back.setFont(Font.font("Georgia", FontWeight.BOLD, clamp(ref * 0.028, 11, 16)));
        back.setPrefWidth(clamp(w * 0.3, 120, 220));
        back.setPrefHeight(clamp(h * 0.06, 30, 44));
    }

    private static double clamp(double value, double min, double max) {
        return Math.max(min, Math.min(max, value));
    }
}