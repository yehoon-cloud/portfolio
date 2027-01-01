import static org.junit.jupiter.api.Assertions.*;

import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

public class ThreeCardLogicTest {

    private ArrayList<Card> hand(Card a, Card b, Card c) {
        return new ArrayList<>(List.of(a, b, c));
    }

    @Test
    public void testStraightAceLow() {
        assertEquals(3, ThreeCardLogic.evalHand(hand(new Card('H', 1), new Card('C', 2), new Card('S', 3))));
    }

    @Test
    public void testStraightAceHigh() {
        assertEquals(3, ThreeCardLogic.evalHand(hand(new Card('D', 12), new Card('H', 13), new Card('S', 1))));
    }

    @Test
    public void testStraightAceHighSortedOrder() {
        assertEquals(3, ThreeCardLogic.evalHand(hand(new Card('H', 1), new Card('C', 12), new Card('S', 13))));
    }

    @Test
    public void testKingAceTwoIsNotStraight() {
        assertEquals(6, ThreeCardLogic.evalHand(hand(new Card('H', 1), new Card('C', 2), new Card('S', 13))));
    }

    @Test
    public void testDealerWithAceQualifiesInSortedOrder() {
        assertTrue(ThreeCardLogic.isDealerReady(hand(new Card('H', 1), new Card('C', 5), new Card('S', 9))));
    }

    @Test
    public void testAceBeatsNineAsHighCard() {
        assertEquals(1, ThreeCardLogic.compare(
                hand(new Card('H', 1), new Card('C', 5), new Card('S', 9)),
                hand(new Card('D', 2), new Card('C', 5), new Card('S', 9))));
    }

    @Test
    public void testTieIsPush() {
        assertEquals(0, ThreeCardLogic.compare(
                hand(new Card('H', 4), new Card('C', 7), new Card('S', 9)),
                hand(new Card('D', 4), new Card('C', 7), new Card('H', 9))));
        assertEquals(0, ThreeCardLogic.evalGameWinning(
                hand(new Card('H', 4), new Card('C', 7), new Card('S', 12)),
                hand(new Card('D', 4), new Card('C', 7), new Card('H', 12)), 10, 10));
    }

    @Test
    public void testStraightFlush() {
        assertEquals(1, ThreeCardLogic.evalHand(hand(new Card('H', 10), new Card('H', 11), new Card('H', 12))));
    }

    @Test
    public void testThreeOfAKind() {
        assertEquals(2, ThreeCardLogic.evalHand(hand(new Card('H', 7), new Card('C', 7), new Card('S', 7))));
    }

    @Test
    public void testFlush() {
        assertEquals(4, ThreeCardLogic.evalHand(hand(new Card('C', 3), new Card('C', 6), new Card('C', 9))));
    }

    @Test
    public void testPair() {
        assertEquals(5, ThreeCardLogic.evalHand(hand(new Card('H', 5), new Card('C', 5), new Card('S', 9))));
    }

    @Test
    public void testHighCard() {
        assertEquals(6, ThreeCardLogic.evalHand(hand(new Card('H', 2), new Card('D', 7), new Card('S', 11))));
    }

    @Test
    public void testDealerQualification() {
        assertFalse(ThreeCardLogic.isDealerReady(hand(new Card('H', 10), new Card('C', 9), new Card('S', 11))));
        assertTrue(ThreeCardLogic.isDealerReady(hand(new Card('C', 8), new Card('D', 5), new Card('H', 12))));
        assertTrue(ThreeCardLogic.isDealerReady(hand(new Card('C', 4), new Card('D', 9), new Card('H', 1))));
    }

    @Test
    public void testPairPlusWinnings() {
        assertEquals(5, ThreeCardLogic.evalPPWinning(hand(new Card('H', 5), new Card('C', 5), new Card('D', 9)), 5));
        assertEquals(15, ThreeCardLogic.evalPPWinning(hand(new Card('H', 2), new Card('H', 7), new Card('H', 9)), 5));
        assertEquals(30, ThreeCardLogic.evalPPWinning(hand(new Card('H', 1), new Card('C', 2), new Card('S', 3)), 5));
        assertEquals(200, ThreeCardLogic.evalPPWinning(hand(new Card('S', 10), new Card('S', 11), new Card('S', 12)), 5));
    }

    @Test
    public void testGameWinningsDealerNotReady() {
        assertEquals(10, ThreeCardLogic.evalGameWinning(
                hand(new Card('H', 4), new Card('C', 7), new Card('S', 9)),
                hand(new Card('H', 5), new Card('C', 8), new Card('S', 11)), 10, 10));
    }

    @Test
    public void testGameWinningsPlayerWinsDealerQualifies() {
        assertEquals(20, ThreeCardLogic.evalGameWinning(
                hand(new Card('H', 12), new Card('H', 13), new Card('H', 1)),
                hand(new Card('D', 3), new Card('C', 6), new Card('S', 12)), 10, 10));
    }

    @Test
    public void testGameWinningsPlayerLoses() {
        assertEquals(-20, ThreeCardLogic.evalGameWinning(
                hand(new Card('H', 2), new Card('C', 5), new Card('D', 7)),
                hand(new Card('S', 12), new Card('C', 13), new Card('D', 1)), 10, 10));
    }

    @Test
    public void testCalculateWinningsFlushVsDealerQualify() {
        assertEquals(5, ThreeCardLogic.calculateWinnings(
                hand(new Card('H', 2), new Card('H', 5), new Card('H', 9)),
                hand(new Card('C', 10), new Card('D', 11), new Card('S', 12)), 5, 5, 5));
    }

    @Test
    public void testCalculateWinningsDealerNotQualifyWithPPWin() {
        assertEquals(20, ThreeCardLogic.calculateWinnings(
                hand(new Card('H', 2), new Card('H', 5), new Card('H', 9)),
                hand(new Card('C', 3), new Card('D', 7), new Card('S', 11)), 5, 5, 5));
    }
}
