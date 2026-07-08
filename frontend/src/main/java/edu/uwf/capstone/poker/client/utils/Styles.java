package edu.uwf.capstone.poker.client.utils;

import javafx.beans.binding.Bindings;
import javafx.beans.binding.DoubleBinding;
import javafx.beans.property.ReadOnlyDoubleProperty;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.TextField;
import javafx.scene.layout.HBox;
import javafx.scene.layout.Priority;
import javafx.scene.layout.Region;
import javafx.scene.layout.VBox;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;

public class Styles {
    public static final String COLOR_GOLD         = "#FFD700";
    public static final String COLOR_GOLD_HOVER   = "#FFC107";
    public static final String COLOR_GREEN_DARK   = "#1a5c2a";
    public static final String COLOR_GREEN_MID    = "#2d8a4e";
    public static final String COLOR_GREEN_FIELD  = "#0d3b1a";
    public static final String COLOR_GREEN_BORDER = "#4CAF50";
    public static final String COLOR_TEXT_WHITE   = "#FFFFFF";
    public static final String COLOR_TEXT_LIGHT   = "#C8E6C9";
    public static final String COLOR_TEXT_MUTED   = "#A5D6A7";
    public static final String COLOR_TEXT_PROMPT  = "#7CB88A";
    public static final String COLOR_ERROR        = "#FF6B6B";

    public static final String ROOT_BACKGROUND =
        "-fx-background-color: linear-gradient(to bottom, #1a5c2a, #2d8a4e, #1a5c2a);";

    public static final String LABEL_SUBTITLE =
        "-fx-text-fill: " + COLOR_TEXT_LIGHT + ";";

    public static final String LABEL_STATUS =
        "-fx-text-fill: " + COLOR_TEXT_MUTED + ";";

    public static final String LABEL_FIELD =
        "-fx-font-weight: bold;" +
        "-fx-text-fill: " + COLOR_TEXT_LIGHT + ";";

    public static final String LABEL_ERROR =
        "-fx-font-weight: bold;" +
        "-fx-text-fill: " + COLOR_ERROR + ";";

    public static final String BUTTON_PRIMARY = 
        "-fx-background-color: " + COLOR_GREEN_DARK + ";" +
        "-fx-text-fill: " + COLOR_TEXT_WHITE + ";" +
        "-fx-font-weight: bold;" +
        "-fx-background-radius: 8px;" +
        "-fx-border-color: " + COLOR_GOLD + ";" +
        "-fx-border-radius: 8px;" +
        "-fx-border-width: 2px;";

    public static final String BUTTON_SUBMIT =
        "-fx-background-color: " + COLOR_GOLD + ";" +
        "-fx-text-fill: " + COLOR_GREEN_DARK + ";" +
        "-fx-font-weight: bold;" +
        "-fx-background-radius: 8;" +
        "-fx-cursor: hand;";

    public static final String BUTTON_SUBMIT_HOVER =
        "-fx-background-color: " + COLOR_GOLD_HOVER + ";" +
        "-fx-text-fill: " + COLOR_GREEN_DARK + ";" +
        "-fx-font-weight: bold;" +
        "-fx-background-radius: 8;" +
        "-fx-cursor: hand;";

    public static final String BUTTON_ICON =
        "-fx-background-color: transparent;" +
        "-fx-text-fill: " + COLOR_TEXT_WHITE + ";";

    public static final String INPUT_FIELD =
        "-fx-background-color: " + COLOR_GREEN_FIELD + ";" +
        "-fx-text-fill: " + COLOR_TEXT_WHITE + ";" +
        "-fx-prompt-text-fill: " + COLOR_TEXT_PROMPT + ";" +
        "-fx-background-radius: 8;" +
        "-fx-border-color: " + COLOR_GREEN_BORDER + ";" +
        "-fx-border-radius: 8;" +
        "-fx-border-width: 1.5;" +
        "-fx-padding: 5 10;";

    public static final String FORM_BOX =
        "-fx-background-color: rgba(0, 0, 0, 0.35);" +
        "-fx-background-radius: 16;";

    public static DoubleBinding respnsiveFontSize(
        ReadOnlyDoubleProperty width,
        ReadOnlyDoubleProperty height, 
        double factor,
        double minSize,
        double maxSize) {
        return Bindings.createDoubleBinding(() -> {
            double ref = Math.min(width.get(), height.get());
            return Math.max(minSize, Math.min(maxSize, ref * factor));
        }, width, height);
    }

    public static void bindFontSize(
        Label label,
        ReadOnlyDoubleProperty width,
        ReadOnlyDoubleProperty height,
        double factor,
        double minSize,
        double maxSize,
        FontWeight weight) {
        DoubleBinding fontSize = respnsiveFontSize(width, height, factor, minSize, maxSize);
        fontSize.addListener((obs, oldVal, newVal) -> {
            label.setFont(Font.font("Georgia", weight, newVal.doubleValue()));
        });

        label.setFont(Font.font("Georgia", weight, fontSize.get()));
    }

    public static void bindFontWidth(
        Button button,
        ReadOnlyDoubleProperty width,
        double percent,
        double min,
        double max) {
        button.prefWidthProperty().bind(Bindings.createDoubleBinding(() -> {
            double w = width.get() * percent;
            return Math.max(min, Math.min(max, w));
        }, width));
    }

    public static void bindFieldWidth(
        TextField field,
        ReadOnlyDoubleProperty width,
        double percent,
        double min,
        double max) {
        field.prefWidthProperty().bind(Bindings.createDoubleBinding(() -> {
            double w = width.get() * percent;
            return Math.max(min, Math.min(max, w));
        }, width));
    }

    public static void growInVBox(Region region) {
        VBox.setVgrow(region, Priority.ALWAYS);
    }

    public static void growInHBox(Region region) {
        HBox.setHgrow(region, Priority.ALWAYS);
    }
}
