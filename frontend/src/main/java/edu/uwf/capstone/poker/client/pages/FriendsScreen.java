package edu.uwf.capstone.poker.client.pages;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Base64;
import java.util.List;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import edu.uwf.capstone.poker.client.Session;
import edu.uwf.capstone.poker.client.utils.ServerConfig;
import edu.uwf.capstone.poker.client.utils.SocketService;
import edu.uwf.capstone.poker.client.utils.Styles;
import javafx.application.Platform;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.Cursor;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.ScrollPane;
import javafx.scene.control.TextField;
import javafx.scene.effect.DropShadow;
import javafx.scene.image.Image;
import javafx.scene.image.ImageView;
import javafx.scene.layout.BorderPane;
import javafx.scene.layout.HBox;
import javafx.scene.layout.Priority;
import javafx.scene.layout.Region;
import javafx.scene.layout.VBox;
import javafx.scene.paint.Color;
import javafx.scene.shape.Circle;
import javafx.scene.text.Font;
import javafx.scene.text.FontWeight;
import javafx.stage.Modality;
import javafx.stage.Stage;

public class FriendsScreen {

    // -----------------------------------------------------------------------
    // Data models
    // -----------------------------------------------------------------------

    public enum FriendStatus { ONLINE, IN_GAME, OFFLINE }

    public static class FriendEntry {
        public final int userId;
        public final String username;
        public final FriendStatus status;
        /** The Friends row id from the backend; -1 when not yet persisted (e.g. search results). */
        public final int friendshipId;

        public FriendEntry(int userId, String username, FriendStatus status, int friendshipId) {
            this.userId       = userId;
            this.username     = username;
            this.status       = status;
            this.friendshipId = friendshipId;
        }

        /** Convenience constructor for search results where no friendship row exists yet. */
        public FriendEntry(int userId, String username, FriendStatus status) {
            this(userId, username, status, -1);
        }
    }

    public static class PendingRequest {
        public final int requestId;
        public final int fromUserId;
        public final String fromUsername;

        public PendingRequest(int requestId, int fromUserId, String fromUsername) {
            this.requestId    = requestId;
            this.fromUserId   = fromUserId;
            this.fromUsername = fromUsername;
        }
    }

    // -----------------------------------------------------------------------
    // Scene factory
    // -----------------------------------------------------------------------

    public static Scene createScene(Stage stage) {
        int currentUserId = getCurrentUserId();

        List<FriendEntry>    friends        = new ArrayList<>();
        List<PendingRequest> pendingRequests = new ArrayList<>();
        List<FriendEntry>    searchResults  = new ArrayList<>();

        // ---- TOP BAR ----
        Button backButton = new Button("← BACK");
        backButton.setStyle(Styles.BUTTON_PRIMARY);
        backButton.setCursor(Cursor.HAND);
        backButton.setPrefHeight(32);
        // NOTE: setOnAction is set later, after the socket listener is created,
        // so we can detach it on back-navigation.

        Label titleLabel = new Label("FRIENDS");
        titleLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 24));
        titleLabel.setTextFill(Color.web(Styles.COLOR_GOLD));
        titleLabel.setEffect(new DropShadow(8, Color.BLACK));

        BorderPane topBar = new BorderPane();
        topBar.setLeft(backButton);
        topBar.setCenter(titleLabel);
        topBar.setPadding(new Insets(12, 15, 8, 15));
        BorderPane.setAlignment(titleLabel, Pos.CENTER);

        // ---- TAB BUTTONS ----
        Button yourFriendsBtn   = new Button("Your Friends");
        Button searchFriendsBtn = new Button("Search for Friends");
        yourFriendsBtn.setCursor(Cursor.HAND);
        searchFriendsBtn.setCursor(Cursor.HAND);
        yourFriendsBtn.setPrefSize(160, 36);
        searchFriendsBtn.setPrefSize(180, 36);

        HBox tabBar = new HBox(10, yourFriendsBtn, searchFriendsBtn);
        tabBar.setAlignment(Pos.CENTER);
        tabBar.setPadding(new Insets(6, 0, 10, 0));

        // ---- YOUR FRIENDS CONTENT ----
        VBox friendsListBox = new VBox(8);
        friendsListBox.setPadding(new Insets(5, 15, 15, 15));

        ScrollPane friendsScroll = new ScrollPane(friendsListBox);
        friendsScroll.setFitToWidth(true);
        friendsScroll.setStyle("-fx-background-color: transparent; -fx-background: transparent;");
        friendsScroll.setHbarPolicy(ScrollPane.ScrollBarPolicy.NEVER);
        VBox.setVgrow(friendsScroll, Priority.ALWAYS);

        VBox friendsContent = new VBox(friendsScroll);
        VBox.setVgrow(friendsContent, Priority.ALWAYS);

        // ---- SEARCH CONTENT ----
        TextField searchField = new TextField();
        searchField.setPromptText("Search by username...");
        searchField.setStyle(Styles.INPUT_FIELD);
        searchField.setPrefHeight(40);

        Button searchBtn = new Button("Search");
        searchBtn.setStyle(Styles.BUTTON_PRIMARY);
        searchBtn.setCursor(Cursor.HAND);
        searchBtn.setPrefSize(90, 40);

        HBox searchBarRow = new HBox(8, searchField, searchBtn);
        searchBarRow.setPadding(new Insets(8, 15, 8, 15));
        searchBarRow.setAlignment(Pos.CENTER);
        HBox.setHgrow(searchField, Priority.ALWAYS);

        Label searchStatusLabel = new Label("Enter a username to search for players.");
        searchStatusLabel.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
        searchStatusLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
        searchStatusLabel.setPadding(new Insets(2, 15, 0, 15));

        VBox searchResultsBox = new VBox(8);
        searchResultsBox.setPadding(new Insets(8, 15, 15, 15));

        ScrollPane searchScroll = new ScrollPane(searchResultsBox);
        searchScroll.setFitToWidth(true);
        searchScroll.setStyle("-fx-background-color: transparent; -fx-background: transparent;");
        searchScroll.setHbarPolicy(ScrollPane.ScrollBarPolicy.NEVER);
        VBox.setVgrow(searchScroll, Priority.ALWAYS);

        VBox searchContent = new VBox(0, searchBarRow, searchStatusLabel, searchScroll);
        VBox.setVgrow(searchContent, Priority.ALWAYS);
        searchContent.setVisible(false);
        searchContent.setManaged(false);

        // ---- ROOT LAYOUT ----
        VBox centerArea = new VBox(0, tabBar, friendsContent, searchContent);
        VBox.setVgrow(centerArea, Priority.ALWAYS);

        BorderPane root = new BorderPane();
        root.setTop(topBar);
        root.setCenter(centerArea);
        root.setStyle(Styles.ROOT_BACKGROUND);

        // -----------------------------------------------------------------------
        // Friends list refresh — Runnable[] trick allows lambdas to call forward ref
        // -----------------------------------------------------------------------
        Runnable[] refreshRef = { null };
        refreshRef[0] = () -> {
            friendsListBox.getChildren().clear();

            // Pending requests at the top (requirement #7)
            if (!pendingRequests.isEmpty()) {
                friendsListBox.getChildren().add(
                    makeSectionLabel("Friend Requests (" + pendingRequests.size() + ")")
                );
                for (PendingRequest req : new ArrayList<>(pendingRequests)) {
                    HBox row = buildRequestRow(
                        req,
                        () -> {
                            HttpClient client = httpClient();
                            HttpRequest httpReq = jsonPost(
                                ServerConfig.BASE_URL + "/friends/accept",
                                "{\"request_id\":" + req.requestId + "}"
                            );
                            client.sendAsync(httpReq, HttpResponse.BodyHandlers.ofString())
                                .thenAccept(response -> Platform.runLater(() -> {
                                    pendingRequests.remove(req);
                                    if (response.statusCode() == 200) {
                                        friends.add(new FriendEntry(req.fromUserId, req.fromUsername, FriendStatus.OFFLINE, req.requestId));
                                    }
                                    refreshRef[0].run();
                                }))
                                .exceptionally(ex -> { ex.printStackTrace(); return null; });
                        },
                        () -> {
                            HttpClient client = httpClient();
                            HttpRequest httpReq = jsonPost(
                                ServerConfig.BASE_URL + "/friends/decline",
                                "{\"request_id\":" + req.requestId + "}"
                            );
                            client.sendAsync(httpReq, HttpResponse.BodyHandlers.ofString())
                                .thenAccept(response -> Platform.runLater(() -> {
                                    pendingRequests.remove(req);
                                    refreshRef[0].run();
                                }))
                                .exceptionally(ex -> { ex.printStackTrace(); return null; });
                        }
                    );
                    friendsListBox.getChildren().add(row);
                }
                Region gap = new Region();
                gap.setPrefHeight(10);
                friendsListBox.getChildren().add(gap);
            }

            // Friends list
            if (friends.isEmpty()) {
                Label empty = new Label(
                    pendingRequests.isEmpty()
                        ? "You have no friends yet. Search for players to add them!"
                        : "No confirmed friends yet."
                );
                empty.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
                empty.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
                empty.setWrapText(true);
                empty.setPadding(new Insets(16));
                friendsListBox.getChildren().add(empty);
            } else {
                friendsListBox.getChildren().add(
                    makeSectionLabel("Your Friends (" + friends.size() + ")")
                );
                for (FriendEntry friend : new ArrayList<>(friends)) {
                    HBox row = buildFriendRow(
                        friend,
                        stage,
                        () -> {
                            if (friend.friendshipId < 0) return;
                            HttpClient client = httpClient();
                            HttpRequest httpReq = jsonPost(
                                ServerConfig.BASE_URL + "/friends/decline",
                                "{\"request_id\":" + friend.friendshipId + "}"
                            );
                            client.sendAsync(httpReq, HttpResponse.BodyHandlers.ofString())
                                .thenAccept(response -> Platform.runLater(() -> {
                                    friends.remove(friend);
                                    refreshRef[0].run();
                                }))
                                .exceptionally(ex -> { ex.printStackTrace(); return null; });
                        }
                    );
                    friendsListBox.getChildren().add(row);
                }
            }
        };

        // -----------------------------------------------------------------------
        // Search logic
        // -----------------------------------------------------------------------
        Runnable performSearch = () -> {
            String query = searchField.getText().trim();
            if (query.isEmpty()) {
                searchStatusLabel.setText("Enter a username to search for players.");
                searchResultsBox.getChildren().clear();
                return;
            }

            searchBtn.setDisable(true);
            searchBtn.setText("...");
            searchStatusLabel.setText("Searching...");
            searchResultsBox.getChildren().clear();

            HttpClient client = httpClient();
            HttpRequest request = authedGet(
                ServerConfig.BASE_URL + "/users/search?name="
                    + URLEncoder.encode(query, StandardCharsets.UTF_8)
            );

            client.sendAsync(request, HttpResponse.BodyHandlers.ofString())
                .thenAccept(response -> Platform.runLater(() -> {
                    searchBtn.setDisable(false);
                    searchBtn.setText("Search");
                    searchResults.clear();

                    if (response.statusCode() == 200) {
                        try {
                            ObjectMapper mapper = new ObjectMapper();
                            JsonNode arr = mapper.readTree(response.body());
                            if (arr.isArray()) {
                                for (JsonNode node : arr) {
                                    int uid    = node.get("id").asInt();
                                    String un  = node.get("username").asText();
                                    if (uid == currentUserId) continue;
                                    FriendStatus st = FriendStatus.OFFLINE;
                                    if (node.has("status")) {
                                        String s = node.get("status").asText();
                                        if ("online".equalsIgnoreCase(s))   st = FriendStatus.ONLINE;
                                        else if ("in_game".equalsIgnoreCase(s)) st = FriendStatus.IN_GAME;
                                    }
                                    searchResults.add(new FriendEntry(uid, un, st));
                                }
                            }
                        } catch (Exception ex) {
                            ex.printStackTrace();
                        }

                        if (searchResults.isEmpty()) {
                            searchStatusLabel.setText("No players found for \"" + query + "\".");
                        } else {
                            searchStatusLabel.setText("Results for \"" + query + "\":");
                            for (FriendEntry result : searchResults) {
                                boolean alreadyFriend = friends.stream()
                                    .anyMatch(f -> f.userId == result.userId);
                                HBox row = buildSearchResultRow(result, alreadyFriend, () -> {
                                    org.json.JSONObject json = new org.json.JSONObject();
                                    json.put("from_user_id", currentUserId);
                                    json.put("to_user_id", result.userId);
                                    String addBody = json.toString();

                                    System.out.println("[FriendsScreen] POST /friends/request body=" + addBody);

                                    HttpClient addClient = httpClient();
                                    HttpRequest addReq = jsonPost(
                                        ServerConfig.BASE_URL + "/friends/request",
                                        addBody
                                    );
                                    addClient.sendAsync(addReq, HttpResponse.BodyHandlers.ofString())
                                        .thenAccept(addResp -> {
                                            System.out.println("[FriendsScreen] /friends/request -> "
                                                + addResp.statusCode() + " body=" + addResp.body());
                                        })
                                        .exceptionally(ex -> { ex.printStackTrace(); return null; });
                                });
                                searchResultsBox.getChildren().add(row);
                            }
                        }
                    } else {
                        // Endpoint not yet available
                        searchStatusLabel.setText("Search is not available yet — backend endpoint pending.");
                    }
                }))
                .exceptionally(ex -> {
                    Platform.runLater(() -> {
                        searchBtn.setDisable(false);
                        searchBtn.setText("Search");
                        searchStatusLabel.setText("Search is not available yet — backend endpoint pending.");
                    });
                    return null;
                });
        };

        searchBtn.setOnAction(e -> performSearch.run());
        searchField.setOnAction(e -> performSearch.run());

        // -----------------------------------------------------------------------
        // Tab switching — active tab gets gold (BUTTON_SUBMIT), inactive gets green
        // -----------------------------------------------------------------------
        yourFriendsBtn.setOnAction(e -> {
            yourFriendsBtn.setStyle(Styles.BUTTON_SUBMIT);
            searchFriendsBtn.setStyle(Styles.BUTTON_PRIMARY);
            friendsContent.setVisible(true);
            friendsContent.setManaged(true);
            searchContent.setVisible(false);
            searchContent.setManaged(false);
        });

        searchFriendsBtn.setOnAction(e -> {
            yourFriendsBtn.setStyle(Styles.BUTTON_PRIMARY);
            searchFriendsBtn.setStyle(Styles.BUTTON_SUBMIT);
            friendsContent.setVisible(false);
            friendsContent.setManaged(false);
            searchContent.setVisible(true);
            searchContent.setManaged(true);
        });

        // Default to "Your Friends" tab
        yourFriendsBtn.setStyle(Styles.BUTTON_SUBMIT);
        searchFriendsBtn.setStyle(Styles.BUTTON_PRIMARY);

        // -----------------------------------------------------------------------
        // Live socket updates — push-driven friend request / accept / removal
        // -----------------------------------------------------------------------
        SocketService socketService = SocketService.getInstance();

        // Make sure we're connected so the server's online_users has our sid.
        // Safe to call repeatedly — connect() is a no-op when already connected.
        if (!socketService.isConnected() && socketService.getUserId() > 0) {
            socketService.connect();
        }

        SocketService.GameEventListener friendListener = new SocketService.GameEventListener() {
            @Override
            public void onFriendRequest(int requestId, int fromUserId, String fromUsername) {
                Platform.runLater(() -> {
                    // Avoid duplicates if a refresh races with the push
                    boolean exists = pendingRequests.stream().anyMatch(p -> p.requestId == requestId);
                    if (!exists) {
                        pendingRequests.add(0, new PendingRequest(requestId, fromUserId, fromUsername));
                        if (refreshRef[0] != null) refreshRef[0].run();
                    }
                });
            }

            @Override
            public void onFriendRequestAccepted(int friendshipId, int otherUserId, String otherUsername, boolean online) {
                Platform.runLater(() -> {
                    boolean exists = friends.stream().anyMatch(f -> f.userId == otherUserId);
                    if (!exists) {
                        friends.add(new FriendEntry(
                            otherUserId, otherUsername,
                            online ? FriendStatus.ONLINE : FriendStatus.OFFLINE,
                            friendshipId
                        ));
                        if (refreshRef[0] != null) refreshRef[0].run();
                    }
                });
            }

            @Override
            public void onFriendRemoved(int otherUserId, int friendshipId) {
                Platform.runLater(() -> {
                    friends.removeIf(f -> f.userId == otherUserId);
                    if (refreshRef[0] != null) refreshRef[0].run();
                });
            }

            @Override
            public void onPresenceUpdate(int otherUserId, String status) {
                Platform.runLater(() -> {
                    boolean changed = false;
                    for (int i = 0; i < friends.size(); i++) {
                        FriendEntry f = friends.get(i);
                        if (f.userId == otherUserId) {
                            FriendStatus st = "online".equalsIgnoreCase(status)
                                ? FriendStatus.ONLINE : FriendStatus.OFFLINE;
                            friends.set(i, new FriendEntry(f.userId, f.username, st, f.friendshipId));
                            changed = true;
                            break;
                        }
                    }
                    if (changed && refreshRef[0] != null) refreshRef[0].run();
                });
            }
        };
        socketService.addListener(friendListener);

        // Detach listener when leaving the screen (back button replaces the scene)
        backButton.setOnAction(e -> {
            socketService.removeListener(friendListener);
            double w = stage.getWidth();
            double h = stage.getHeight();
            stage.setScene(HomeScreen.createScene(stage));
            stage.setWidth(w);
            stage.setHeight(h);
        });

        // Initial data load; runs refreshRef[0] once data arrives (or immediately with stub)
        loadFriendsData(currentUserId, friends, pendingRequests, refreshRef);

        return new Scene(root);
    }

    // -----------------------------------------------------------------------
    // Row builders
    // -----------------------------------------------------------------------

    /** A confirmed friend row: avatar | name + status | chat button | remove button */
    private static HBox buildFriendRow(FriendEntry friend, Stage stage, Runnable onRemove) {
        ImageView avatar = cardBackAvatar();

        Label nameLabel = new Label(friend.username);
        nameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        nameLabel.setTextFill(Color.web(Styles.COLOR_TEXT_WHITE));

        HBox statusRow = new HBox(5, statusCircle(friend.status), statusTextLabel(friend.status));
        statusRow.setAlignment(Pos.CENTER_LEFT);

        VBox nameBox = new VBox(3, nameLabel, statusRow);
        nameBox.setAlignment(Pos.CENTER_LEFT);

        Region spacer = new Region();
        HBox.setHgrow(spacer, Priority.ALWAYS);

        Button chatBtn = chatButton();
        chatBtn.setOnAction(e -> openChatWindow(friend, stage));

        Button removeBtn = removeButton();
        removeBtn.setOnAction(e -> onRemove.run());

        HBox row = new HBox(8, avatar, nameBox, spacer, chatBtn, removeBtn);
        row.setAlignment(Pos.CENTER_LEFT);
        row.setPadding(new Insets(10, 14, 10, 14));
        row.setStyle(rowStyle());
        return row;
    }

    /** An incoming friend request row: avatar | name + sub-text | Accept | Decline */
    private static HBox buildRequestRow(PendingRequest req, Runnable onAccept, Runnable onDecline) {
        ImageView avatar = cardBackAvatar();

        Label nameLabel = new Label(req.fromUsername);
        nameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        nameLabel.setTextFill(Color.web(Styles.COLOR_TEXT_WHITE));

        Label subLabel = new Label("Wants to be your friend");
        subLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, 12));
        subLabel.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));

        VBox nameBox = new VBox(3, nameLabel, subLabel);
        nameBox.setAlignment(Pos.CENTER_LEFT);

        Region spacer = new Region();
        HBox.setHgrow(spacer, Priority.ALWAYS);

        Button acceptBtn = new Button("Accept");
        acceptBtn.setStyle(Styles.BUTTON_SUBMIT);
        acceptBtn.setCursor(Cursor.HAND);
        acceptBtn.setPrefHeight(30);
        acceptBtn.setOnAction(e -> onAccept.run());

        Button declineBtn = new Button("Decline");
        declineBtn.setStyle(Styles.BUTTON_PRIMARY);
        declineBtn.setCursor(Cursor.HAND);
        declineBtn.setPrefHeight(30);
        declineBtn.setOnAction(e -> onDecline.run());

        HBox row = new HBox(10, avatar, nameBox, spacer, acceptBtn, declineBtn);
        row.setAlignment(Pos.CENTER_LEFT);
        row.setPadding(new Insets(10, 14, 10, 14));
        row.setStyle(requestRowStyle());
        return row;
    }

    /** A search result row: avatar | name + status | Add Friend (or "Already friends" label) */
    private static HBox buildSearchResultRow(FriendEntry result, boolean alreadyFriend, Runnable onAdd) {
        ImageView avatar = cardBackAvatar();

        Label nameLabel = new Label(result.username);
        nameLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 14));
        nameLabel.setTextFill(Color.web(Styles.COLOR_TEXT_WHITE));

        HBox statusRow = new HBox(5, statusCircle(result.status), statusTextLabel(result.status));
        statusRow.setAlignment(Pos.CENTER_LEFT);

        VBox nameBox = new VBox(3, nameLabel, statusRow);
        nameBox.setAlignment(Pos.CENTER_LEFT);

        Region spacer = new Region();
        HBox.setHgrow(spacer, Priority.ALWAYS);

        HBox row = new HBox(12, avatar, nameBox, spacer);
        row.setAlignment(Pos.CENTER_LEFT);
        row.setPadding(new Insets(10, 14, 10, 14));
        row.setStyle(rowStyle());

        if (alreadyFriend) {
            Label lbl = new Label("Already friends");
            lbl.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
            lbl.setFont(Font.font("Georgia", FontWeight.NORMAL, 12));
            row.getChildren().add(lbl);
        } else {
            Button addBtn = new Button("Add Friend");
            addBtn.setStyle(Styles.BUTTON_SUBMIT);
            addBtn.setCursor(Cursor.HAND);
            addBtn.setPrefHeight(32);
            addBtn.setOnAction(e -> {
                addBtn.setDisable(true);
                addBtn.setText("Sent!");
                onAdd.run();
            });
            row.getChildren().add(addBtn);
        }
        return row;
    }

    // -----------------------------------------------------------------------
    // Chat window
    // -----------------------------------------------------------------------

    private static void openChatWindow(FriendEntry friend, Stage owner) {
        Stage chatStage = new Stage();
        chatStage.setTitle("Chat — " + friend.username);
        chatStage.initModality(Modality.NONE);
        chatStage.initOwner(owner);
        chatStage.setWidth(340);
        chatStage.setHeight(440);
        chatStage.setResizable(false);

        SocketService socketService = SocketService.getInstance();
        int myUserId = socketService.getUserId();

        // Per-window history (replaced when server delivers message_history)
        List<String> history = new ArrayList<>();

        // Message display area
        VBox messagesBox = new VBox(6);
        messagesBox.setPadding(new Insets(10));

        ScrollPane chatScroll = new ScrollPane(messagesBox);
        chatScroll.setFitToWidth(true);
        chatScroll.setStyle("-fx-background-color: " + Styles.COLOR_GREEN_FIELD + ";"
            + "-fx-background: " + Styles.COLOR_GREEN_FIELD + ";");
        chatScroll.setHbarPolicy(ScrollPane.ScrollBarPolicy.NEVER);
        VBox.setVgrow(chatScroll, Priority.ALWAYS);

        Runnable[] rebuildRef = { null };
        rebuildRef[0] = () -> {
            messagesBox.getChildren().clear();
            if (history.isEmpty()) {
                Label placeholder = new Label("No messages yet. Say hello!");
                placeholder.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
                placeholder.setFont(Font.font("Georgia", FontWeight.NORMAL, 12));
                messagesBox.getChildren().add(placeholder);
            } else {
                for (String msg : history) {
                    Label msgLabel = new Label(msg);
                    msgLabel.setTextFill(Color.web(Styles.COLOR_TEXT_WHITE));
                    msgLabel.setFont(Font.font("Georgia", FontWeight.NORMAL, 13));
                    msgLabel.setWrapText(true);
                    msgLabel.setMaxWidth(290);
                    messagesBox.getChildren().add(msgLabel);
                }
            }
            Platform.runLater(() -> chatScroll.setVvalue(1.0));
        };
        rebuildRef[0].run();

        // ── Socket listener for live chat events ────────────────────────────
        SocketService.GameEventListener chatListener = new SocketService.GameEventListener() {
            @Override
            public void onChatHistory(List<SocketService.ChatMessage> messages) {
                Platform.runLater(() -> {
                    history.clear();
                    for (SocketService.ChatMessage m : messages) {
                        // Only include messages between us and this friend
                        boolean involvesUs = (m.fromUserId == myUserId && m.toUserId == friend.userId)
                            || (m.fromUserId == friend.userId && m.toUserId == myUserId);
                        if (!involvesUs) continue;
                        String label = (m.fromUserId == myUserId ? "You" : friend.username);
                        history.add("[" + label + "] " + m.content);
                    }
                    rebuildRef[0].run();
                });
            }

            @Override
            public void onChatMessage(int fromUserId, int toUserId, String content, String sentAt) {
                // Incoming from friend
                if (fromUserId != friend.userId) return;
                Platform.runLater(() -> {
                    history.add("[" + friend.username + "] " + content);
                    rebuildRef[0].run();
                });
            }

            @Override
            public void onChatMessageSent(int fromUserId, int toUserId, String content, String sentAt) {
                // Server-confirmed echo of a message we sent — only show if it's
                // for this conversation
                if (toUserId != friend.userId) return;
                Platform.runLater(() -> {
                    history.add("[You] " + content);
                    rebuildRef[0].run();
                });
            }
        };
        socketService.addListener(chatListener);

        // Detach listener when the chat window closes
        chatStage.setOnHidden(e -> socketService.removeListener(chatListener));

        // Request history once the window opens
        socketService.requestChatHistory(friend.userId);

        // ── Input row ───────────────────────────────────────────────────────
        TextField messageField = new TextField();
        messageField.setPromptText("Type a message...");
        messageField.setStyle(Styles.INPUT_FIELD);
        HBox.setHgrow(messageField, Priority.ALWAYS);

        Button sendBtn = new Button("Send");
        sendBtn.setStyle(Styles.BUTTON_SUBMIT);
        sendBtn.setCursor(Cursor.HAND);
        sendBtn.setPrefSize(70, 36);

        Runnable sendMessage = () -> {
            String text = messageField.getText().trim();
            if (text.isEmpty()) return;
            // Don't append locally — wait for the server's `message_sent` echo
            // so the UI matches what's actually persisted.
            socketService.sendChatMessage(friend.userId, text);
            messageField.clear();
        };

        sendBtn.setOnAction(e -> sendMessage.run());
        messageField.setOnAction(e -> sendMessage.run());

        HBox inputRow = new HBox(8, messageField, sendBtn);
        inputRow.setPadding(new Insets(8, 10, 10, 10));
        inputRow.setAlignment(Pos.CENTER);

        // Header
        Label headerLabel = new Label("\uD83D\uDCAC  " + friend.username);
        headerLabel.setFont(Font.font("Georgia", FontWeight.BOLD, 15));
        headerLabel.setTextFill(Color.web(Styles.COLOR_GOLD));

        HBox statusRow = new HBox(6, statusCircle(friend.status), statusTextLabel(friend.status));
        statusRow.setAlignment(Pos.CENTER_LEFT);

        VBox headerBox = new VBox(3, headerLabel, statusRow);
        headerBox.setPadding(new Insets(12, 14, 8, 14));

        VBox chatRoot = new VBox(0, headerBox, chatScroll, inputRow);
        VBox.setVgrow(chatScroll, Priority.ALWAYS);
        chatRoot.setStyle(Styles.ROOT_BACKGROUND);

        chatStage.setScene(new Scene(chatRoot));
        chatStage.show();
    }

    // -----------------------------------------------------------------------
    // Data loading — HTTP stubs (wire up when backend endpoints are ready)
    // -----------------------------------------------------------------------

    private static void loadFriendsData(int userId,
                                         List<FriendEntry> friends,
                                         List<PendingRequest> pendingRequests,
                                         Runnable[] refreshRef) {
        HttpClient loadClient = httpClient();

        HttpRequest friendsReq = authedGet(ServerConfig.BASE_URL + "/friends/" + userId);
        HttpRequest pendingReq = authedGet(ServerConfig.BASE_URL + "/friends/pending/" + userId);

        // Fetch friends, then pending requests, then refresh the UI.
        loadClient.sendAsync(friendsReq, HttpResponse.BodyHandlers.ofString())
            .thenAccept(response -> {
                if (response.statusCode() == 200) {
                    try {
                        ObjectMapper mapper = new ObjectMapper();
                        JsonNode root = mapper.readTree(response.body());
                        JsonNode arr = root.get("friends");
                        if (arr != null && arr.isArray()) {
                            for (JsonNode node : arr) {
                                int uid  = node.get("user_id").asInt();
                                String un = node.get("username").asText();
                                boolean online = node.has("online") && node.get("online").asBoolean();
                                int fid = node.has("friendship_id") ? node.get("friendship_id").asInt() : -1;
                                friends.add(new FriendEntry(uid, un, online ? FriendStatus.ONLINE : FriendStatus.OFFLINE, fid));
                            }
                        }
                    } catch (Exception ex) {
                        ex.printStackTrace();
                    }
                }
            })
            .thenCompose(v -> loadClient.sendAsync(pendingReq, HttpResponse.BodyHandlers.ofString()))
            .thenAccept(response -> {
                if (response.statusCode() == 200) {
                    try {
                        ObjectMapper mapper = new ObjectMapper();
                        JsonNode root = mapper.readTree(response.body());
                        JsonNode arr = root.get("pending_requests");
                        if (arr != null && arr.isArray()) {
                            for (JsonNode node : arr) {
                                int rid  = node.get("request_id").asInt();
                                int fuid = node.get("from_user_id").asInt();
                                String fun = node.get("from_username").asText();
                                pendingRequests.add(new PendingRequest(rid, fuid, fun));
                            }
                        }
                    } catch (Exception ex) {
                        ex.printStackTrace();
                    }
                }
                Platform.runLater(refreshRef[0]);
            })
            .exceptionally(ex -> {
                ex.printStackTrace();
                Platform.runLater(refreshRef[0]);
                return null;
            });
    }

    // -----------------------------------------------------------------------
    // Helpers
    // -----------------------------------------------------------------------

    private static int getCurrentUserId() {
        try {
            String token   = Session.getToken();
            String payload = new String(Base64.getUrlDecoder().decode(token.split("\\.")[1]));
            return new ObjectMapper().readTree(payload).get("sub").asInt();
        } catch (Exception e) {
            return -1;
        }
    }

    private static Label makeSectionLabel(String text) {
        Label label = new Label(text);
        label.setFont(Font.font("Georgia", FontWeight.BOLD, 13));
        label.setTextFill(Color.web(Styles.COLOR_TEXT_MUTED));
        label.setPadding(new Insets(8, 0, 4, 2));
        return label;
    }

    private static ImageView cardBackAvatar() {
        ImageView view = new ImageView();
        try {
            java.net.URL url = FriendsScreen.class.getResource("/images/Cards/Card_Back.png");
            if (url != null) view.setImage(new Image(url.toExternalForm()));
        } catch (Exception ignored) {}
        view.setFitWidth(36);
        view.setFitHeight(50);
        view.setPreserveRatio(true);
        return view;
    }

    private static Circle statusCircle(FriendStatus status) {
        Circle circle = new Circle(6);
        switch (status) {
            case ONLINE:  circle.setFill(Color.web("#4CAF50")); break;
            case IN_GAME: circle.setFill(Color.web("#00BCD4")); break;
            default:      circle.setFill(Color.web("#9E9E9E")); break;
        }
        return circle;
    }

    private static Label statusTextLabel(FriendStatus status) {
        Label label = new Label();
        label.setFont(Font.font("Georgia", FontWeight.NORMAL, 12));
        switch (status) {
            case ONLINE:
                label.setText("Online");
                label.setTextFill(Color.web("#4CAF50"));
                break;
            case IN_GAME:
                label.setText("In Game");
                label.setTextFill(Color.web("#00BCD4"));
                break;
            default:
                label.setText("Offline");
                label.setTextFill(Color.web("#9E9E9E"));
                break;
        }
        return label;
    }

    /** Green-styled "Chat" button matching the app's primary button look. */
    private static Button chatButton() {
        Button btn = new Button("Chat");
        btn.setStyle(Styles.BUTTON_PRIMARY);
        btn.setCursor(Cursor.HAND);
        btn.setPrefHeight(32);
        btn.setMinWidth(70);
        return btn;
    }

    /** Red-tinted "Remove" button so the destructive action is visually distinct. */
    private static Button removeButton() {
        Button btn = new Button("Remove");
        btn.setStyle(
            "-fx-background-color: transparent;" +
            "-fx-text-fill: #ff8888;" +
            "-fx-border-color: #ff8888;" +
            "-fx-border-radius: 6;" +
            "-fx-background-radius: 6;" +
            "-fx-border-width: 1.5;" +
            "-fx-font-family: 'Georgia';" +
            "-fx-font-size: 12;" +
            "-fx-font-weight: bold;" +
            "-fx-padding: 4 12 4 12;"
        );
        btn.setCursor(Cursor.HAND);
        btn.setPrefHeight(32);
        btn.setMinWidth(80);
        return btn;
    }

    /** Semi-transparent dark box with a green border — matches the app's card/form aesthetic. */
    private static String rowStyle() {
        return
            "-fx-background-color: rgba(0,0,0,0.35);" +
            "-fx-background-radius: 8;" +
            "-fx-border-color: " + Styles.COLOR_GREEN_BORDER + ";" +
            "-fx-border-radius: 8;" +
            "-fx-border-width: 1;";
    }

    /** Pending-request rows get a subtle gold tint to draw attention. */
    private static String requestRowStyle() {
        return
            "-fx-background-color: rgba(255,215,0,0.08);" +
            "-fx-background-radius: 8;" +
            "-fx-border-color: " + Styles.COLOR_GOLD + ";" +
            "-fx-border-radius: 8;" +
            "-fx-border-width: 1;";
    }

    // -----------------------------------------------------------------------
    // HTTP helpers — force HTTP/1.1 and explicit byte-array bodies so uvicorn
    // doesn't reject the requests as "Invalid HTTP request received".
    // -----------------------------------------------------------------------

    private static HttpClient httpClient() {
        return HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .build();
    }

    /** Build a POST request with a JSON body, HTTP/1.1, byte-array body, and bearer auth. */
    private static HttpRequest jsonPost(String url, String body) {
        byte[] bytes = body.getBytes(java.nio.charset.StandardCharsets.UTF_8);
        return HttpRequest.newBuilder()
            .uri(URI.create(url))
            .version(HttpClient.Version.HTTP_1_1)
            .header("Content-Type", "application/json; charset=utf-8")
            .header("Accept", "application/json")
            .header("Authorization", "Bearer " + Session.getToken())
            .POST(HttpRequest.BodyPublishers.ofByteArray(bytes))
            .build();
    }

    /** Build a GET request with HTTP/1.1 and bearer auth. */
    private static HttpRequest authedGet(String url) {
        return HttpRequest.newBuilder()
            .uri(URI.create(url))
            .version(HttpClient.Version.HTTP_1_1)
            .header("Accept", "application/json")
            .header("Authorization", "Bearer " + Session.getToken())
            .GET()
            .build();
    }
}