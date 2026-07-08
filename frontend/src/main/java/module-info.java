module edu.uwf.capstone.poker.client {
    requires javafx.controls;
    requires javafx.graphics;
    requires java.net.http;
    requires com.fasterxml.jackson.core;
    requires com.fasterxml.jackson.databind;
    requires socket.io.client;
    requires engine.io.client;
    requires org.json;
    requires javafx.base;
    
    exports edu.uwf.capstone.poker.client;
    opens edu.uwf.capstone.poker.client to com.fasterxml.jackson.databind;
    opens edu.uwf.capstone.poker.client.models to com.fasterxml.jackson.databind;  // <-- add this
}