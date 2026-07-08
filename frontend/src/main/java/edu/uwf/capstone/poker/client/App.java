package edu.uwf.capstone.poker.client;

import edu.uwf.capstone.poker.client.pages.LoginScreen;
import javafx.application.Application;
import javafx.stage.Stage;

public class App extends Application {

    @Override
    public void start(Stage stage) {
        stage.setTitle("Online Texas Hold'em");
        stage.setWidth(600);
        stage.setHeight(500);
        stage.setResizable(true);
        stage.setScene(LoginScreen.createScene(stage));

        stage.show();
    }

    public static void main(String[] args) {
        launch();
    }
}