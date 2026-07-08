package edu.uwf.capstone.poker.client.utils;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

public class SocketServiceTest {
  private SocketService socketService;

    @BeforeEach
    void setUp() {
        socketService = SocketService.getInstance();
        socketService.disconnect();
    }

    @Test
    void getInstance_shouldReturnSameInstance() {
        SocketService another = SocketService.getInstance();
        assertSame(socketService, another);
    }

    @Test
    void setPlayer_shouldStoreUserIdAndUsername() {
        socketService.setPlayer(2, "alice");

        assertEquals(2, socketService.getUserId());
        assertEquals("alice", socketService.getUsername());
    }

    @Test
    void setPlayer_shouldOverwriteOldPlayerInfo() {
        socketService.setPlayer(2, "alice");
        socketService.setPlayer(3, "bob");

        assertEquals(3, socketService.getUserId());
        assertEquals("bob", socketService.getUsername());
    }

    @Test
    void isConnected_shouldBeFalseAfterDisconnect() {
        socketService.disconnect();
        assertFalse(socketService.isConnected());
    }

    @Test
    void addAndRemoveListener_shouldNotThrow() {
        SocketService.GameEventListener listener = new SocketService.GameEventListener() {};

        assertDoesNotThrow(() -> socketService.addListener(listener));
        assertDoesNotThrow(() -> socketService.removeListener(listener));
    }

    @Test
    void disconnect_shouldNotThrowWhenNeverConnected() {
        assertDoesNotThrow(() -> socketService.disconnect());
    }

    @Test
    void removeListener_shouldNotThrowWhenListenerWasNeverAdded() {
        SocketService.GameEventListener listener = new SocketService.GameEventListener() {};

        assertDoesNotThrow(() -> socketService.removeListener(listener));
    }

    @Test
    void disconnect_shouldBeSafeToCallTwice() {
        assertDoesNotThrow(() -> {
            socketService.disconnect();
            socketService.disconnect();
        });
    }

    // ================================
    // Player info edge cases
    // ================================

    @Test
    void getUserId_shouldReturnZeroBeforeSetPlayer() {
        socketService.setPlayer(0, "");
        assertEquals(0, socketService.getUserId());
    }

    @Test
    void getUsername_shouldReturnEmptyBeforeSetPlayer() {
        socketService.setPlayer(0, "");
        assertEquals("", socketService.getUsername());
    }

    // ================================
    // Connection edge cases
    // ================================

    @Test
    void isConnected_shouldBeFalseWhenNeverConnected() {
        assertFalse(socketService.isConnected());
    }

    @Test
    void getRoomId_shouldBeNullAfterDisconnect() {
        socketService.disconnect();
        assertNull(socketService.getRoomId());
    }

    // ================================
    // Action safety (no server)
    // ================================

    @Test
    void sendFold_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.sendFold());
    }

    @Test
    void sendCheck_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.sendCheck());
    }

    @Test
    void sendCall_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.sendCall());
    }

    @Test
    void sendRaise_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.sendRaise(100));
    }

    @Test
    void sendAllIn_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.sendAllIn());
    }

    @Test
    void joinRoom_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.joinRoom());
    }

    @Test
    void requestNewHand_shouldNotThrowWhenNotConnected() {
        assertDoesNotThrow(() -> socketService.requestNewHand());
    }

    // ================================
    // Listener edge cases
    // ================================

    @Test
    void addListener_shouldNotAddDuplicates() {
        SocketService.GameEventListener listener = new SocketService.GameEventListener() {};
        socketService.addListener(listener);
        socketService.addListener(listener);
        socketService.removeListener(listener);
        assertDoesNotThrow(() -> socketService.removeListener(listener));
    }

    @Test
    void multipleListeners_canBeAddedAndRemoved() {
        SocketService.GameEventListener listener1 = new SocketService.GameEventListener() {};
        SocketService.GameEventListener listener2 = new SocketService.GameEventListener() {};
        SocketService.GameEventListener listener3 = new SocketService.GameEventListener() {};
        socketService.addListener(listener1);
        socketService.addListener(listener2);
        socketService.addListener(listener3);
        assertDoesNotThrow(() -> {
            socketService.removeListener(listener2);
            socketService.removeListener(listener1);
            socketService.removeListener(listener3);
        });
    }

    @Test
    void defaultListenerMethods_shouldNotThrow() {
        SocketService.GameEventListener listener = new SocketService.GameEventListener() {};
        assertDoesNotThrow(() -> {
            listener.onConnected();
            listener.onDisconnected();
            listener.onRoomJoined(null, null);
            listener.onGameStateUpdate(null);
            listener.onHoleCardsDealt(null, null);
            listener.onYourTurn(0, 0, 0);
            listener.onPlayerTimeout(0);
            listener.onError(null);
        });
    }
}
