package edu.uwf.capstone.poker.client;

public class Session {
    private static String token;

    private Session() {}


    public static void login(String token) {
        Session.token = token;
    }

    public static String getToken() {
        return token;
    }


    public static void logout() {
        token = null;
    }
}
