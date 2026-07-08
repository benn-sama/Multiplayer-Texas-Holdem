package edu.uwf.capstone.poker.client.utils;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.json.JSONArray;
import org.json.JSONObject;

import io.socket.client.IO;
import io.socket.client.Socket;

public class SocketService {
    private static SocketService instance;
    private Socket socket;
    private String serverUrl = ServerConfig.BASE_URL;

    private int userId;
    private String username;
    private String roomId;
    private String latestCard1;
    private String latestCard2;
    private JSONObject latestGameState;
    private Integer latestTurnPlayerId;
    private Integer latestTurnCurrentBet;
    private Integer latestTurnTimeout;

    private final List<GameEventListener> listeners = new ArrayList<>();

    private SocketService() {}

    public static SocketService getInstance() {
        if (instance == null) instance = new SocketService();
        return instance;
    }

    public void setPlayer(int userId, String username) {
        this.userId = userId;
        this.username = username;
    }

    public int getUserId() { return userId; }
    public String getUsername() { return username; }
    public String getRoomId() { return roomId; }
    public String getLatestCard1() { return latestCard1; }
    public String getLatestCard2() { return latestCard2; }
    public JSONObject getLatestGameState() { return latestGameState; }
    public Integer getLatestTurnPlayerId() { return latestTurnPlayerId; }
    public Integer getLatestTurnCurrentBet() { return latestTurnCurrentBet; }
    public Integer getLatestTurnTimeout() { return latestTurnTimeout; }

    public void addListener(GameEventListener listener) {
        if (!listeners.contains(listener)) listeners.add(listener);
    }

    public void removeListener(GameEventListener listener) {
        listeners.remove(listener);
    }

    /**
     * Connect to the server and authenticate as the current user.
     * MUST be called after setPlayer(...). Idempotent.
     */
    public void connect() {
        try {
            if (socket != null && socket.connected()) {
                System.out.println("[SocketService] connect(): already connected sid=" + socket.id());
                return;
            }

            if (userId <= 0) {
                System.err.println("[SocketService] connect() aborted: userId not set. Call setPlayer() first.");
                return;
            }

            if (socket != null) {
                socket.disconnect();
                socket = null;
            }

            IO.Options opts = new IO.Options();
            Map<String, String> auth = new HashMap<>();
            auth.put("user_id", String.valueOf(userId));
            opts.auth = auth;

            System.out.println("[SocketService] connecting to " + serverUrl + " as user_id=" + userId);
            socket = IO.socket(serverUrl, opts);
            registerEventHandlers();
            socket.connect();
        } catch (Exception e) {
            e.printStackTrace();
            notifyError("Failed to connect to server");
        }
    }

    public void disconnect() {
        if (socket != null) {
            socket.disconnect();
            socket = null;
            roomId = null;
        }
    }

    public boolean isConnected() {
        return socket != null && socket.connected();
    }

    // ================================
    // Game actions
    // ================================

    public void joinRoom() {
        if (socket == null || !socket.connected()) return;
        if (userId <= 0 || username == null || username.isBlank()) {
            notifyError("Player information is missing");
            return;
        }
        try {
            JSONObject data = new JSONObject();
            data.put("id", userId);
            data.put("username", username);
            socket.emit("join", data);
        } catch (Exception e) {
            e.printStackTrace();
            notifyError("Failed to join matchmaking");
        }
    }

    public void sendAction(String action, int amount) {
        if (socket == null || roomId == null) return;
        try {
            JSONObject data = new JSONObject();
            data.put("room_id", roomId);
            data.put("player_id", userId);
            data.put("action", action);
            data.put("amount", amount);
            socket.emit("action", data);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public void sendFold()  { sendAction("fold", 0); }
    public void sendCheck() { sendAction("check", 0); }
    public void sendCall()  { sendAction("call", 0); }
    public void sendRaise(int amount) { sendAction("raise", amount); }
    public void sendAllIn() { sendAction("all in", 0); }

    public void requestNewHand() {
        if (socket == null || roomId == null) return;
        try {
            JSONObject data = new JSONObject();
            data.put("room_id", roomId);
            socket.emit("new_hand", data);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    // ================================
    // Chat actions
    // ================================

    /**
     * Send a private chat message to a confirmed friend.
     * The server will reject if not friends.
     */
    public void sendChatMessage(int toUserId, String content) {
        if (socket == null || !socket.connected()) {
            notifyError("Not connected to server");
            return;
        }
        if (content == null || content.isBlank()) return;
        try {
            JSONObject data = new JSONObject();
            data.put("to_user_id", toUserId);
            data.put("content", content);
            socket.emit("private_message", data);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public void sendGameChatMessage(String message) {
        if (socket == null || roomId == null) {
            notifyError("Not connected to a game room");
            return;
        }

        if (message == null || message.isBlank()) return;

        try {
            JSONObject data = new JSONObject();
            data.put("room_id", roomId);
            data.put("player_id", userId);
            data.put("username", username);
            data.put("message", message.trim());

            socket.emit("game_chat_message", data);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    /**
     * Request chat history with a friend. Server replies with `message_history`.
     */
    public void requestChatHistory(int withUserId, int limit) {
        if (socket == null || !socket.connected()) return;
        try {
            JSONObject data = new JSONObject();
            data.put("with_user_id", withUserId);
            data.put("limit", limit);
            socket.emit("get_history", data);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public void requestChatHistory(int withUserId) {
        requestChatHistory(withUserId, 50);
    }

    // ================================
    // Event handlers
    // ================================

    private void registerEventHandlers() {
        socket.on(Socket.EVENT_CONNECT, args -> {
            System.out.println("[SocketService] EVENT_CONNECT sid=" + socket.id());
            for (GameEventListener l : listeners) l.onConnected();
        });

        socket.on(Socket.EVENT_DISCONNECT, args -> {
            System.out.println("[SocketService] EVENT_DISCONNECT");
            for (GameEventListener l : listeners) l.onDisconnected();
        });

        socket.on(Socket.EVENT_CONNECT_ERROR, args -> {
            System.err.println("[SocketService] CONNECT_ERROR");
            if (args != null && args.length > 0 && args[0] != null) {
                System.err.println("    reason: " + args[0].toString());
            }
        });

        socket.on("queue_update", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int position  = data.getInt("position");
                int queueSize = data.getInt("queue_size");
                int needed    = data.getInt("needed");
                for (GameEventListener l : listeners) l.onQueueUpdate(position, queueSize, needed);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("room_joined", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                roomId = data.getString("room_id");
                JSONObject gameState = data.getJSONObject("game_state");
                latestGameState = gameState;
                for (GameEventListener l : listeners) l.onRoomJoined(roomId, gameState);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("room_join_failed", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                notifyError(data.getString("error"));
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("game_state", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                JSONObject gameState = data.getJSONObject("game_state");
                latestGameState = gameState;
                for (GameEventListener l : listeners) l.onGameStateUpdate(gameState);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("hole_cards", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                String card1 = data.getJSONArray("cards").getString(0);
                String card2 = data.getJSONArray("cards").getString(1);
                latestCard1 = card1;
                latestCard2 = card2;
                for (GameEventListener l : listeners) l.onHoleCardsDealt(card1, card2);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("your_turn", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int playerId   = data.getInt("player_id");
                int currentBet = data.getInt("current_bet");
                int timeout    = data.getInt("timeout_seconds");
                latestTurnPlayerId   = playerId;
                latestTurnCurrentBet = currentBet;
                latestTurnTimeout    = timeout;
                for (GameEventListener l : listeners) l.onYourTurn(playerId, currentBet, timeout);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("player_timeout", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int playerId = data.getInt("player_id");
                for (GameEventListener l : listeners) l.onPlayerTimeout(playerId);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("error", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                notifyError(data.getString("message"));
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("action_log", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                String message = data.getString("message");
                for (GameEventListener l : listeners) l.onActionLog(message);
            } catch (Exception e) { e.printStackTrace(); }
        });

        // ── Friend system events ────────────────────────────────────────────

        socket.on("friend_request", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int requestId    = data.getInt("request_id");
                int fromUserId   = data.getInt("from_user_id");
                String fromName  = data.getString("from_username");
                for (GameEventListener l : listeners) l.onFriendRequest(requestId, fromUserId, fromName);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("friend_request_accepted", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int friendshipId = data.getInt("friendship_id");
                int otherUserId  = data.getInt("user_id");
                String uname     = data.getString("username");
                boolean online   = data.optBoolean("online", false);
                for (GameEventListener l : listeners) l.onFriendRequestAccepted(friendshipId, otherUserId, uname, online);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("friend_removed", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int otherUserId  = data.getInt("user_id");
                int friendshipId = data.getInt("friendship_id");
                for (GameEventListener l : listeners) l.onFriendRemoved(otherUserId, friendshipId);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("presence_update", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int otherUserId = data.getInt("user_id");
                String status   = data.getString("status");
                for (GameEventListener l : listeners) l.onPresenceUpdate(otherUserId, status);
            } catch (Exception e) { e.printStackTrace(); }
        });

        // ── Chat events ─────────────────────────────────────────────────────

        // Incoming message from a friend
        socket.on("private_message", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int fromUserId = data.getInt("from_user_id");
                int toUserId   = data.getInt("to_user_id");
                String content = data.getString("content");
                String sentAt  = data.optString("sent_at", "");
                for (GameEventListener l : listeners)
                    l.onChatMessage(fromUserId, toUserId, content, sentAt);
            } catch (Exception e) { e.printStackTrace(); }
        });

        // Echo of a message we just sent (server confirmation)
        socket.on("message_sent", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                int fromUserId = data.getInt("from_user_id");
                int toUserId   = data.getInt("to_user_id");
                String content = data.getString("content");
                String sentAt  = data.optString("sent_at", "");
                for (GameEventListener l : listeners)
                    l.onChatMessageSent(fromUserId, toUserId, content, sentAt);
            } catch (Exception e) { e.printStackTrace(); }
        });

        // History reply for get_history
        socket.on("message_history", args -> {
            try {
                JSONObject data = (JSONObject) args[0];
                JSONArray arr = data.getJSONArray("messages");
                List<ChatMessage> history = new ArrayList<>();
                for (int i = 0; i < arr.length(); i++) {
                    JSONObject m = arr.getJSONObject(i);
                    history.add(new ChatMessage(
                        m.getInt("from_user_id"),
                        m.getInt("to_user_id"),
                        m.getString("content"),
                        m.optString("sent_at", "")
                    ));
                }
                for (GameEventListener l : listeners) l.onChatHistory(history);
            } catch (Exception e) { e.printStackTrace(); }
        });

        socket.on("game_chat_message", args -> {
            try {
                JSONObject data = (JSONObject) args[0];

                String username = data.optString("username", "Player");
                String message = data.optString("message", "");

                for (GameEventListener l : listeners) {
                    l.onGameChatMessage(username, message);
                }
            } catch (Exception e) {
                e.printStackTrace();
            }
        });
    }

    private void notifyError(String message) {
        for (GameEventListener l : listeners) l.onError(message);
    }

    // ================================
    // Data classes
    // ================================

    public static class ChatMessage {
        public final int fromUserId;
        public final int toUserId;
        public final String content;
        public final String sentAt;

        public ChatMessage(int fromUserId, int toUserId, String content, String sentAt) {
            this.fromUserId = fromUserId;
            this.toUserId = toUserId;
            this.content = content;
            this.sentAt = sentAt;
        }
    }

    // ================================
    // Listener interface
    // ================================

    public interface GameEventListener {
        default void onConnected() {}
        default void onDisconnected() {}
        default void onRoomJoined(String roomId, JSONObject gameState) {}
        default void onGameStateUpdate(JSONObject gameState) {}
        default void onHoleCardsDealt(String card1, String card2) {}
        default void onYourTurn(int playerId, int currentBet, int timeout) {}
        default void onPlayerTimeout(int playerId) {}
        default void onError(String message) {}
        default void onQueueUpdate(int position, int queueSize, int needed) {}
        default void onActionLog(String message) {}

        // Friend system
        default void onFriendRequest(int requestId, int fromUserId, String fromUsername) {}
        default void onFriendRequestAccepted(int friendshipId, int userId, String username, boolean online) {}
        default void onFriendRemoved(int otherUserId, int friendshipId) {}
        default void onPresenceUpdate(int otherUserId, String status) {}

        // Chat
        default void onChatMessage(int fromUserId, int toUserId, String content, String sentAt) {}
        default void onChatMessageSent(int fromUserId, int toUserId, String content, String sentAt) {}
        default void onChatHistory(List<ChatMessage> messages) {}
        default void onGameChatMessage(String username, String message) {}
    }
}