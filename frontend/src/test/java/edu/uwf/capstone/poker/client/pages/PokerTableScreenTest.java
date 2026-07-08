package edu.uwf.capstone.poker.client.pages;

import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

public class PokerTableScreenTest {
  
   @Test
    void rankNameToNumber_shouldReturn14ForAce() {
        assertEquals(14, PokerTableScreen.rankNameToNumber("ace"));
    }

    @Test
    void rankNameToNumber_shouldReturn10ForTen() {
        assertEquals(10, PokerTableScreen.rankNameToNumber("ten"));
    }

    @Test
    void rankNameToNumber_shouldReturn12ForQueen() {
        assertEquals(12, PokerTableScreen.rankNameToNumber("queen"));
    }

    @Test
    void rankNameToNumber_shouldReturnMinus1ForInvalidRank() {
        assertEquals(-1, PokerTableScreen.rankNameToNumber("banana"));
    }
}
