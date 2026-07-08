package edu.uwf.capstone.poker.client;

import static org.junit.jupiter.api.Assertions.*;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

public class SessionTest {

    @BeforeEach
    void setUp() {
        Session.logout();
    }

    @Test
    void getToken_shouldBeNullBeforeLogin() {
        assertNull(Session.getToken());
    }

    @Test
    void login_shouldStoreToken() {
        Session.login("test.jwt.token");
        assertEquals("test.jwt.token", Session.getToken());
    }

    @Test
    void logout_shouldClearToken() {
        Session.login("test.jwt.token");
        Session.logout();
        assertNull(Session.getToken());
    }

    @Test
    void login_shouldOverwritePreviousToken() {
        Session.login("first.token");
        Session.login("second.token");
        assertEquals("second.token", Session.getToken());
    }

    @Test
    void logout_shouldBeSafeToCallWhenNotLoggedIn() {
        assertDoesNotThrow(() -> Session.logout());
    }

    @Test
    void logout_shouldBeSafeToCallTwice() {
        Session.login("test.jwt.token");
        Session.logout();
        assertDoesNotThrow(() -> Session.logout());
        assertNull(Session.getToken());
    }
}